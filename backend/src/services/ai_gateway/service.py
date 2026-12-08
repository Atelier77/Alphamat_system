import json
import httpx
from src.config import settings
from src.shared.redis_client import redis_client


async def classify_and_solve(description: str) -> tuple[str, str]:
    cache_key = f"ai_cache:{hash(description)}"
    cached = await redis_client.get(cache_key)
    if cached:
        data = json.loads(cached)
        return data["category"], data["solution"]

    prompt = f"""Классифицируй задачу по теме высшей математики и дай краткое решение.

Задача: {description}

Ответь в формате JSON:
{{"category": "...", "solution": "..."}}"""

    async with httpx.AsyncClient() as client:
        response = await client.post(
            settings.GROK_API_URL,
            headers={
                "Authorization": f"Bearer {settings.GROK_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
            },
            timeout=30.0,
        )
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]

    category = "Высшая математика"
    solution = content

    await redis_client.setex(
        cache_key, 3600, json.dumps({"category": category, "solution": solution})
    )

    return category, solution


async def generate_exercise(theory: str, difficulty: str = "medium") -> str:
    prompt = f"""Сгенерируй проверочное задание по теме:
{theory}

Сложность: {difficulty}

Верни только текст задания."""

    async with httpx.AsyncClient() as client:
        response = await client.post(
            settings.GROK_API_URL,
            headers={
                "Authorization": f"Bearer {settings.GROK_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
            },
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]


async def verify_solution(exercise: str, user_solution: str) -> dict:
    prompt = f"""Проверь решение задачи.

Задача: {exercise}
Решение пользователя: {user_solution}

Ответь в формате JSON:
{{"is_correct": true/false, "feedback": "..."}}"""

    async with httpx.AsyncClient() as client:
        response = await client.post(
            settings.GROK_API_URL,
            headers={
                "Authorization": f"Bearer {settings.GROK_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
            },
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    