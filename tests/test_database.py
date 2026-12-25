import sqlite3

from uuid import uuid4

import pytest

from websec_lab.lab.database import SQLiteRepository
from websec_lab.lab.models import DocumentCreate, UserRecord


@pytest.fixture
def repository(tmp_path):
    repository = SQLiteRepository(tmp_path / "test.db")
    repository.initialize()
    return repository


def create_user(repository, username):
    user = UserRecord(
        id=uuid4(),
        username=username,
    )

    repository.add_user(user)
    return user


def test_document_persistence(repository):
    alice = create_user(repository, "alice")

    document = repository.create_document(
        owner_id=alice.id,
        data=DocumentCreate(
            title="Alice's security notes",
            content="Synthetic confidential information.",
        ),
    )

    reopened_repository = SQLiteRepository(repository.path)

    stored_document = reopened_repository.get_document_for_owner(
        document.id,
        alice.id,
    )

    assert stored_document == document


def test_document_requires_existing_owner(repository):
    with pytest.raises(sqlite3.IntegrityError):
        repository.create_document(
            owner_id=uuid4(),
            data=DocumentCreate(
                title="Test document",
                content="Synthetic data.",
            ),
        )


def test_document_access_is_restricted_to_owner(repository):
    alice = create_user(repository, "alice")
    bob = create_user(repository, "bob")

    alice_document = repository.create_document(
        owner_id=alice.id,
        data=DocumentCreate(
            title="Alice's document",
            content="Alice's synthetic data.",
        ),
    )

    bob_document = repository.create_document(
        owner_id=bob.id,
        data=DocumentCreate(
            title="Bob's document",
            content="Bob's synthetic data.",
        ),
    )

    assert repository.get_document_for_owner(
        alice_document.id, alice.id
    ) == alice_document

    assert repository.get_document_for_owner(
        alice_document.id, bob.id
    ) is None

    assert repository.list_documents_for_owner(
        alice.id
    ) == [alice_document]

    assert repository.list_documents_for_owner(
        bob.id
    ) == [bob_document]


def test_duplicate_username_is_rejected(repository):
    create_user(repository, "alice")

    with pytest.raises(sqlite3.IntegrityError):
        create_user(repository, "alice")