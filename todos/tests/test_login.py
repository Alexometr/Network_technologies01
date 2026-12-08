import httpx
import pytest


@pytest.mark.asyncio
async def test_sign_new_user(default_client: httpx.AsyncClient) -> None:
    payload = {
        "email": "testuser@packt.com",
        "password": "testpassword"
    }
    response = await default_client.post("/user/signup", json=payload)
    print(f"\n[POST /user/signup] Ожидаемый код: 200 | Полученный код: {response.status_code}")
    assert response.status_code == 200
    assert response.json() == {"message": "User created successfully"}


@pytest.mark.asyncio
async def test_sign_user_in(default_client: httpx.AsyncClient) -> None:
    payload = {
        "email": "testuser@packt.com",
        "password": "testpassword"
    }
    response = await default_client.post("/user/signin", json=payload)
    print(f"\n[POST /user/signin] Ожидаемый код: 200 | Полученный код: {response.status_code}")
    assert response.status_code == 200
    assert response.json() == {"message": "User signed in successfully."}
