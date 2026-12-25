# websec-lab

**Web Application Security Assessment Lab**

websec-lab is a Python-based application security engineering
project focused on systematic vulnerability assessment,
security testing, and remediation validation within a
controlled local environment.

## Project Objectives

- Develop an isolated web application security lab.
- Implement automated security assessment capabilities.
- Investigate selected OWASP Top 10 security risks.
- Evaluate authentication and authorization mechanisms.
- Classify security findings and document their impact.
- Implement and validate security countermeasures.

## Current Implementation

- Modular FastAPI application architecture
- Application factory pattern
- Health monitoring endpoint
- Interactive OpenAPI documentation
- Automated API tests

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Core implementation |
| FastAPI | REST API and security lab |
| Uvicorn | ASGI web server |
| Pytest | Automated testing |
| HTTPX2 | HTTP-based API testing |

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

## Security and Ethical Use

This project is intended exclusively for educational purposes
and authorized security assessments within an isolated local
environment.

All security testing is restricted to the project's own
test application and synthetic data.

## Development Status

The project is under active development. Security assessment
modules, vulnerability scenarios, reporting capabilities,
and remediation tests will be added incrementally.