from dataclasses import dataclass, field
from uuid import uuid4

from fastapi.testclient import TestClient

from websec_lab.assessment.contracts import (
    CheckDefinition,
    Observation,
)
from websec_lab.assessment.models import CheckStatus, Severity


PASSWORD = "synthetic-assessment-passphrase"


@dataclass(frozen=True)
class LabAccount:
    username: str
    user_id: str
    headers: dict[str, str] = field(repr=False)


def _register_and_login(client: TestClient) -> LabAccount:
    username = f"assessment-{uuid4().hex}"

    registration = client.post(
        "/auth/register",
        json={
            "username": username,
            "password": PASSWORD,
        },
    )

    if registration.status_code != 201:
        raise RuntimeError("Account setup failed.")

    user = registration.json()

    if user.get("role") != "user":
        raise RuntimeError("Unexpected account role.")

    login = client.post(
        "/auth/login",
        json={
            "username": username,
            "password": PASSWORD,
        },
    )

    if login.status_code != 200:
        raise RuntimeError("Authentication setup failed.")

    token = login.json()["access_token"]

    return LabAccount(
        username=username,
        user_id=user["id"],
        headers={"Authorization": f"Bearer {token}"},
    )


def check_session_revocation(
    client: TestClient,
) -> Observation:
    account = _register_and_login(client)

    before = client.get(
        "/auth/me",
        headers=account.headers,
    )

    if before.status_code != 200:
        return Observation(
            CheckStatus.ERROR,
            "Could not establish an authenticated session.",
        )

    logout = client.post(
        "/auth/logout",
        headers=account.headers,
    )

    if logout.status_code != 204:
        return Observation(
            CheckStatus.ERROR,
            "Logout could not be completed.",
        )

    after = client.get(
        "/auth/me",
        headers=account.headers,
    )

    if after.status_code == 401:
        return Observation(
            CheckStatus.PASS,
            "Previously issued session was rejected after logout.",
        )

    if after.status_code == 200:
        return Observation(
            CheckStatus.FAIL,
            "Session remained valid after logout.",
        )

    return Observation(
        CheckStatus.ERROR,
        f"Unexpected HTTP status: {after.status_code}.",
    )


def check_login_error_consistency(
    client: TestClient,
) -> Observation:
    account = _register_and_login(client)

    invalid_password = "incorrect-synthetic-password"

    wrong_password = client.post(
        "/auth/login",
        json={
            "username": account.username,
            "password": invalid_password,
        },
    )

    unknown_user = client.post(
        "/auth/login",
        json={
            "username": f"unknown-{uuid4().hex}",
            "password": invalid_password,
        },
    )

    if (
        wrong_password.status_code == 401
        and unknown_user.status_code == 401
        and wrong_password.json() == unknown_user.json()
    ):
        return Observation(
            CheckStatus.PASS,
            "Invalid login responses are equivalent.",
        )

    if (
        400 <= wrong_password.status_code < 500
        and 400 <= unknown_user.status_code < 500
        and (
            wrong_password.status_code != unknown_user.status_code
            or wrong_password.text != unknown_user.text
        )
    ):
        return Observation(
            CheckStatus.FAIL,
            "Login responses reveal distinguishable "
            "authentication failure conditions.",
        )

    return Observation(
        CheckStatus.ERROR,
        "Unexpected authentication response.",
    )


def check_cross_account_access(
    client: TestClient,
) -> Observation:
    owner = _register_and_login(client)
    other_user = _register_and_login(client)

    creation = client.post(
        "/documents",
        headers=owner.headers,
        json={
            "title": "Synthetic assessment document",
            "content": "Synthetic confidential data.",
        },
    )

    if creation.status_code != 201:
        return Observation(
            CheckStatus.ERROR,
            "Synthetic document setup failed.",
        )

    document = creation.json()

    if document["owner_id"] != owner.user_id:
        return Observation(
            CheckStatus.ERROR,
            "Unexpected document ownership.",
        )

    endpoint = f"/documents/{document['id']}"

    legitimate_access = client.get(
        endpoint,
        headers=owner.headers,
    )

    if legitimate_access.status_code != 200:
        return Observation(
            CheckStatus.ERROR,
            "Owner access could not be verified.",
        )

    cross_account_access = client.get(
        endpoint,
        headers=other_user.headers,
    )

    if cross_account_access.status_code in {403, 404}:
        return Observation(
            CheckStatus.PASS,
            "Cross-account document access was rejected.",
        )

    if cross_account_access.status_code == 200:
        return Observation(
            CheckStatus.FAIL,
            "A different synthetic account received "
            "a successful response for the test document.",
        )

    return Observation(
        CheckStatus.ERROR,
        f"Unexpected HTTP status: "
        f"{cross_account_access.status_code}.",
    )


def check_admin_access(
    client: TestClient,
) -> Observation:
    account = _register_and_login(client)

    response = client.get(
        "/admin/statistics",
        headers=account.headers,
    )

    if response.status_code == 403:
        return Observation(
            CheckStatus.PASS,
            "Administrative access by a regular user was rejected.",
        )

    if response.status_code == 200:
        return Observation(
            CheckStatus.FAIL,
            "Administrative endpoint accepted a regular user.",
        )

    return Observation(
        CheckStatus.ERROR,
        f"Unexpected HTTP status: {response.status_code}.",
    )


ACCESS_CHECKS = (
    CheckDefinition(
        check_id="AUTH-002",
        title="Session Revocation",
        category="Authentication Failures",
        reference="OWASP A07:2025",
        endpoint="POST /auth/logout",
        severity=Severity.HIGH,
        recommendation=(
            "Invalidate session tokens server-side after logout."
        ),
        evaluate=check_session_revocation,
    ),
    CheckDefinition(
        check_id="AUTH-003",
        title="Login Error Consistency",
        category="Authentication Failures",
        reference="OWASP A07:2025",
        endpoint="POST /auth/login",
        severity=Severity.LOW,
        recommendation=(
            "Return equivalent responses for invalid credentials "
            "and unknown accounts."
        ),
        evaluate=check_login_error_consistency,
    ),
    CheckDefinition(
        check_id="AUTHZ-001",
        title="Object-Level Authorization",
        category="Broken Object Level Authorization",
        reference="OWASP API1:2023",
        endpoint="GET /documents/{document_id}",
        severity=Severity.HIGH,
        recommendation=(
            "Enforce document ownership for each resource access."
        ),
        evaluate=check_cross_account_access,
    ),
    CheckDefinition(
        check_id="AUTHZ-002",
        title="Function-Level Authorization",
        category="Broken Function Level Authorization",
        reference="OWASP API5:2023",
        endpoint="GET /admin/statistics",
        severity=Severity.MEDIUM,
        recommendation=(
            "Enforce administrator role requirements server-side."
        ),
        evaluate=check_admin_access,
    ),
)