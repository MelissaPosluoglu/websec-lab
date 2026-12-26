# Security Assessment Engine

## Architecture

The assessment engine executes modular security checks
against an isolated instance of the websec-lab application.

Each check defines its identifier, category, risk severity,
affected endpoint, evaluation logic, and remediation guidance.

## Result Classification

- PASS: The evaluated security requirement is satisfied.
- FAIL: A deviation from the security requirement was observed.
- ERROR: The security check could not be completed.
- NOT_APPLICABLE: The security requirement is not relevant.

## Assessment Scope

Each assessment uses a temporary SQLite database and
an in-process HTTP test client. External targets are
not supported.

## Limitations

Severity levels are context-dependent classifications,
not formal CVSS scores. Failed security checks do not
necessarily demonstrate exploitable vulnerabilities.