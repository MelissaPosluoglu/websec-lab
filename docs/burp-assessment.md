# Manual API Security Assessment — Burp Suite

## Assessment Overview

| Property | Value |
|---|---|
| Assessment date | 2026-12-27 |
| Tool | Burp Suite Community Edition 2026.12.4 |
| Methodology | Manual HTTP request and response analysis |
| Target | http://127.0.0.1:8000 |
| Environment | Isolated local FastAPI application |
| Database | Temporary SQLite database |
| Test data | Synthetic accounts and documents |
| Test cases | 11 |
| Passed | 11 |
| Failed | 0 |

## Scope and Methodology

The assessment was performed against a locally hosted instance of
websec-lab using Burp Proxy and Burp Repeater.

The target scope was restricted to the local application.
Logging of out-of-scope proxy traffic was disabled.

Two synthetic user accounts, Alice and Bob, were created to
evaluate authentication, authorization, input validation,
and session management.

Requests were manually constructed, modified, and replayed.
Observed HTTP status codes, response bodies, and security
headers were compared against the expected security behavior.

No external systems were tested, and no automated active
scanning or brute-force testing was performed.

## Test Results

| ID | Test | Expected | Observed | Result |
|---|---|---|---|---|
| BURP-001 | Missing authentication token | 401 | 401 | PASS |
| BURP-002 | Invalid authentication token | 401 | 401 | PASS |
| BURP-003 | Registration response security | 201, no credential exposure | 201, no credential exposure | PASS |
| BURP-004 | Valid authentication | 200, session token issued | 200, session token issued | PASS |
| BURP-005 | Object-level authorization | Owner: 200, non-owner: 404 | 200, 404 | PASS |
| BURP-006 | Document list isolation | No cross-user documents | 200, empty list for Bob | PASS |
| BURP-007 | Function-level authorization | 403 | 403 | PASS |
| BURP-008 | Mass assignment | 422 for unauthorized fields | 422 in both cases | PASS |
| BURP-009 | Input validation | 422 for empty document title | 422 | PASS |
| BURP-010 | Login error consistency | Identical authentication errors | Identical 401 status and body | PASS |
| BURP-011 | Session revocation | 200, 204, 401 | 200, 204, 401 | PASS |

## Selected Evidence

### Authentication Enforcement

Requests to `GET /auth/me` without a valid bearer token
returned HTTP 401 with the following response:

```json
{"detail":"Authentication failed"}
```

The response included `WWW-Authenticate: Bearer`.

### Object-Level Authorization

Alice created a private document containing synthetic data.

An authenticated request by Alice returned HTTP 200.
The same document was requested using Bob's valid session
token and returned HTTP 404.

```json
{"detail":"Document not found"}
```

The tested non-owner request did not disclose the document
contents.

### Document List Isolation

Bob requested `GET /documents` after Alice had created
her private document.

The response was HTTP 200 with an empty JSON array:

```json
[]
```

Alice's document was not included in Bob's response.

### Function-Level Authorization

Bob attempted to access `GET /admin/statistics`
using a valid session token associated with the user role.

HTTP 403 was returned:

```json
{"detail":"Insufficient permissions"}
```

### Mass Assignment

Two requests containing unauthorized properties were tested:

- Registration with an additional `role` property set to `admin`.
- Document creation with an additional `owner_id` property.

Both requests returned HTTP 422:

```json
{"detail":"Invalid request payload"}
```

### Login Error Consistency

| Scenario | Status | Response size | Observed time |
|---|---|---|---|
| Existing user, incorrect password | 401 | 374 bytes | 96 ms |
| Unknown user, incorrect password | 401 | 374 bytes | 93 ms |

Both scenarios returned the same generic authentication
error body.

These individual timing observations are not sufficient
to establish resistance to timing-based user enumeration.

### Session Revocation

The same bearer token was used throughout the following
sequence:

1. `GET /auth/me` — 200 OK.
2. `POST /auth/logout` — 204 No Content.
3. `GET /auth/me` — 401 Unauthorized.

The previously valid token was rejected after logout.

## HTTP Security Headers

The following headers were observed during manual testing:

| Header | Observed value |
|---|---|
| X-Content-Type-Options | nosniff |
| X-Frame-Options | DENY |
| Content-Security-Policy | frame-ancestors 'none' |
| Referrer-Policy | no-referrer |
| Cache-Control | no-store on tested sensitive responses |

## Limitations

This assessment covers selected security scenarios within
an isolated local API environment.

It does not constitute a comprehensive penetration test
or demonstrate the absence of all vulnerabilities.

The assessment did not include production infrastructure,
TLS configuration, exhaustive input fuzzing, rate-limit
testing, or statistical timing analysis.

Successful administrator access was not manually tested
in this assessment.

The evidence is summarized from observed HTTP exchanges.
Passwords, bearer tokens, and unredacted request captures
are intentionally excluded from this document.

## Conclusion

All 11 manual test cases produced the expected results.

The observed behavior provides evidence that the tested
authentication, authorization, input validation, and session
revocation controls operate as intended within the defined
assessment scope.

This assessment complements the automated assessment engine
and the passive assessment conducted with OWASP ZAP.