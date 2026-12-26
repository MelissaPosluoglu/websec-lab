from dataclasses import replace

import pytest
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from websec_lab.assessment.checks import DEFAULT_CHECKS
from websec_lab.assessment.engine import (
    run_assessment,
    run_checks,
)
from websec_lab.assessment.models import (
    CheckStatus,
    Severity,
)


def test_assessment_executes_default_checks():
    report = run_assessment()

    assert len(report.results) == len(DEFAULT_CHECKS) == 8

    results = {
        result.check_id: result
        for result in report.results
    }

    assert results["AUTH-001"].status == CheckStatus.PASS

    assert results["HDR-001"].status in (
        CheckStatus.PASS,
        CheckStatus.FAIL,
    )


@pytest.mark.parametrize(
    "header,expected_status",
    [
        (None, CheckStatus.FAIL),
        ("nosniff", CheckStatus.PASS),
    ],
)
def test_content_type_header_check(
    header, expected_status,
):
    app = FastAPI(docs_url=None)

    @app.get("/docs")
    def docs():
        headers = {}

        if header is not None:
            headers["X-Content-Type-Options"] = header

        return HTMLResponse(
            "<html>Test application</html>",
            headers=headers,
        )

    with TestClient(app) as client:
        report = run_checks(client, [DEFAULT_CHECKS[0]])

    result = report.results[0]

    assert result.status == expected_status

    if expected_status == CheckStatus.FAIL:
        assert result.severity == Severity.LOW
        assert report.findings == [result]
    else:
        assert result.severity is None
        assert report.findings == []


def test_check_execution_error_is_not_a_finding():
    def failing_check(client):
        raise RuntimeError("Simulated failure")

    check = replace(
        DEFAULT_CHECKS[0],
        evaluate=failing_check,
    )

    with TestClient(FastAPI()) as client:
        report = run_checks(client, [check])

    assert report.results[0].status == CheckStatus.ERROR
    assert report.results[0].severity is None
    assert report.findings == []


def test_missing_endpoint_produces_error():
    app = FastAPI(docs_url=None)

    with TestClient(app) as client:
        report = run_checks(client, [DEFAULT_CHECKS[0]])

    assert report.results[0].status == CheckStatus.ERROR



@pytest.mark.parametrize(
    "check_id,headers,expected_status",
    [
        ("HDR-002", {}, CheckStatus.FAIL),
        (
            "HDR-002",
            {"X-Frame-Options": "DENY"},
            CheckStatus.PASS,
        ),
        (
            "HDR-002",
            {"Content-Security-Policy": "frame-ancestors 'none'"},
            CheckStatus.PASS,
        ),
        ("HDR-003", {}, CheckStatus.FAIL),
        (
            "HDR-003",
            {"Referrer-Policy": "no-referrer"},
            CheckStatus.PASS,
        ),
    ],
)
def test_additional_header_checks(
    check_id, headers, expected_status,
):
    app = FastAPI(docs_url=None)

    @app.get("/docs")
    def docs():
        return HTMLResponse(
            "<html>Test application</html>",
            headers=headers,
        )

    check = next(
        item
        for item in DEFAULT_CHECKS
        if item.check_id == check_id
    )

    with TestClient(app) as client:
        report = run_checks(client, [check])

    assert report.results[0].status == expected_status


def test_access_checks_pass_on_reference_application():
    report = run_assessment()

    results = {
        result.check_id: result.status
        for result in report.results
    }

    for check_id in (
        "AUTH-001",
        "AUTH-002",
        "AUTH-003",
        "AUTHZ-001",
        "AUTHZ-002",
    ):
        assert results[check_id] == CheckStatus.PASS