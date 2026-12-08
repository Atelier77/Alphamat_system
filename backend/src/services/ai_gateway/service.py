import json
import httpx
from src.config import settings
from src.shared.redis_client import redis_client


async def _call_ollama(prompt: str, temperature: float = 0.3) -> str:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            settings.GROQ_API_URL,
            headers={
                "Authorization": f"Bearer {settings.GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "llama3.2:3b",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": temperature,
                "stream": False,
            },
            timeout=60.0,
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]


async def classify_and_solve(description: str) -> tuple[str, str]:
    cache_key = f"ai_cache:{hash(description)}"
    cached = await redis_client.get(cache_key)
    if cached:
        data = json.loads(cached)
        return data["category"], data["solution"]

    prompt = f"""Ты — преподаватель высшей математики. Классифицируй задачу по одной из тем:
линейная алгебра, математический анализ, теория вероятностей, дифференциальные уравнения, дискретная математика.

Задача: {description}

Ответь СТРОГО в формате JSON без markdown:
{{"category": "название темы", "solution": "краткое решение на русском"}}"""

    content = await _call_ollama(prompt)
    category, solution = _parse_json_response(content, description)

    await redis_client.setex(
        cache_key, 3600, json.dumps({"category": category, "solution": solution})
    )
    return category, solution


def _parse_json_response(content: str, fallback_desc: str) -> tuple[str, str]:
    cleaned = content.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    try:
        data = json.loads(cleaned)
        return data.get("category", "Высшая математика"), data.get("solution", cleaned)
    except json.JSONDecodeError:
        return "Высшая математика", cleaned


async def generate_exercise(theory: str, difficulty: str = "medium") -> str:
    prompt = f"""Сгенерируй одно проверочное задание по теме высшей математики.

Тема (теория): {theory[:500]}
Сложность: {difficulty}

Верни ТОЛЬКО текст задания, без пояснений."""

    return await _call_ollama(prompt, temperature=0.7)


async def verify_solution(exercise: str, user_solution: str) -> dict:
    prompt = f"""Проверь решение студента по высшей математике.

Задача: {exercise}
Решение студента: {user_solution}

Ответь СТРОГО в JSON без markdown:
{{"is_correct": true или false, "feedback": "комментарий на русском"}}"""

    content = await _call_ollama(prompt, temperature=0.2)
    cleaned = content.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {"is_correct": False, "feedback": f"Не удалось разобрать ответ AI: {content[:200]}"}
    