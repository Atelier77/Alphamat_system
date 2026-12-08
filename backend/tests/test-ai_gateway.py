import pytest
from unittest.mock import AsyncMock, patch
from src.services.ai_gateway.service import (classify_and_solve, generate_exercise, verify_solution, _parse_json_response)


@pytest.mark.asyncio
async def test_classify_and_solve_linear_algebra():
    category, solution = await classify_and_solve(
        "Найдите определитель матрицы 3x3 разложением по первой строке"
    )
    assert category == "Линейная алгебра"
    assert "разложение" in solution.lower() or "строке" in solution.lower()


@pytest.mark.asyncio
async def test_classify_and_solve_probability():
    category, solution = await classify_and_solve(
        "Найдите вероятность события A при условии B"
    )
    assert category == "Теория вероятностей"
    assert len(solution) > 10


@pytest.mark.asyncio
async def test_classify_and_solve_math_analysis():
    category, solution = await classify_and_solve(
        "Вычислите интеграл от x^2 по dx от 0 до 1"
    )
    assert category == "Математический анализ"


@pytest.mark.asyncio
async def test_classify_and_solve_caching():
    description = "Тестовая задача для кэширования"
    
    cat1, sol1 = await classify_and_solve(description)
    
    cat2, sol2 = await classify_and_solve(description)
    
    assert cat1 == cat2
    assert sol1 == sol2


@pytest.mark.asyncio
async def test_generate_exercise():
    theory = "Определитель матрицы и его свойства"
    exercise = await generate_exercise(theory, difficulty="medium")
    assert isinstance(exercise, str)
    assert len(exercise) > 10


@pytest.mark.asyncio
async def test_verify_solution_correct():
    result = await verify_solution("2+2", "4")
    assert result["is_correct"] is True
    assert "feedback" in result


@pytest.mark.asyncio
async def test_verify_solution_short():
    result = await verify_solution("Решите уравнение", "да")
    assert result["is_correct"] is False


def test_parse_json_response_valid():
    content = '{"category": "Линейная алгебра", "solution": "Решение"}'
    category, solution = _parse_json_response(content)
    assert category == "Линейная алгебра"
    assert solution == "Решение"


def test_parse_json_response_with_markdown():
    content = '```json\n{"category": "Матан", "solution": "Интеграл"}\n```'
    category, solution = _parse_json_response(content)
    assert category == "Матан"
    assert solution == "Интеграл"


def test_parse_json_response_invalid():
    category, solution = _parse_json_response("это не json")
    assert category == "Высшая математика"
    assert solution == "это не json"
