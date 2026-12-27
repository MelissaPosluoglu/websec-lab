"""Export the recorded assessment as a standalone, read-only portfolio demo."""

from pathlib import Path

from websec_lab.assessment.comparison import compare_assessments
from websec_lab.assessment.reporting import load_report, render_markdown


PUBLIC_FILES = {
    "index.html",
    "static/dashboard.css",
    "static/dashboard.js",
    "data/assessment.json",
    "data/security-assessment.md",
    ".nojekyll",
}
PUBLIC_DIRECTORIES = {"static", "data"}


def _public_index(source: Path) -> str:
    html = source.read_text(encoding="utf-8")
    replacements = {
        'data-mode="local"': 'data-mode="public"',
        'href="/api/report"': (
            'href="./data/security-assessment.md" '
            'download="security-assessment.md"'
        ),
        'href="/docs">API documentation': (
            'href="https://github.com/MelissaPosluoglu/websec-lab">'
            'Project documentation'
        ),
        "Scope: isolated local application.": (
            "Public demo: recorded results from an isolated local application."
        ),
    }
    for old, new in replacements.items():
        if html.count(old) != 1:
            raise ValueError(f"Public index template changed: {old}")
        html = html.replace(old, new)
    return html


def build_public_demo(
    reports_path: str | Path = "reports",
    output_path: str | Path = "build/public-demo",
) -> Path:
    """Generate only the explicitly allowed static assets and report exports.

    Inputs must contain reviewed, publication-safe synthetic lab evidence.
    No lab server, database, runtime configuration or raw traffic is copied.
    """
    reports = Path(reports_path)
    comparison = compare_assessments(
        load_report(reports / "baseline-assessment.json"),
        load_report(reports / "retest-assessment.json"),
    )
    static = Path(__file__).resolve().parent / "static"
    artifacts = {
        "index.html": _public_index(static / "index.html").encode("utf-8"),
        "static/dashboard.css": (static / "dashboard.css").read_bytes(),
        "static/dashboard.js": (static / "dashboard.js").read_bytes(),
        "data/assessment.json": comparison.model_dump_json(indent=2).encode("utf-8"),
        "data/security-assessment.md": render_markdown(comparison).encode("utf-8"),
        ".nojekyll": b"",
    }

    output = Path(output_path)
    if output.is_symlink():
        raise ValueError("Public demo output must not be a symbolic link.")
    if output.exists():
        for entry in output.rglob("*"):
            relative = entry.relative_to(output).as_posix()
            allowed = PUBLIC_DIRECTORIES if entry.is_dir() else PUBLIC_FILES
            if entry.is_symlink() or relative not in allowed:
                raise ValueError(f"Unexpected public demo output: {relative}")

    output.mkdir(parents=True, exist_ok=True)
    for name, content in artifacts.items():
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    return output


def main() -> None:
    print(f"Public demo exported to {build_public_demo()}")


if __name__ == "__main__":
    main()
