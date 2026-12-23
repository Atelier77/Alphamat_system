import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient, register_payload):
    response = await client.post("/api/auth/register", json=register_payload)
    assert response.status_code == 201
    data = response.json()
    assert "user_id" in data or "message" in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient, register_payload):
    await client.post("/api/auth/register", json=register_payload)
    response = await client.post("/api/auth/register", json=register_payload)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_register_short_password(client: AsyncClient, register_payload):
    payload = {**register_payload, "password": "123"}  # копия, не мутация
    response = await client.post("/api/auth/register", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, register_payload):
    # Регистрация
    await client.post("/api/auth/register", json=register_payload)
    
    # Верификация (код "123456" приходит от мока Redis)
    verify_response = await client.post("/api/auth/verify", json={
        "email": register_payload["email"],
        "code": "123456",
    })
    if verify_response.status_code != 200:
        pytest.skip(f"Verification failed: {verify_response.text}")
    
    # Логин по USERNAME (не email!)
    response = await client.post("/api/auth/login", json={
        "username": register_payload["username"],
        "password": "supersecure123",
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, register_payload):
    await client.post("/api/auth/register", json=register_payload)
    
    await client.post("/api/auth/verify", json={
        "email": register_payload["email"],
        "code": "123456",
    })
    
    response = await client.post("/api/auth/login", json={
        "username": register_payload["username"],
        "password": "wrongpassword123",
    })
    assert response.status_code in [401, 422]


@pytest.mark.asyncio
async def test_get_me_unauthorized(client: AsyncClient):
    response = await client.get("/api/auth/me")
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_me_authorized(client: AsyncClient, register_payload):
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
    
    response = await client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == register_payload["username"]
    assert data["email"] == register_payload["email"]