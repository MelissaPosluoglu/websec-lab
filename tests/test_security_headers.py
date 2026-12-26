import pytest

from fastapi.testclient import TestClient

from websec_lab.lab.main import create_app


@pytest.mark.parametrize(
    "path,expected_status",
    [
        ("/docs", 200),
        ("/health", 200),
        ("/unknown", 404),
        ("/auth/me", 401),
    ],
)
def test_security_headers_are_applied(
    tmp_path,
    path,
    expected_status,
):
    with TestClient(
        create_app(tmp_path / "headers.db")
    ) as client:
        response = client.get(path)

    assert response.status_code == expected_status

    assert response.headers[
        "X-Content-Type-Options"
    ] == "nosniff"

    assert response.headers[
        "X-Frame-Options"
    ] == "DENY"

    assert response.headers[
        "Content-Security-Policy"
    ] == "frame-ancestors 'none'"

    assert response.headers[
        "Referrer-Policy"
    ] == "no-referrer"

    if expected_status == 401:
        assert response.headers["Cache-Control"] == "no-store"