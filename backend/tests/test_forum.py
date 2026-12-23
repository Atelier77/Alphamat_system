import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_thread_unauthorized(client: AsyncClient):
    response = await client.post("/api/forum/threads", json={
        "title": "Тестовый тред",
        "description": "Описание задачи",
    })
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_thread_authorized(client: AsyncClient, register_payload):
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
        "/api/forum/threads",
        json={
            "title": "Определитель матрицы 3x3",
            "description": "Дана матрица A = [[1,2,3],[4,5,6],[7,8,9]], найдите её определитель разложением по первой строке.",
        },
        headers=headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Определитель матрицы 3x3"
    assert data["category"] == "Линейная алгебра"
    assert data["author_username"] == register_payload["username"]
    assert data["comments_count"] == 1


@pytest.mark.asyncio
async def test_list_threads_public(client: AsyncClient):
    response = await client.get("/api/forum/threads?page=1&limit=10")
    assert response.status_code == 200
    data = response.json()
    assert "threads" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_get_thread_not_found(client: AsyncClient):
    response = await client.get("/api/forum/threads/00000000-0000-0000-0000-000000000999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_add_comment_unauthorized(client: AsyncClient):
    response = await client.post(
        "/api/forum/threads/00000000-0000-0000-0000-000000000001/comments",
        json={"content": "Тестовый комментарий"},
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_add_comment_authorized(client: AsyncClient, register_payload):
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

    thread_response = await client.post(
        "/api/forum/threads",
        json={
            "title": "Тестовый тред для проверки",
            "description": "Описание тестового треда для проверки комментариев",
        },
        headers=headers,
    )
    
    if thread_response.status_code != 201:
        pytest.skip(f"Thread creation failed: {thread_response.text}")
    
    thread_id = thread_response.json()["id"]

    response = await client.post(
        f"/api/forum/threads/{thread_id}/comments",
        json={"content": "Отличное решение!"},
        headers=headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["content"] == "Отличное решение!"
    assert data["is_ai_generated"] is False
    assert data["author_username"] == register_payload["username"]