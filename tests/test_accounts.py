import sqlite3

import pytest
from pydantic import ValidationError

from websec_lab.lab.auth import (
    register_user,
    verify_password,
)
from websec_lab.lab.database import SQLiteRepository
from websec_lab.lab.models import UserRegistration, UserRole

from uuid import uuid4

from websec_lab.lab.models import UserRecord


PASSWORD = "synthetic-lab-passphrase"


@pytest.fixture
def repository(tmp_path):
    repository = SQLiteRepository(tmp_path / "accounts.db")
    repository.initialize()
    return repository


def test_registration_stores_hashed_credentials(repository):
    user = register_user(
        repository,
        UserRegistration(
            username="alice",
            password=PASSWORD,
        ),
    )

    credentials = repository.get_user_credentials("alice")

    assert credentials is not None

    stored_user, password_hash = credentials

    assert stored_user == user
    assert user.role == UserRole.USER
    assert password_hash != PASSWORD
    assert verify_password(PASSWORD, password_hash)
    assert "password_hash" not in user.model_dump()


def test_registration_rejects_short_password():
    with pytest.raises(ValidationError):
        UserRegistration(
            username="alice",
            password="short",
        )


def test_registration_rejects_client_supplied_role():
    with pytest.raises(ValidationError):
        UserRegistration(
            username="alice",
            password=PASSWORD,
            role="admin",
        )


def test_unknown_user_has_no_credentials(repository):
    assert repository.get_user_credentials("unknown") is None


def test_duplicate_registration_is_rejected(repository):
    register_user(
        repository,
        UserRegistration(
            username="alice",
            password=PASSWORD,
        ),
    )

    with pytest.raises(sqlite3.IntegrityError):
        register_user(
            repository,
            UserRegistration(
                username="alice",
                password="another-lab-passphrase",
            ),
        )

    credentials = repository.get_user_credentials("alice")

    assert credentials is not None
    _, password_hash = credentials

    assert verify_password(PASSWORD, password_hash)


def test_failed_credential_insert_rolls_back_user(repository):
    user = UserRecord(
        id=uuid4(),
        username="rollback-user",
    )

    with pytest.raises(sqlite3.IntegrityError):
        repository.add_user_with_credentials(
            user,
            None,  # type: ignore[arg-type]
        )

    repository.add_user(user)