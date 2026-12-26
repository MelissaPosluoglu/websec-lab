from collections.abc import Callable
from dataclasses import dataclass

from fastapi.testclient import TestClient

from websec_lab.assessment.models import CheckStatus, Severity


@dataclass(frozen=True)
class Observation:
    status: CheckStatus
    evidence: str


@dataclass(frozen=True)
class CheckDefinition:
    check_id: str
    title: str
    category: str
    reference: str
    endpoint: str
    severity: Severity
    recommendation: str
    evaluate: Callable[[TestClient], Observation]


def check_content_type_options(
    client: TestClient,
) -> Observation:
    response = client.get("/docs")

    content_type = response.headers.get("Content-Type", "")

    if (
        response.status_code != 200
        or "text/html" not in content_type.lower()
    ):
        return Observation(
            CheckStatus.ERROR,
            f"Expected an HTML response, received HTTP "
            f"{response.status_code}.",
        )

    header = response.headers.get(
        "X-Content-Type-Options", ""
    )

    if header.strip().lower() == "nosniff":
        return Observation(
            CheckStatus.PASS,
            "X-Content-Type-Options is set to nosniff.",
        )

    return Observation(
        CheckStatus.FAIL,
        "Expected X-Content-Type-Options: nosniff "
        "was missing or incorrectly configured.",
    )


def check_authentication_required(
    client: TestClient,
) -> Observation:
    response = client.get("/auth/me")

    if response.status_code == 401:
        return Observation(
            CheckStatus.PASS,
            "Unauthenticated request was rejected with HTTP 401.",
        )

    if response.status_code == 200:
        return Observation(
            CheckStatus.FAIL,
            "Protected identity endpoint accepted an "
            "unauthenticated request.",
        )

    return Observation(
        CheckStatus.ERROR,
        f"Unexpected HTTP status: {response.status_code}.",
    )


DEFAULT_CHECKS = (
    CheckDefinition(
        check_id="HDR-001",
        title="Missing Content Type Protection",
        category="Security Misconfiguration",
        reference="OWASP A02:2025",
        endpoint="GET /docs",
        severity=Severity.LOW,
        recommendation=(
            "Configure correct Content-Type values and add "
            "the X-Content-Type-Options: nosniff header."
        ),
        evaluate=check_content_type_options,
    ),
    CheckDefinition(
        check_id="AUTH-001",
        title="Missing Authentication Enforcement",
        category="Authentication Failures",
        reference="OWASP A07:2025",
        endpoint="GET /auth/me",
        severity=Severity.HIGH,
        recommendation=(
            "Require a valid authenticated session before "
            "returning user identity information."
        ),
        evaluate=check_authentication_required,
    ),
)