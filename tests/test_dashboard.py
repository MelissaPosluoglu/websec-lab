import json
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from websec_lab.assessment.models import (
    AssessmentReport,
    CheckResult,
    CheckStatus,
    Severity,
)
from websec_lab.dashboard.main import create_dashboard
from websec_lab.dashboard.public_demo import build_public_demo


@pytest.fixture
def reports_directory(tmp_path):

    baseline = AssessmentReport(
        target="Synthetic test application",
        generated_at=datetime(
            2026, 1, 1, tzinfo=timezone.utc
        ),
        results=[
            CheckResult(
                check_id="TEST-001",
                title="Security Header Check",
                category="Security Misconfiguration",
                reference="Test reference",
                endpoint="GET /health",
                status=CheckStatus.FAIL,
                severity=Severity.LOW,
                evidence="Required header is missing.",
                recommendation="Configure the required header.",
            )
        ],
    )

    retest = baseline.model_copy(deep=True)

    retest.generated_at = datetime(
        2026, 1, 2, tzinfo=timezone.utc
    )

    retest.results[0].status = CheckStatus.PASS
    retest.results[0].severity = None
    retest.results[0].evidence = "Required header is present."

    (tmp_path / "baseline-assessment.json").write_text(
        baseline.model_dump_json(),
        encoding="utf-8",
    )

    (tmp_path / "retest-assessment.json").write_text(
        retest.model_dump_json(),
        encoding="utf-8",
    )

    return tmp_path


def test_dashboard_health(reports_directory):

    client = TestClient(
        create_dashboard(reports_directory)
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_dashboard_returns_assessment(reports_directory):

    client = TestClient(
        create_dashboard(reports_directory)
    )

    response = client.get("/api/assessment")

    assert response.status_code == 200

    data = response.json()

    assert data["summary"]["total_checks"] == 1
    assert data["summary"]["baseline_findings"] == 1
    assert data["summary"]["retest_findings"] == 0
    assert data["summary"]["resolved"] == 1
    assert data["checks"][0]["outcome"] == "resolved"


def test_dashboard_exports_markdown_report(
    reports_directory,
):

    client = TestClient(
        create_dashboard(reports_directory)
    )

    response = client.get("/api/report")

    assert response.status_code == 200

    assert response.headers["content-type"].startswith(
        "text/markdown"
    )

    assert "attachment" in response.headers[
        "content-disposition"
    ]

    assert "Resolved findings: 1" in response.text
    assert "TEST-001" in response.text


def test_dashboard_handles_missing_reports(tmp_path):

    client = TestClient(
        create_dashboard(tmp_path)
    )

    response = client.get("/api/assessment")

    assert response.status_code == 503


def test_dashboard_handles_invalid_reports(
    reports_directory,
):

    (reports_directory / "baseline-assessment.json").write_text(
        "invalid JSON",
        encoding="utf-8",
    )

    client = TestClient(
        create_dashboard(reports_directory)
    )

    response = client.get("/api/assessment")

    assert response.status_code == 503


def test_dashboard_rejects_incompatible_reports(
    reports_directory,
):

    path = reports_directory / "retest-assessment.json"

    retest = AssessmentReport.model_validate_json(
        path.read_text(encoding="utf-8")
    )

    retest.target = "Different application"

    path.write_text(
        retest.model_dump_json(),
        encoding="utf-8",
    )

    client = TestClient(
        create_dashboard(reports_directory)
    )

    response = client.get("/api/assessment")

    assert response.status_code == 503




def test_dashboard_serves_index(reports_directory):
    client = TestClient(create_dashboard(reports_directory))

    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "websec-lab" in response.text
    assert "/static/dashboard.css" in response.text
    assert "/static/dashboard.js" in response.text


def test_dashboard_serves_stylesheet(reports_directory):
    client = TestClient(create_dashboard(reports_directory))

    response = client.get("/static/dashboard.css")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/css")
    assert ":root" in response.text


def test_dashboard_serves_javascript(reports_directory):
    client = TestClient(create_dashboard(reports_directory))

    response = client.get("/static/dashboard.js")

    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]
    assert "/api/assessment" in response.text


def test_public_demo_contains_only_static_assets(reports_directory, tmp_path):
    output = build_public_demo(reports_directory, tmp_path / "public-demo")
    files = {
        path.relative_to(output).as_posix()
        for path in output.rglob("*")
        if path.is_file()
    }
    assert files == {
        "index.html",
        "static/dashboard.css",
        "static/dashboard.js",
        "data/assessment.json",
        "data/security-assessment.md",
        ".nojekyll",
    }
    index = (output / "index.html").read_text(encoding="utf-8")
    assert 'data-mode="public"' in index
    assert 'href="./static/dashboard.css"' in index
    assert 'src="./static/dashboard.js"' in index
    assert 'href="./data/security-assessment.md"' in index
    assert 'href="/docs"' not in index
    assert "Public demo: recorded results" in index


def test_public_demo_matches_dashboard_reports(reports_directory, tmp_path):
    client = TestClient(create_dashboard(reports_directory))
    output = build_public_demo(reports_directory, tmp_path / "public-demo")

    exported = json.loads(
        (output / "data/assessment.json").read_text(encoding="utf-8")
    )
    assert exported == client.get("/api/assessment").json()
    assert (
        output / "data/security-assessment.md"
    ).read_text(encoding="utf-8") == client.get("/api/report").text


def test_public_demo_rejects_unexpected_output(reports_directory, tmp_path):
    output = build_public_demo(reports_directory, tmp_path / "public-demo")
    assert build_public_demo(reports_directory, output) == output
    unexpected = output / "private.db"
    unexpected.write_text("synthetic marker", encoding="utf-8")
    with pytest.raises(ValueError, match="Unexpected public demo output"):
        build_public_demo(reports_directory, output)
    assert unexpected.exists()
