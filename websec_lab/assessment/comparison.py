from enum import StrEnum

from pydantic import AwareDatetime, BaseModel

from websec_lab.assessment.models import (
    AssessmentReport,
    CheckResult,
    CheckStatus,
)


class Outcome(StrEnum):
    RESOLVED = "resolved"
    PERSISTENT = "persistent"
    REGRESSION = "regression"
    UNCHANGED = "unchanged"
    INCONCLUSIVE = "inconclusive"


class CheckComparison(BaseModel):
    before: CheckResult
    after: CheckResult
    outcome: Outcome


class ComparisonSummary(BaseModel):
    total_checks: int
    baseline_findings: int
    retest_findings: int
    resolved: int
    persistent: int
    regressions: int
    unchanged: int
    inconclusive: int


class AssessmentComparison(BaseModel):
    target: str
    baseline_at: AwareDatetime
    retest_at: AwareDatetime
    summary: ComparisonSummary
    checks: list[CheckComparison]


def _index_report(
    report: AssessmentReport,
) -> dict[str, CheckResult]:

    results = {
        result.check_id: result
        for result in report.results
    }

    if not results:
        raise ValueError("Assessment contains no checks.")

    if len(results) != len(report.results):
        raise ValueError("Duplicate check identifiers.")

    return results


def _classify(
    before: CheckStatus,
    after: CheckStatus,
) -> Outcome:

    valid = {CheckStatus.PASS, CheckStatus.FAIL}

    if before not in valid or after not in valid:
        return Outcome.INCONCLUSIVE

    if before == CheckStatus.FAIL:
        if after == CheckStatus.PASS:
            return Outcome.RESOLVED

        return Outcome.PERSISTENT

    if after == CheckStatus.FAIL:
        return Outcome.REGRESSION

    return Outcome.UNCHANGED


def compare_assessments(
    baseline: AssessmentReport,
    retest: AssessmentReport,
) -> AssessmentComparison:
    """Compare equivalent baseline and retest assessments."""

    if baseline.target != retest.target:
        raise ValueError("Assessment targets differ.")

    if retest.generated_at < baseline.generated_at:
        raise ValueError("Retest is older than baseline.")

    baseline_checks = _index_report(baseline)
    retest_checks = _index_report(retest)

    if baseline_checks.keys() != retest_checks.keys():
        raise ValueError("Check catalogs differ.")

    comparisons = []

    for check_id, before in baseline_checks.items():
        after = retest_checks[check_id]

        for attribute in (
            "title",
            "category",
            "reference",
            "endpoint",
        ):
            if getattr(before, attribute) != getattr(after, attribute):
                raise ValueError(
                    f"Check metadata differs: {check_id}"
                )

        comparisons.append(
            CheckComparison(
                before=before,
                after=after,
                outcome=_classify(
                    before.status,
                    after.status,
                ),
            )
        )

    def count(outcome: Outcome) -> int:
        return sum(
            item.outcome == outcome
            for item in comparisons
        )

    return AssessmentComparison(
        target=baseline.target,
        baseline_at=baseline.generated_at,
        retest_at=retest.generated_at,
        summary=ComparisonSummary(
            total_checks=len(comparisons),
            baseline_findings=len(baseline.findings),
            retest_findings=len(retest.findings),
            resolved=count(Outcome.RESOLVED),
            persistent=count(Outcome.PERSISTENT),
            regressions=count(Outcome.REGRESSION),
            unchanged=count(Outcome.UNCHANGED),
            inconclusive=count(Outcome.INCONCLUSIVE),
        ),
        checks=comparisons,
    )