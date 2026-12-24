import json
import httpx
import re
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


def _parse_verify_response(raw: str) -> dict:
    if not raw:
        return {"is_correct": False, "feedback": "AI не ответил. Попробуйте ещё раз."}

    text = raw.strip()
    md = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    if md:
        text = md.group(1).strip()

    brace = re.search(r"\{.*\}", text, re.DOTALL)
    if brace:
        text = brace.group(0)

    try:
        data = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return {"is_correct": False, "feedback": raw[:200]}

    is_correct = data.get("is_correct")
    if is_correct is not True and is_correct != "true":
        is_correct = False
    else:
        is_correct = True

    feedback = str(data.get("feedback", "")).strip() or "Комментарий не получен."
    return {"is_correct": is_correct, "feedback": feedback}


async def generate_exercise(theory: str, difficulty: str = "medium") -> str:
    prompt = f"""Сгенерируй одно проверочное задание по теме высшей математики.

Тема (теория): {theory[:500]}
Сложность: {difficulty}

Верни ТОЛЬКО текст задания, без пояснений."""

    return await _call_ollama(prompt, temperature=0.7)


async def verify_solution(exercise: str, user_solution: str) -> dict:
    prompt = f"""Ты — строгий преподаватель высшей математики. Оцени решение студента.

    ЗАДАНИЕ:
    {exercise}

    РЕШЕНИЕ СТУДЕНТА:
    {user_solution}

    КРИТЕРИИ ОЦЕНКИ (строгие):
    1. Если решение пустое, односложное ("не знаю", "не понял", "не решал", "пропуск", короче 15 символов) → is_correct = false.
    2. Если решение не содержит ни одной формулы, числа или рассуждения по теме → is_correct = false.
    3. Если решение явно противоречит теории (неверная формула, неверный знак, неверный ответ) → is_correct = false.
    4. is_correct = true ТОЛЬКО если решение содержит верный ход рассуждения ИЛИ верный числовой ответ.
    5. Если ты НЕ УВЕРЕН в правильности → is_correct = false (презумпция неверности).

    ОТВЕЧАЙ СТРОГО ОДНИМ JSON БЕЗ markdown и БЕЗ пояснений вокруг:
    {{"is_correct": true или false, "feedback": "короткий комментарий на русском, 1-3 предложения"}}

    Примеры:
    - user_solution="не знаю" → {{"is_correct": false, "feedback": "Решение отсутствует. Попробуйте разобрать задание по шагам."}}
    - user_solution="P(A|B)=P(AB)/P(B)" при задании про условную вероятность → {{"is_correct": true, "feedback": "Верно, это классическая формула условной вероятности."}}
    - user_solution="ответ 5" при неверном расчёте → {{"is_correct": false, "feedback": "Числовой ответ не совпадает с корректным вычислением."}}
    """
    raw = await _call_ollama(prompt, temperature=0.1)
    return _parse_verify_response(raw)