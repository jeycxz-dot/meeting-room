from fastapi import status


def test_register(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "password": "secret123",
            "role": "employee",
        },
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["username"] == "testuser"


def test_login(client):
    client.post(
        "/auth/register",
        json={
            "username": "testuser2",
            "password": "secret123",
            "role": "employee",
        },
    )

    response = client.post(
        "/auth/token",
        data={
            "username": "testuser2",
            "password": "secret123",
        },
    )
    assert response.status_code == status.HTTP_200_OK
    assert "access_token" in response.json()
