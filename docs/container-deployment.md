# Containerized Deployment and Security Validation

## Environment

| Property | Value |
|---|---|
| Validation date | 2026-12-27 |
| Docker Engine | 29.9.3 |
| Docker Compose | 5.7.0 |
| Container operating system | Linux |
| Python base image | python:3.11-slim |

## Architecture

The project uses Docker Compose to operate two separate
application containers:

- Security Lab: FastAPI API with a temporary SQLite database.
- Assessment Dashboard: read-only visualization of recorded
  security assessment results.

Both services use the same Docker image definition and
separate container networks.

Published ports are restricted to the host loopback interface.

## Deployment

Build and start the services:

```bash
docker compose up --build -d
```

Inspect the service status:

```bash
docker compose ps
```

| Service | Address |
|---|---|
| Security Lab API | http://127.0.0.1:8000/docs |
| Assessment Dashboard | http://127.0.0.1:8001 |

Stop and remove the containers:

```bash
docker compose down
```

## Security Controls

- Non-root execution using UID and GID 10001.
- Read-only container root filesystems.
- All Linux capabilities dropped.
- No-new-privileges enabled.
- Loopback-only published ports.
- Separate service networks.
- Temporary SQLite database storage using tmpfs.
- Automated container health checks.
- Exclusion of local databases and environment files
  from the Docker build context.

## Runtime Validation

| Validation | Observed result | Status |
|---|---|---|
| Docker image build | Successful | PASS |
| Security Lab container | Healthy | PASS |
| Dashboard container | Healthy | PASS |
| Security Lab health endpoint | ok | PASS |
| Dashboard health endpoint | ok | PASS |
| Assessment endpoint | Expected comparison results | PASS |
| Non-root execution | UID 10001 | PASS |
| Read-only root filesystem | true | PASS |
| Capability configuration | ALL dropped | PASS |
| No-new-privileges configuration | Enabled | PASS |
| Temporary database mount | tmpfs | PASS |
| Published host addresses | 127.0.0.1 | PASS |
| Temporary storage lifecycle | Test file removed after stop/start | PASS |

## Temporary Storage Lifecycle

A synthetic marker file was created inside the `/data`
tmpfs mount.

The following sequence was manually verified:

1. Create a temporary marker file.
2. Confirm its existence.
3. Stop the Security Lab container.
4. Start the Security Lab container.
5. Confirm that the marker file no longer exists.
6. Verify that the application is healthy.

This confirms the ephemeral behavior of the configured
storage mount.

Application data created inside the lab database is not
intended to persist across container restarts.

## Assessment Data Integrity

The dashboard returned the expected recorded comparison:

| Metric | Observed |
|---|---|
| Total checks | 8 |
| Baseline findings | 3 |
| Retest findings | 0 |
| Resolved findings | 3 |
| Persistent findings | 0 |
| Regressions | 0 |
| Inconclusive checks | 0 |

## Limitations

This deployment is designed for local educational use and
authorized security assessment of the project's own API.

The container configuration provides additional defense
in depth but does not establish complete container security.

Production TLS, resource governance, image vulnerability
scanning, and immutable dependency pinning are outside
the scope of this validation.

The Python base image and application dependencies are
not fully pinned to immutable versions.