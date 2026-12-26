import pytest

from fastapi.testclient import TestClient

from websec_lab.lab.main import create_app


PASSWORD = "synthetic-lab-passphrase"


@pytest.fixture
def client(tmp_path):
    with TestClient(
        create_app(tmp_path / "api.db")
    ) as client:
        yield client


def register(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "alice",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 201
    return response.json()


def login(client):
    response = client.post(
        "/auth/login",
        json={
            "username": "alice",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 200
    return response.json()


def authorization_headers(client):
    token = login(client)["access_token"]

    return {
        "Authorization": f"Bearer {token}",
    }


def test_registration_does_not_expose_credentials(client):
    user = register(client)

    assert user["username"] == "alice"
    assert user["role"] == "user"
    assert set(user) == {"id", "username", "role"}


def test_duplicate_registration_is_rejected(client):
    register(client)

    response = client.post(
        "/auth/register",
        json={
            "username": "alice",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 409


def test_login_issues_bearer_token(client):
    register(client)
    token = login(client)

    assert token["token_type"] == "bearer"
    assert len(token["access_token"]) == 43
    assert isinstance(token["expires_at"], int)


def test_login_failures_are_indistinguishable(client):
    register(client)

    wrong_password = client.post(
        "/auth/login",
        json={
            "username": "alice",
            "password": "incorrect-password",
        },
    )

    unknown_user = client.post(
        "/auth/login",
        json={
            "username": "unknown",
            "password": "incorrect-password",
        },
    )

    assert wrong_password.status_code == 401
    assert unknown_user.status_code == 401
    assert wrong_password.json() == unknown_user.json()


def test_me_requires_authentication(client):
    response = client.get("/auth/me")

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_me_rejects_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_me_returns_authenticated_user(client):
    registered_user = register(client)

    response = client.get(
        "/auth/me",
        headers=authorization_headers(client),
    )

    assert response.status_code == 200
    assert response.json() == registered_user


def test_logout_invalidates_token(client):
    register(client)
    headers = authorization_headers(client)

    response = client.post(
        "/auth/logout",
        headers=headers,
    )

    assert response.status_code == 204

    response = client.get(
        "/auth/me",
        headers=headers,
    )

    assert response.status_code == 401


def test_validation_does_not_reflect_password(client):
    password = "short-secret"

    response = client.post(
        "/auth/register",
        json={
            "username": "alice",
            "password": password,
        },
    )

    assert response.status_code == 422
    assert password not in response.text


def test_registration_rejects_client_supplied_role(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "alice",
            "password": PASSWORD,
            "role": "admin",
        },
    )

    assert response.status_code == 422