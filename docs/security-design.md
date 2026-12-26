# Security Design

## Scope

All security assessments are restricted to the local
websec-lab application and synthetic test data.

## Password Security

User passwords are hashed with Argon2id before being
persisted. Random salts are generated automatically
by the password hashing library.

## Credential Storage

User information and password hashes are stored in
separate database tables. Account creation is performed
within a single database transaction.

## Input Validation

Registration models reject unexpected attributes.
User identifiers and default roles are assigned internally.

## Data Access

Parameterized queries separate SQL statements from
input data. Document retrieval is restricted by ownership.

## Verification

Automated tests cover password verification, registration,
input validation, database integrity, and transaction rollback.

## Session Management

Session tokens are generated using cryptographically
secure random values. Only SHA-256 token digests are
persisted in the database.

Sessions expire after 15 minutes and can be revoked
server-side through the logout endpoint.

## Authentication Responses

Invalid credentials and unknown accounts produce
equivalent authentication error responses.

Request validation errors do not return sensitive
input values to the client.

## Authorization

Document access is restricted to authenticated owners.
Document ownership is assigned server-side based on
the authenticated user identity.

Administrative functions require the administrator role.
Administrators do not automatically receive access to
private documents belonging to other users.

Unauthorized cross-account document access produces
the same response as a nonexistent document.

## HTTP Security Headers

A centralized middleware applies the lab's security
header policy to HTTP responses.

The implemented controls include content type protection,
framing restrictions, and an explicit referrer policy.

Baseline and retest reports document the verification
of these security countermeasures.

## Current Limitations

API-level authentication is implemented. Document-level
authorization endpoints are still under development.

Rate limiting, idle session timeouts, and automatic
cleanup of expired sessions are not yet implemented.

Registration responses may reveal existing usernames.

The application is intended for isolated local testing
and is not production-ready.