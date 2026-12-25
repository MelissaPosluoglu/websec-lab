from uuid import uuid4

import pytest
from pydantic import ValidationError

from websec_lab.lab.models import (
    DocumentCreate,
    UserRecord,
    UserRole,
)


def test_valid_document():
    document = DocumentCreate(
        title="Security notes",
        content="Synthetic lab data.",
    )

    assert document.title == "Security notes"
    assert document.content == "Synthetic lab data."


@pytest.mark.parametrize("title", ["", "   ", "a" * 121])
def test_invalid_document_title(title):
    with pytest.raises(ValidationError):
        DocumentCreate(
            title=title,
            content="Synthetic lab data.",
        )


def test_document_rejects_client_supplied_owner():
    with pytest.raises(ValidationError) as error:
        DocumentCreate(
            title="Security notes",
            content="Synthetic lab data.",
            owner_id=uuid4(),
        )

    assert error.value.errors()[0]["type"] == "extra_forbidden"


def test_document_rejects_oversized_content():
    with pytest.raises(ValidationError):
        DocumentCreate(
            title="Security notes",
            content="a" * 10001,
        )


def test_default_user_role():
    user = UserRecord(
        id=uuid4(),
        username="alice",
    )

    assert user.role == UserRole.USER