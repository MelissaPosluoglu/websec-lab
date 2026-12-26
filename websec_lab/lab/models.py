from enum import StrEnum
from typing import Annotated
from uuid import UUID

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    StringConstraints,
)


Username = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=3, max_length=50),
]

DocumentTitle = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=120),
]

DocumentContent = Annotated[
    str,
    StringConstraints(min_length=1, max_length=10000),
]


class UserRole(StrEnum):
    USER = "user"
    ADMIN = "admin"


class UserRecord(BaseModel):
    """Internal representation of a lab user."""

    model_config = ConfigDict(extra="forbid")

    id: UUID
    username: Username
    role: UserRole = UserRole.USER


class DocumentCreate(BaseModel):
    """Client input for creating a document."""

    model_config = ConfigDict(extra="forbid")

    title: DocumentTitle
    content: DocumentContent


class DocumentRecord(DocumentCreate):
    """Stored document including server-managed attributes."""

    id: UUID
    owner_id: UUID
    created_at: AwareDatetime


class UserRegistration(BaseModel):
    """Validated input for creating a user account."""

    model_config = ConfigDict(extra="forbid")

    username: Username
    password: SecretStr = Field(
        min_length=15,
        max_length=128,
    )


class UserLogin(BaseModel):
    """Validated input for account authentication."""

    model_config = ConfigDict(extra="forbid")

    username: Username
    password: SecretStr = Field(
        min_length=1,
        max_length=128,
    )