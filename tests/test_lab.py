from fastapi.testclient import TestClient

from websec_lab.lab.main import create_app


def test_health_endpoint():
    with TestClient(create_app()) as client:
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json() == {
            "service": "websec-lab",
            "status": "ok",
        }


def test_unknown_endpoint_returns_not_found():
    with TestClient(create_app()) as client:
        response = client.get("/unknown")

        assert response.status_code == 404