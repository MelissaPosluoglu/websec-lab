from datetime import datetime, timezone

import pytest

from websec_lab.assessment.comparison import (
    Outcome,
    compare_assessments,
)
from websec_lab.assessment.models import (
    AssessmentReport,
    CheckResult,
    CheckStatus,
    Severity,
)
from websec_lab.assessment.reporting import render_markdown


def make_report(
    status: CheckStatus,
    retest: bool = False,
    check_id: str = "TEST-001",
) -> AssessmentReport:

    return AssessmentReport(
        target="Test application",
        generated_at=datetime(
            2026,
            1,
            2 if retest else 1,
            tzinfo=timezone.utc,
        ),
        results=[
            CheckResult(
                check_id=check_id,
                title="Example Security Check",
                category="Security Misconfiguration",
                reference="Test reference",
                endpoint="GET /health",
                status=status,
                severity=(
                    Severity.LOW
                    if status == CheckStatus.FAIL
                    else None
                ),
                evidence="Synthetic test evidence.",
                recommendation="Apply the required protection.",
            )
        ],
    )


@pytest.mark.parametrize(
    "before,after,expected",
    [
        (
            CheckStatus.FAIL,
            CheckStatus.PASS,
            Outcome.RESOLVED,
        ),
        (
            CheckStatus.FAIL,
            CheckStatus.FAIL,
            Outcome.PERSISTENT,
        ),
        (
            CheckStatus.PASS,
            CheckStatus.FAIL,
            Outcome.REGRESSION,
        ),
        (
            CheckStatus.PASS,
            CheckStatus.PASS,
            Outcome.UNCHANGED,
        ),
        (
            CheckStatus.FAIL,
            CheckStatus.ERROR,
            Outcome.INCONCLUSIVE,
        ),
        (
            CheckStatus.NOT_APPLICABLE,
            CheckStatus.PASS,
            Outcome.INCONCLUSIVE,
        ),
    ],
)
def test_comparison_outcomes(
    before,
    after,
    expected,
):
    baseline = make_report(before)
    retest = make_report(after, retest=True)

    comparison = compare_assessments(
        baseline,
        retest,
    )

    assert comparison.checks[0].outcome == expected


def test_different_check_catalogs_are_rejected():

    baseline = make_report(CheckStatus.FAIL)

    retest = make_report(
        CheckStatus.PASS,
        retest=True,
        check_id="TEST-002",
    )

    with pytest.raises(
        ValueError,
        match="Check catalogs differ",
    ):
        compare_assessments(baseline, retest)


def test_duplicate_check_identifiers_are_rejected():

    baseline = make_report(CheckStatus.FAIL)
    baseline.results.append(baseline.results[0])

    retest = make_report(
        CheckStatus.PASS,
        retest=True,
    )

    with pytest.raises(
        ValueError,
        match="Duplicate check identifiers",
    ):
        compare_assessments(baseline, retest)


def test_markdown_report_contains_remediation_results():

    baseline = make_report(CheckStatus.FAIL)

    retest = make_report(
        CheckStatus.PASS,
        retest=True,
    )

    comparison = compare_assessments(
        baseline,
        retest,
    )

    report = render_markdown(comparison)

    assert "Resolved findings: 1" in report
    assert "TEST-001" in report
    assert "RESOLVED" in report
    assert "Synthetic test evidence." in report