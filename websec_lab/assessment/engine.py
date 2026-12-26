from collections.abc import Sequence
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from websec_lab.assessment.checks import (
    DEFAULT_CHECKS,
    CheckDefinition,
    Observation,
)
from websec_lab.assessment.models import (
    AssessmentReport,
    CheckResult,
    CheckStatus,
)
from websec_lab.lab.main import create_app


def run_checks(
    client: TestClient,
    checks: Sequence[CheckDefinition],
) -> AssessmentReport:
    results = []

    for check in checks:
        try:
            observation = check.evaluate(client)

        except Exception as exc:
            observation = Observation(
                CheckStatus.ERROR,
                f"Check execution raised {type(exc).__name__}.",
            )

        result = CheckResult(
            check_id=check.check_id,
            title=check.title,
            category=check.category,
            reference=check.reference,
            endpoint=check.endpoint,
            status=observation.status,
            severity=(
                check.severity
                if observation.status == CheckStatus.FAIL
                else None
            ),
            evidence=observation.evidence,
            recommendation=check.recommendation,
        )

        results.append(result)

    return AssessmentReport(results=results)


def run_assessment() -> AssessmentReport:
    """Assess a fresh isolated instance of the lab."""

    with TemporaryDirectory() as directory:
        database_path = Path(directory) / "assessment.db"

        app = create_app(database_path)

        with TestClient(app) as client:
            return run_checks(client, DEFAULT_CHECKS)