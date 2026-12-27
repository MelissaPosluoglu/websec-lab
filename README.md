# websec-lab

**Web Application Security Assessment Lab**

A controlled application security lab that demonstrates the full assessment lifecycle: build a test application, evaluate selected security controls, document findings, implement countermeasures, and validate the changes through repeatable tests.

[![Continuous Integration](https://github.com/MelissaPosluoglu/websec-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/MelissaPosluoglu/websec-lab/actions/workflows/ci.yml)
[![Public Dashboard Demo](https://github.com/MelissaPosluoglu/websec-lab/actions/workflows/pages.yml/badge.svg)](https://github.com/MelissaPosluoglu/websec-lab/actions/workflows/pages.yml)

[**Explore the live dashboard**](https://melissaposluoglu.github.io/websec-lab/) · [Security assessment report](reports/security-assessment.md) · [Local setup](#getting-started)

![Assessment overview showing the baseline and retest comparison, findings and severity distribution](docs/images/overview.png)

*Recorded results from the local lab. The public demo is a read-only visualization; it neither runs security scans nor exposes the lab API.*

## Assessment at a glance

| Baseline | Retest | Remediation |
| --- | --- | --- |
| 5 of 8 checks passed | 8 of 8 checks passed | 3 of 3 initial findings resolved |
| 3 findings | 0 findings in the evaluated scope | 0 regressions; 0 inconclusive results |

The initial findings concerned HTTP security configuration. The recorded retest demonstrates the effect of the corresponding countermeasures:

| Finding | Severity | Implemented control | Outcome |
| --- | --- | --- | --- |
| HDR-001 · Missing Content Type Protection | Low | `X-Content-Type-Options: nosniff` | Resolved |
| HDR-002 · Clickjacking Protection | Low | Restrictive CSP `frame-ancestors` and `X-Frame-Options: DENY` | Resolved |
| HDR-003 · Referrer Policy | Info | `Referrer-Policy: no-referrer` | Resolved |

Five authentication and authorization checks passed in both assessments. Severity labels are project-defined and are not formal CVSS scores.

The results describe the implemented checks, not the overall security of the application.

## Architecture

```mermaid
flowchart TB
    subgraph Local["Isolated local environment"]
        direction TB
        API["FastAPI security lab"]
        DB[("SQLite storage")]
        ENGINE["Automated assessment engine"]
        MANUAL["Burp Suite and ZAP<br/>manual / passive validation"]
        API --> DB
        ENGINE -->|"In-process HTTP testing"| API
        MANUAL -->|"Loopback only"| API
        ENGINE --> BASE["Recorded baseline and retest JSON"]
        BASE --> COMP["Comparison and report generation"]
        COMP --> DASH["Local read-only dashboard"]
    end
    subgraph Published["Public portfolio demo"]
        direction TB
        EXPORT["Static demo exporter"]
        PAGES["GitHub Pages"]
        EXPORT --> PAGES
    end
    BASE -->|"Reviewed synthetic results"| EXPORT
```

The automated assessment engine creates its own application instance and temporary database, independently of any running local server. The dashboard renders stored results rather than initiating scans. The public build contains only static presentation assets and the generated comparison and report.

## Security engineering

| Area | Implementation |
| --- | --- |
| Application | Modular FastAPI services, application factories, OpenAPI documentation and health endpoints |
| Data integrity | Pydantic validation, SQLite constraints, parameterized SQL and transactional account creation |
| Authentication | Argon2id password hashing, separate credential storage and generic authentication errors |
| Session management | Cryptographically random opaque bearer tokens, server-side token digests, expiration and revocation |
| Authorization | Owner-scoped document access, role-based admin access and server-assigned ownership |
| HTTP hardening | Content type protection, framing restrictions, referrer policy and no-store handling on sensitive responses |
| Assessment | Eight modular checks with selected OWASP references, evidence, recommendations and structured results |
| Reporting | Validated baseline/retest comparison, regression classification, Markdown and JSON exports |

The assessment covers selected concerns from the OWASP Top 10 and OWASP API Security Top 10, including authentication enforcement, session revocation, login error consistency, object-level and function-level authorization, and HTTP security headers.

## Validation and supporting evidence

| Method | Observed result | Evidence |
| --- | --- | --- |
| Automated software tests | 95 passed locally; cross-platform CI successful | [Continuous Integration](https://github.com/MelissaPosluoglu/websec-lab/actions/workflows/ci.yml) |
| Baseline and retest | 8 checks, 3 resolved findings, no detected regressions | [Comparison JSON](reports/comparison.json) · [Assessment report](reports/security-assessment.md) |
| ZAP passive assessment | 6 of 6 expected response behaviors; 0 in-scope alerts | [Methodology](docs/zap-assessment.md) · [Original HTML report](reports/zap-passive-assessment.html) |
| Burp Suite manual API validation | 11 of 11 test cases produced expected results | [Manual assessment](docs/burp-assessment.md) |
| Container hardening | Healthy services, non-root execution and verified runtime restrictions | [Deployment validation](docs/container-deployment.md) |
| Public deployment | Static build and deployment successful; five views verified | [Deployment workflow](https://github.com/MelissaPosluoglu/websec-lab/actions/workflows/pages.yml) · [Public demo](https://melissaposluoglu.github.io/websec-lab/) |

The ZAP assessment was limited to captured unauthenticated traffic and passive rules. Out-of-scope browser background alerts were excluded, not classified as false positives. Burp testing used two synthetic accounts and a temporary database; the documented cases include authorization boundaries, invalid input and token revocation. No external targets were tested.

## Interactive dashboard

The interface organizes evidence into five views: overview, findings, remediation, assessment results and reports. Findings can be searched and filtered; check details show the original evidence, implemented recommendation and retest outcome.

<details>
<summary><strong>Security findings — searchable finding dossier</strong></summary>

![Finding dossier with severity, evidence, recommendations and retest outcome](docs/images/findings.png)

</details>

<details>
<summary><strong>Remediation — before and after evidence</strong></summary>

![Remediation validation showing the three resolved findings](docs/images/remediation.png)

</details>

<details>
<summary><strong>Assessment results — complete check catalog</strong></summary>

![Assessment result catalog with eight security checks](docs/images/assessment_results.png)

</details>

<details>
<summary><strong>Reports — downloadable Markdown and JSON</strong></summary>

![Generated security assessment report and export controls](docs/images/reports.png)

</details>

The screenshots show the local dashboard. The [public version](https://melissaposluoglu.github.io/websec-lab/) shares the frontend and uses a static copy of the recorded results.

## Getting started

### Prerequisites

- Python 3.11 or newer
- Git
- Docker Engine 28.0.0 or newer with Docker Compose and Linux container support (optional)

Clone the repository and create an isolated Python environment:

```bash
git clone https://github.com/MelissaPosluoglu/websec-lab.git
cd websec-lab
python -m venv .venv
```

Activate on Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on Linux/macOS:

```bash
source .venv/bin/activate
```

Install the project and its test dependencies:

```bash
python -m pip install -e ".[dev]"
```

### Run the local lab and dashboard

Start the lab:

```bash
python -m uvicorn websec_lab.lab.main:app --host 127.0.0.1 --port 8000
```

In a second terminal, activate the same virtual environment and start the dashboard:

```bash
python -m uvicorn websec_lab.dashboard.main:app --host 127.0.0.1 --port 8001
```

| Service | Address |
| --- | --- |
| Lab API documentation | http://127.0.0.1:8000/docs |
| Assessment dashboard | http://127.0.0.1:8001/ |

### Run an isolated assessment

```bash
python -m websec_lab.assessment
```

This command prints a new structured assessment to standard output. It does not overwrite the committed historical baseline or retest. To regenerate the comparison and Markdown report from the two recorded assessments:

```bash
python -m websec_lab.assessment.reporting
```

### Run the test suite

```bash
python -m pytest -q
python -m pip check
```

GitHub Actions runs the automated test suite and dependency consistency checks on Ubuntu and Windows.

### Run with Docker

```bash
docker compose up --build -d
docker compose ps
```

The two services are published to loopback only on ports 8000 and 8001. Both containers run as a non-root user (UID/GID 10001) with read-only root filesystems, all Linux capabilities dropped, and no-new-privileges enabled. They use separate container networks and health checks.

The lab's database is stored in a temporary tmpfs mount; data is intentionally discarded when the lab container stops.

```bash
docker compose down
```

See the [container deployment and runtime validation](docs/container-deployment.md) for the controls tested, configuration details and limitations.

### Preview the public build

```bash
python -m websec_lab.dashboard.public_demo
python -m http.server 8002 --bind 127.0.0.1 --directory build/public-demo
```

Open http://127.0.0.1:8002/ and stop the server with Ctrl+C. The deployment workflow publishes the generated static directory after the automated tests pass.

## Repository guide

```text
websec_lab/
  lab/          FastAPI application, persistence and access controls
  assessment/   Check catalog, execution, comparison and reporting
  dashboard/    Read-only dashboard, frontend and static demo exporter
tests/          Automated software and security regression tests
reports/        Recorded assessments and supporting artifacts
docs/           Security design, validation methods and screenshots
.github/        CI and GitHub Pages deployment workflows
```

| Documentation | Purpose |
| --- | --- |
| [Security design](docs/security-design.md) | Application controls and design rationale |
| [Assessment engine](docs/assessment-engine.md) | Check architecture, execution and reporting |
| [ZAP passive assessment](docs/zap-assessment.md) | Passive methodology, traffic scope and evidence |
| [Burp Suite validation](docs/burp-assessment.md) | Manual API security test cases and observations |
| [Container deployment](docs/container-deployment.md) | Docker security controls and runtime verification |
| [Public demo](docs/public-demo.md) | Static deployment and publication boundary |
| [Changelog](CHANGELOG.md) | Release history |

Recorded artifacts: [initial assessment](reports/initial-assessment.json), [baseline](reports/baseline-assessment.json), [retest](reports/retest-assessment.json), [comparison](reports/comparison.json) and [Markdown report](reports/security-assessment.md).

## Technology stack

Python · FastAPI · Uvicorn · Pydantic · SQLite · Argon2-cffi · HTTPX2 · pytest · HTML/CSS/JavaScript · Docker Compose · GitHub Actions · GitHub Pages · ZAP · Burp Suite Community Edition

## Scope and limitations

This is an educational application security engineering project, not a production-ready security scanner or a comprehensive penetration test. Testing was restricted to the project's own isolated application and synthetic data.

The assessment does not establish resistance to all vulnerabilities. Production TLS, exhaustive fuzzing, rate-limit and statistical timing analysis, and comprehensive dependency/image vulnerability scanning were not part of the demonstrated validation. The Docker base image and application dependencies are not fully pinned to immutable versions.

The public demo publishes only reviewed recorded results; the actual security lab, authentication API, databases and raw traffic captures are not hosted by GitHub Pages.
