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

## Current Limitations

API-level authentication, token management, authorization,
and rate limiting have not yet been implemented.