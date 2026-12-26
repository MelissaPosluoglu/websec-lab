from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from websec_lab.lab.auth import hash_password
from websec_lab.lab.main import create_app
from websec_lab.lab.models import UserRecord, UserRole


PASSWORD = "synthetic-lab-passphrase"


@pytest.fixture
def app(tmp_path):
    return create_app(tmp_path / "authorization.db")


@pytest.fixture
def client(app):
    with TestClient(app) as client:
        yield client


def login(client, username):
    response = client.post(
        "/auth/login",
        json={
            "username": username,
            "password": PASSWORD,
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def register(client, username):
    response = client.post(
        "/auth/register",
        json={
            "username": username,
            "password": PASSWORD,
        },
    )

    assert response.status_code == 201

    return response.json(), login(client, username)


def create_document(client, headers):
    response = client.post(
        "/documents",
        headers=headers,
        json={
            "title": "Security notes",
            "content": "Synthetic confidential data.",
        },
    )

    assert response.status_code == 201

    return response.json()


@pytest.mark.parametrize(
    "method,path",
    [
        ("GET", "/documents"),
        ("POST", "/documents"),
        ("GET", f"/documents/{uuid4()}"),
    ],
)
def test_document_endpoint_requires_authentication(
    client, method, path
):
    options = {}

    if method == "POST":
        options["json"] = {
            "title": "Test",
            "content": "Synthetic data.",
        }

    response = client.request(method, path, **options)

    assert response.status_code == 401


def test_document_owner_is_assigned_by_server(client):
    user, headers = register(client, "alice")

    document = create_document(client, headers)

    assert document["owner_id"] == user["id"]


def test_owner_can_retrieve_document(client):
    _, headers = register(client, "alice")

    document = create_document(client, headers)

    response = client.get(
        f"/documents/{document['id']}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json() == document


def test_document_listing_is_owner_scoped(client):
    _, alice_headers = register(client, "alice")
    _, bob_headers = register(client, "bob")

    alice_document = create_document(
        client, alice_headers
    )

    bob_document = create_document(
        client, bob_headers
    )

    alice_response = client.get(
        "/documents", headers=alice_headers
    )

    bob_response = client.get(
        "/documents", headers=bob_headers
    )

    assert alice_response.json() == [alice_document]
    assert bob_response.json() == [bob_document]


def test_cross_account_access_is_rejected(client):
    _, alice_headers = register(client, "alice")
    _, bob_headers = register(client, "bob")

    document = create_document(
        client, alice_headers
    )

    forbidden_document = client.get(
        f"/documents/{document['id']}",
        headers=bob_headers,
    )

    missing_document = client.get(
        f"/documents/{uuid4()}",
        headers=bob_headers,
    )

    assert forbidden_document.status_code == 404
    assert missing_document.status_code == 404
    assert forbidden_document.json() == missing_document.json()


def test_client_cannot_assign_document_owner(client):
    _, headers = register(client, "alice")

    response = client.post(
        "/documents",
        headers=headers,
        json={
            "title": "Test document",
            "content": "Synthetic data.",
            "owner_id": str(uuid4()),
        },
    )

    assert response.status_code == 422


def test_admin_endpoint_requires_authentication(client):
    response = client.get("/admin/statistics")

    assert response.status_code == 401


def test_regular_user_cannot_access_admin_endpoint(client):
    _, headers = register(client, "alice")

    response = client.get(
        "/admin/statistics",
        headers=headers,
    )

    assert response.status_code == 403


def test_admin_can_access_statistics(app, client):
    _, alice_headers = register(client, "alice")

    document = create_document(client, alice_headers)

    administrator = UserRecord(
        id=uuid4(),
        username="admin-test",
        role=UserRole.ADMIN,
    )

    app.state.repository.add_user_with_credentials(
        administrator,
        hash_password(PASSWORD),
    )

    admin_headers = login(client, "admin-test")

    response = client.get(
        "/admin/statistics",
        headers=admin_headers,
    )

    assert response.status_code == 200

    assert response.json() == {
        "users": 2,
        "documents": 1,
    }

    private_document = client.get(
        f"/documents/{document['id']}",
        headers=admin_headers,
    )

    assert private_document.status_code == 404