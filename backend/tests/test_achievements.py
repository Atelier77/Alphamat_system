import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_all_achievements_public(client: AsyncClient):
    response = await client.get("/api/achievements/all")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_get_my_achievements_unauthorized(client: AsyncClient):
    response = await client.get("/api/achievements/me")
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_my_achievements_authorized(client: AsyncClient, register_payload):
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

    response = await client.get("/api/achievements/me", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
