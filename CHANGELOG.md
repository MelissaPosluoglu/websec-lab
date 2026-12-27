# Changelog

## 1.0.0 — 2026-12-27

First portfolio release of websec-lab.

### Application and security controls

- Modular FastAPI lab with SQLite persistence, validated data models and transactional account creation.
- Argon2id password hashing, opaque bearer session tokens, hashed token storage, expiration and revocation.
- Object-level and role-based authorization with server-assigned document ownership.
- Centralized HTTP security headers and generic authentication and validation responses.

### Assessment and remediation

- Modular automated assessment engine with eight security checks, structured evidence and OWASP references.
- Recorded baseline and retest assessments; three initial HTTP security configuration findings resolved in the retest.
- Validated comparison and regression classification with JSON and Markdown reporting.
- Read-only interactive dashboard with five views, finding filters and report exports.

### Testing and deployment

- Documented ZAP passive assessment and 11 manual Burp Suite validation cases.
- 95 automated tests, dependency consistency checks and cross-platform GitHub Actions CI.
- Docker Compose deployment with non-root execution, read-only root filesystems, dropped capabilities, no-new-privileges and temporary lab storage.
- Static public dashboard demo with an automated GitHub Pages deployment workflow.
- Portfolio documentation, dashboard screenshots, and documented assessment scope and limitations.
