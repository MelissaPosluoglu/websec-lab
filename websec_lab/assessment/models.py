from datetime import datetime, timezone
from enum import StrEnum

from pydantic import AwareDatetime, BaseModel, Field


class CheckStatus(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    ERROR = "error"
    NOT_APPLICABLE = "not_applicable"


class Severity(StrEnum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class CheckResult(BaseModel):
    check_id: str
    title: str
    category: str
    reference: str
    endpoint: str
    status: CheckStatus
    severity: Severity | None = None
    evidence: str
    recommendation: str


class AssessmentReport(BaseModel):
    target: str = "Isolated websec-lab application"

    generated_at: AwareDatetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    results: list[CheckResult]

    @property
    def findings(self) -> list[CheckResult]:
        return [
            result
            for result in self.results
            if result.status == CheckStatus.FAIL
        ]