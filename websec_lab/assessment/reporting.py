from pathlib import Path

from websec_lab.assessment.comparison import (
    AssessmentComparison,
    compare_assessments,
)
from websec_lab.assessment.models import (
    AssessmentReport,
    CheckStatus,
)


def load_report(path: Path) -> AssessmentReport:
    """Load and validate an assessment report."""

    return AssessmentReport.model_validate_json(
        path.read_text(encoding="utf-8-sig")
    )


def render_markdown(
    comparison: AssessmentComparison,
) -> str:
    """Generate a human-readable security assessment report."""

    summary = comparison.summary

    lines = [
        "# Web Application Security Assessment Report",
        "",
        "## Executive Summary",
        "",
        f"- Target: {comparison.target}",
        f"- Baseline: {comparison.baseline_at.isoformat()}",
        f"- Retest: {comparison.retest_at.isoformat()}",
        f"- Security checks: {summary.total_checks}",
        f"- Initial findings: {summary.baseline_findings}",
        f"- Remaining findings: {summary.retest_findings}",
        f"- Resolved findings: {summary.resolved}",
        f"- Regressions: {summary.regressions}",
        f"- Inconclusive results: {summary.inconclusive}",
        "",
        "## Assessment Results",
        "",
        "| Check | Baseline | Retest | Outcome |",
        "| --- | --- | --- | --- |",
    ]

    for item in comparison.checks:
        lines.append(
            f"| {item.before.check_id} "
            f"| {item.before.status.value.upper()} "
            f"| {item.after.status.value.upper()} "
            f"| {item.outcome.value.upper()} |"
        )

    lines.extend([
        "",
        "## Findings and Remediation",
        "",
    ])

    for item in comparison.checks:
        before = item.before
        after = item.after

        if (
            before.status != CheckStatus.FAIL
            and after.status != CheckStatus.FAIL
        ):
            continue

        severity = before.severity or after.severity

        lines.extend([
            f"### {before.check_id} - {before.title}",
            "",
            f"- Category: {before.category}",
            f"- Reference: {before.reference}",
            f"- Endpoint: `{before.endpoint}`",
            f"- Severity: {severity.value if severity else 'Unrated'}",
            f"- Outcome: {item.outcome.value.upper()}",
            "",
            "**Baseline evidence**",
            "",
            before.evidence,
            "",
            "**Recommended remediation**",
            "",
            before.recommendation,
            "",
            "**Retest evidence**",
            "",
            after.evidence,
            "",
        ])

    lines.extend([
        "## Scope and Limitations",
        "",
        "This assessment was conducted exclusively against "
        "the isolated websec-lab application using synthetic data.",
        "",
        "Severity classifications are project-defined and "
        "do not represent formal CVSS scores.",
        "",
        "The results apply only to the evaluated security "
        "requirements and do not establish the absence of "
        "other vulnerabilities.",
        "",
    ])

    return "\n".join(lines)


def main() -> None:
    reports = Path("reports")

    baseline = load_report(
        reports / "baseline-assessment.json"
    )

    retest = load_report(
        reports / "retest-assessment.json"
    )

    comparison = compare_assessments(
        baseline,
        retest,
    )

    (reports / "comparison.json").write_text(
        comparison.model_dump_json(indent=2),
        encoding="utf-8",
    )

    (reports / "security-assessment.md").write_text(
        render_markdown(comparison),
        encoding="utf-8",
    )

    print(comparison.summary.model_dump_json(indent=2))


if __name__ == "__main__":
    main()