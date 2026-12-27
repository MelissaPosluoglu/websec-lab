from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

from websec_lab.assessment.comparison import (
    AssessmentComparison,
    compare_assessments,
)
from websec_lab.assessment.reporting import (
    load_report,
    render_markdown,
)


def create_dashboard(
    reports_path: str | Path = "reports",
) -> FastAPI:
    """Create the read-only assessment dashboard application."""

    reports_directory = Path(reports_path)

    dashboard = FastAPI(
        title="websec-lab Assessment Dashboard",
        version="1.0.0",
        description=(
            "Read-only visualization of local security "
            "assessment and remediation results."
        ),
    )

    def get_comparison() -> AssessmentComparison:
        """Load and compare the stored assessment reports."""

        try:
            baseline = load_report(
                reports_directory / "baseline-assessment.json"
            )

            retest = load_report(
                reports_directory / "retest-assessment.json"
            )

            return compare_assessments(
                baseline,
                retest,
            )

        except (OSError, ValueError) as error:
            raise HTTPException(
                status_code=503,
                detail=(
                    "Assessment reports are missing, "
                    "invalid or incompatible."
                ),
            ) from error

    @dashboard.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @dashboard.get(
        "/api/assessment",
        response_model=AssessmentComparison,
    )
    def assessment() -> AssessmentComparison:
        return get_comparison()

    @dashboard.get(
        "/api/report",
        response_class=PlainTextResponse,
    )
    def report() -> PlainTextResponse:

        comparison = get_comparison()

        return PlainTextResponse(
            content=render_markdown(comparison),
            media_type="text/markdown",
            headers={
                "Content-Disposition": (
                    'attachment; filename="security-assessment.md"'
                ),
            },
        )

    static_directory = (
        Path(__file__).resolve().parent / "static"
    )

    dashboard.mount(
        "/static",
        StaticFiles(directory=static_directory),
        name="static",
    )

    @dashboard.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(
            static_directory / "index.html"
        )

    return dashboard


app = create_dashboard()
