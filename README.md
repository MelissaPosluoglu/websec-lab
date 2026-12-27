# websec-lab

**Web Application Security Assessment Lab**

websec-lab is a Python-based application security engineering
project focused on systematic vulnerability assessment,
security testing, and remediation validation within a
controlled local environment.

[![Continuous Integration](https://github.com/MelissaPosluoglu/websec-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/MelissaPosluoglu/websec-lab/actions/workflows/ci.yml)

## Project Objectives

- Develop an isolated web application security lab.
- Implement automated security assessment capabilities.
- Investigate selected OWASP Top 10 security risks.
- Evaluate authentication and authorization mechanisms.
- Classify security findings and document their impact.
- Implement and validate security countermeasures.

## Current Implementation

### Web Application

- Modular FastAPI application architecture
- Application factory pattern
- Health monitoring endpoint
- Interactive OpenAPI documentation

### Data Layer

- Pydantic-based input validation
- User and document data models
- SQLite persistence
- Parameterized SQL queries
- Foreign key constraints
- Owner-scoped document retrieval

### Authentication & Session Management

- Argon2id password hashing and verification
- Separate credential storage
- Validated user registration
- Transactional account creation
- Token-based authentication
- Cryptographically secure session token generation
- Hashed session token storage
- Server-side session expiration
- Session revocation
- Protected user identity endpoint
- Generic authentication error responses

### Authorization

- Ownership-based document access control
- Role-based access control (RBAC)
- Protected administrative endpoints
- Server-assigned document ownership
- Cross-account access prevention
- Authorization regression tests

### Security Assessment Engine

- Modular security check architecture
- Automated HTTP-based security assessments
- OWASP security risk mapping
- Severity classification
- Evidence and remediation recommendations
- Structured JSON assessment reports
- Isolated assessment environments
- Detection of security check execution errors
- Automated baseline and retest comparison
- Remediation effectiveness evaluation
- Security regression detection
- Automated Markdown and JSON reporting

### Security Hardening

- Centralized HTTP security header middleware
- Content type protection
- Clickjacking protection
- Explicit referrer policy
- Automated security regression tests
- Baseline and post-remediation assessments

## Authentication API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /auth/register | Register a user account |
| POST | /auth/login | Authenticate and issue a session token |
| GET | /auth/me | Retrieve the authenticated user |
| POST | /auth/logout | Revoke the current session |

## Document API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /documents | Create an owned document |
| GET | /documents | List owned documents |
| GET | /documents/{document_id} | Retrieve an owned document |

## Administration API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /admin/statistics | Retrieve administrative statistics |

## Quality Assurance

- Automated unit and integration tests
- Security-related input validation tests
- Database integrity and transaction tests
- Dashboard API and static asset integration tests
- GitHub Actions continuous integration
- Cross-platform testing on Ubuntu and Windows
- Automated dependency consistency checks
- Least-privilege CI workflow permissions
- Commit-pinned GitHub Actions dependencies

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Core implementation |
| FastAPI | REST API and security lab |
| Uvicorn | ASGI web server |
| Pytest | Automated testing |
| HTTPX2 | HTTP-based API testing |
| Pydantic | Data modeling and input validation |
| SQLite | Persistent storage and data integrity |
| Argon2-cffi | Password hashing and verification |

## Getting Started

### Installation

```bash
python -m venv .venv
python -m pip install -e ".[dev]"
```

Activate the virtual environment before installing dependencies.

### Run the Lab

```bash
python -m uvicorn websec_lab.lab.main:app --host 127.0.0.1 --port 8000
```

Interactive API documentation:

http://127.0.0.1:8000/docs

### Run Tests

```bash
python -m pytest -v
```

### Run with Docker

The application can also be started using Docker Compose.

Requirements:

- Docker Engine 28.0.0 or newer (current stable release recommended)
- Docker Compose
- Linux container support

```bash
docker compose up --build -d
```

| Service | URL |
|---|---|
| Security Lab API | http://127.0.0.1:8000/docs |
| Assessment Dashboard | http://127.0.0.1:8001 |

Both containers run as non-root users with read-only root
filesystems, dropped Linux capabilities and loopback-only
published ports.

Lab data is temporary and is discarded when the lab
container is stopped.

```bash
docker compose down
```

[Container Deployment and Security Validation](docs/container-deployment.md)

## Run Security Assessment

```bash
python -m websec_lab.assessment
```

The assessment engine creates an isolated application
instance with a temporary database and produces a
structured JSON report.

An example assessment report is available in
[reports/initial-assessment.json](reports/initial-assessment.json).


## Assessment Reporting

The reporting module compares baseline and post-remediation
assessments to evaluate the effectiveness of implemented
security countermeasures.

### Generate Reports

```bash
python -m websec_lab.assessment.reporting
```

### Assessment Results

| Metric | Baseline | Retest |
|--------|----------|--------|
| Security checks | 8 | 8 |
| Passed checks | 5 | 8 |
| Findings | 3 | 0 |

All three baseline findings were resolved within the
evaluated assessment scope. No regressions were detected.

### Assessment Artifacts

- [Baseline assessment](reports/baseline-assessment.json)
- [Post-remediation assessment](reports/retest-assessment.json)
- [Structured comparison](reports/comparison.json)
- [Security assessment report](reports/security-assessment.md)

The reported results apply exclusively to the implemented
security checks and do not imply complete application security.

## Interactive Assessment Dashboard

The project includes a read-only dashboard for exploring
security assessment results and remediation evidence.

### Launch the Dashboard

```bash
python -m uvicorn websec_lab.dashboard.main:app --host 127.0.0.1 --port 8001
```

Open http://127.0.0.1:8001 in a web browser.

### Dashboard Features

- Interactive baseline and retest comparison
- Finding severity distribution
- Searchable and filterable finding dossier
- Detailed security evidence inspection
- Remediation outcome tracking
- Assessment result catalog
- JSON and Markdown report exports

The dashboard uses recorded assessment reports as its data
source. It does not initiate scans or modify the test
application.


## Independent Security Assessment

The automated assessment engine is complemented by
a tool-assisted passive security assessment using ZAP.

- Dedicated local assessment context
- Manual HTTP traffic exploration
- Passive security analysis
- Scope-based alert triage
- Verification of expected HTTP response behavior

### ZAP Assessment Results

| Metric | Result |
|--------|--------|
| Evaluated request paths | 6 |
| Expected HTTP behavior | 6/6 |
| In-scope ZAP alerts | 0 |

Results are limited to the captured unauthenticated
HTTP traffic and the applied passive scan rules.

### Assessment Artifacts

- [ZAP Assessment Methodology](docs/zap-assessment.md)
- [Original ZAP Report](reports/zap-passive-assessment.html)

### Manual Security Validation — Burp Suite

Manual API security testing was conducted using Burp Suite
Community Edition within the isolated local lab.

- 11 manual security test cases completed
- 11 passed, 0 failed
- Authentication and session management validation
- Object-level and function-level authorization testing
- Mass assignment and input validation testing
- HTTP security header verification

[View the manual security assessment](docs/burp-assessment.md)


## Security and Ethical Use

This project is intended exclusively for educational purposes
and authorized security assessments within an isolated local
environment.

All security testing is restricted to the project's own
test application and synthetic data.

## Development Status

The core application, security assessment engine, remediation
validation, and automated reporting pipeline are implemented.

Further development focuses on interactive visualization,
additional security assessment scenarios, integration with
external security testing tools, and deployment automation.