from fastapi.testclient import TestClient

from websec_lab.assessment.contracts import (
    CheckDefinition,
    Observation,
)
from websec_lab.assessment.models import CheckStatus, Severity


def check_frame_protection(
    client: TestClient,
) -> Observation:
    response = client.get("/docs")

    if response.status_code != 200:
        return Observation(
            CheckStatus.ERROR,
            f"Unexpected HTTP status: {response.status_code}.",
        )

    policy = response.headers.get(
        "Content-Security-Policy", ""
    )

    directives = [
        directive.strip().lower().split()
        for directive in policy.split(";")
    ]

    for directive in directives:
        if directive and directive[0] == "frame-ancestors":
            if directive[1:] in (["'none'"], ["'self'"]):
                return Observation(
                    CheckStatus.PASS,
                    "Restrictive CSP frame-ancestors policy found.",
                )

            return Observation(
                CheckStatus.FAIL,
                "CSP framing policy does not satisfy "
                "the lab security requirements.",
            )

    frame_options = response.headers.get(
        "X-Frame-Options", ""
    ).strip().upper()

    if frame_options in {"DENY", "SAMEORIGIN"}:
        return Observation(
            CheckStatus.PASS,
            "Restrictive X-Frame-Options header found.",
        )

    return Observation(
        CheckStatus.FAIL,
        "Expected framing protection was not found.",
    )


def check_referrer_policy(
    client: TestClient,
) -> Observation:
    response = client.get("/docs")

    if response.status_code != 200:
        return Observation(
            CheckStatus.ERROR,
            f"Unexpected HTTP status: {response.status_code}.",
        )

    policy = response.headers.get(
        "Referrer-Policy", ""
    ).strip().lower()

    accepted_policies = {
        "no-referrer",
        "same-origin",
        "strict-origin",
        "strict-origin-when-cross-origin",
    }

    if policy in accepted_policies:
        return Observation(
            CheckStatus.PASS,
            "An accepted explicit referrer policy was found.",
        )

    return Observation(
        CheckStatus.FAIL,
        "No accepted explicit referrer policy was found.",
    )


HEADER_CHECKS = (
    CheckDefinition(
        check_id="HDR-002",
        title="Clickjacking Protection",
        category="Security Misconfiguration",
        reference="OWASP A02:2025",
        endpoint="GET /docs",
        severity=Severity.LOW,
        recommendation=(
            "Configure a restrictive frame-ancestors CSP "
            "directive or an appropriate X-Frame-Options header."
        ),
        evaluate=check_frame_protection,
    ),
    CheckDefinition(
        check_id="HDR-003",
        title="Referrer Policy",
        category="Security Misconfiguration",
        reference="OWASP A02:2025",
        endpoint="GET /docs",
        severity=Severity.INFO,
        recommendation=(
            "Configure an explicit restrictive Referrer-Policy."
        ),
        evaluate=check_referrer_policy,
    ),
)