# Public dashboard demo

The public demo is a static, read-only view of the recorded baseline and
retest assessment results. It shares the local dashboard frontend but does
not run the FastAPI lab or the assessment engine on the hosting platform.

## Local preview

From the repository root, using the project's Python environment:

```powershell
python -m websec_lab.dashboard.public_demo
python -m http.server 8002 --bind 127.0.0.1 --directory build/public-demo
```

Open http://127.0.0.1:8002/ and stop the preview with Ctrl+C.

The exporter validates the two recorded assessments and generates the same
comparison and Markdown report as the local dashboard. The demo retains
the five navigation views, filters, finding details, and report downloads.
The refresh control reloads the published snapshot; it does not initiate
new security checks.

## Deployment

In the repository settings, under Pages, set the build and deployment
source to GitHub Actions. The Public Dashboard Demo workflow runs tests,
generates the static output and deploys only `build/public-demo` from
`main`. The public demo was successfully deployed on 27 December 2026:
https://melissaposluoglu.github.io/websec-lab/.
All five dashboard views and the report preview were verified in a browser.
The [initial deployment run](https://github.com/MelissaPosluoglu/websec-lab/actions/runs/52120445632)
records the successful build and deployment.

## Publication boundary

Only the HTML, CSS, JavaScript, and generated comparison and Markdown
report are published. The input reports must be reviewed for
publication-safe synthetic evidence before committing changes. The
workflow does not publish the lab API, authentication endpoints, SQLite
databases, raw Burp/ZAP traffic, environment files, or credentials.
Unexpected files in the output directory cause the export to fail.

The demo illustrates a finite set of assessed controls; it is not a
production security scanner and makes no claim that the lab, the demo,
or other applications are free of vulnerabilities.
