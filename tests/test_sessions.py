import sqlite3

from contextlib import closing
from hashlib import sha256

import pytest

from websec_lab.lab.auth import register_user
from websec_lab.lab.database import SQLiteRepository
from websec_lab.lab.models import UserLogin, UserRegistration
from websec_lab.lab.sessions import (
    SESSION_TTL_SECONDS,
    login_user,
    resolve_session,
    revoke_session,
)


PASSWORD = "synthetic-lab-passphrase"
NOW = 1700000000


@pytest.fixture
def repository(tmp_path):
    repository = SQLiteRepository(tmp_path / "sessions.db")
    repository.initialize()
    return repository


@pytest.fixture
def account(repository):
    return register_user(
        repository,
        UserRegistration(
            username="alice",
            password=PASSWORD,
        ),
    )


def login(repository):
    session = login_user(
        repository,
        UserLogin(
            username="alice",
            password=PASSWORD,
        ),
        now=NOW,
    )

    assert session is not None
    return session


def test_login_issues_valid_session(repository, account):
    session = login(repository)

    assert session.expires_at == NOW + SESSION_TTL_SECONDS

    assert resolve_session(
        repository,
        session.access_token,
        now=NOW,
    ) == account


def test_invalid_credentials_do_not_issue_session(
    repository,
    account,
):
    result = login_user(
        repository,
        UserLogin(
            username="alice",
            password="incorrect-password",
        ),
        now=NOW,
    )

    assert result is None


def test_logins_generate_distinct_tokens(repository, account):
    first_session = login(repository)
    second_session = login(repository)

    assert first_session.access_token != second_session.access_token


def test_session_stores_token_digest(repository, account):
    session = login(repository)

    with closing(sqlite3.connect(repository.path)) as connection:
        row = connection.execute(
            "SELECT token_hash FROM sessions"
        ).fetchone()

    assert row is not None

    assert row[0] != session.access_token

    assert row[0] == sha256(
        session.access_token.encode("ascii")
    ).hexdigest()


def test_expired_session_is_rejected(repository, account):
    session = login(repository)

    assert resolve_session(
        repository,
        session.access_token,
        now=session.expires_at - 1,
    ) == account

    assert resolve_session(
        repository,
        session.access_token,
        now=session.expires_at,
    ) is None


def test_revoked_session_is_rejected(repository, account):
    session = login(repository)

    assert revoke_session(
        repository,
        session.access_token,
    ) is True

    assert resolve_session(
        repository,
        session.access_token,
        now=NOW,
    ) is None


def test_unknown_token_is_rejected(repository):
    assert resolve_session(
        repository,
        "x" * 43,
        now=NOW,
    ) is None


def test_malformed_token_is_rejected(repository):
    assert resolve_session(
        repository,
        "invalid-token",
        now=NOW,
    ) is None