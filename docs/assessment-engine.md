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

## Assessment Comparison and Reporting

The comparison engine matches baseline and retest results
using unique security check identifiers.

Before comparing assessments, it validates target identity,
chronological order, check catalog consistency, and
check metadata.

### Comparison Outcomes

- RESOLVED: A previously failed check now passes.
- PERSISTENT: A previously failed check still fails.
- REGRESSION: A previously passed check now fails.
- UNCHANGED: A previously passed check still passes.
- INCONCLUSIVE: A reliable comparison is not possible.

### Report Formats

The reporting module generates two complementary artifacts:

- JSON for structured analysis and visualization.
- Markdown for human-readable security reporting.

Reports include assessment results, severity classifications,
observed evidence, remediation recommendations,
and assessment limitations.

## Limitations

Severity levels are context-dependent classifications,
not formal CVSS scores. Failed security checks do not
necessarily demonstrate exploitable vulnerabilities.