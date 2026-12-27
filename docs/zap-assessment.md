
# ZAP Passive Security Assessment

## Objective

Perform an independent, tool-assisted security assessment
of the websec-lab application using ZAP and complement
the project's existing automated security checks.

## Assessment Environment

| Property | Value |
|----------|-------|
| Assessment date | 2026-12-27 |
| Tool | ZAP 2.17.1 |
| Target | http://127.0.0.1:8000 |
| Mode | Safe Mode |
| Methodology | Manual exploration and passive analysis |
| Authentication | Unauthenticated requests |

## Methodology

The application was accessed through a ZAP-managed browser
while HTTP requests and responses were captured and
passively analyzed.

A dedicated context was configured for the local
websec-lab application.

No active scanning was performed.

## Endpoint Verification

| Method | Path | Expected | Observed | Result |
|--------|------|----------|----------|--------|
| GET | /health | 200 | 200 | PASS |
| GET | /openapi.json | 200 | 200 | PASS |
| GET | /auth/me | 401 | 401 | PASS |
| GET | /documents | 401 | 401 | PASS |
| GET | /admin/statistics | 401 | 401 | PASS |
| GET | /unknown | 404 | 404 | PASS |

All six request paths exhibited the expected HTTP behavior.

The unknown path was included as a negative control
to verify error handling.

## Passive Assessment Results

| Severity | Alerts |
|----------|--------|
| High | 0 |
| Medium | 0 |
| Low | 0 |
| Informational | 0 |
| **Total** | **0** |

No ZAP alerts were reported for the evaluated local
application traffic.

## Scope Management and Alert Triage

Browser-generated background traffic initially produced
four alerts associated with an external service.

These alerts were classified as out of scope and excluded
from the final assessment report.

They were not classified as false positives because
the external service was not evaluated.

## Limitations

This assessment was limited to selected unauthenticated
GET requests and passive analysis.

Authenticated workflows, active vulnerability testing,
business logic, and production TLS configuration were
not evaluated during this assessment.

The absence of alerts does not demonstrate complete
application security.

## Evidence

- [Original ZAP assessment report](../reports/zap-passive-assessment.html)
