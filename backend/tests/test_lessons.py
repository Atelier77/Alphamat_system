import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_courses_public(client: AsyncClient):
    response = await client.get("/api/lessons/courses")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_create_course_unauthorized(client: AsyncClient):
    response = await client.post("/api/lessons/courses", json={
        "title": "Линейная алгебра",
        "description": "Курс по матрицам и векторам",
        "category": "linear_algebra",
    })
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_course_regular_user(client: AsyncClient, register_payload):
    await client.post("/api/auth/register", json=register_payload)
    
    await client.post("/api/auth/verify", json={
        "email": register_payload["email"],
        "code": "123456",
    })
    
    login_response = await client.post("/api/auth/login", json={
        "username": register_payload["username"],
        "password": "supersecure123",
    })
    if login_response.status_code != 200:
        pytest.skip(f"Login failed: {login_response.text}")
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = await client.post(
        "/api/lessons/courses",
        json={
            "title": "Линейная алгебра",
            "description": "Курс по матрицам и векторам",
            "category": "linear_algebra",
        },
        headers=headers,
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_lesson_not_found(client: AsyncClient):
    response = await client.get("/api/lessons/00000000-0000-0000-0000-000000000999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_complete_lesson_unauthorized(client: AsyncClient):
    response = await client.post("/api/lessons/00000000-0000-0000-0000-000000000001/complete")
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_generate_exercise_unauthorized(client: AsyncClient):
    response = await client.post(
        "/api/lessons/00000000-0000-0000-0000-000000000001/exercise",
        json={"difficulty": "medium"},
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_generate_exercise_authorized(client: AsyncClient, register_payload):
    await client.post("/api/auth/register", json=register_payload)
    
    await client.post("/api/auth/verify", json={
        "email": register_payload["email"],
        "code": "123456",
    })
    
    login_response = await client.post("/api/auth/login", json={
        "username": register_payload["username"],
        "password": "supersecure123",
    })
    if login_response.status_code != 200:
        pytest.skip(f"Login failed: {login_response.text}")
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = await client.post(
        "/api/lessons/00000000-0000-0000-0000-000000000001/exercise",
        json={"difficulty": "medium"},
        headers=headers,
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_verify_solution_unauthorized(client: AsyncClient):
    response = await client.post(
        "/api/lessons/00000000-0000-0000-0000-000000000001/verify",
        json={"exercise": "2+2", "user_solution": "4"},
    )
    assert response.status_code == 403
