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