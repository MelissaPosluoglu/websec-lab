import re

from dataclasses import dataclass, field
from hashlib import sha256
from secrets import token_urlsafe
from time import time

from websec_lab.lab.auth import authenticate_user
from websec_lab.lab.database import SQLiteRepository
from websec_lab.lab.models import UserLogin, UserRecord


SESSION_TTL_SECONDS = 900


@dataclass(frozen=True)
class IssuedSession:
    """Session information returned to an authenticated client."""

    access_token: str = field(repr=False)
    expires_at: int


def _token_hash(token: str) -> str:
    """Generate a digest of a session token."""

    return sha256(token.encode("ascii")).hexdigest()


def _valid_token_format(token: str) -> bool:
    """Validate the expected format of generated tokens."""

    return re.fullmatch(r"[A-Za-z0-9_-]{43}", token) is not None


def _timestamp(now: int | None) -> int:
    return int(time()) if now is None else now


def login_user(
    repository: SQLiteRepository,
    data: UserLogin,
    *,
    now: int | None = None,
) -> IssuedSession | None:
    """Authenticate credentials and issue a new session."""

    user = authenticate_user(repository, data)

    if user is None:
        return None

    token = token_urlsafe(32)
    expires_at = _timestamp(now) + SESSION_TTL_SECONDS

    repository.add_session(
        user_id=user.id,
        token_hash=_token_hash(token),
        expires_at=expires_at,
    )

    return IssuedSession(
        access_token=token,
        expires_at=expires_at,
    )


def resolve_session(
    repository: SQLiteRepository,
    token: str,
    *,
    now: int | None = None,
) -> UserRecord | None:
    """Resolve a valid session to its authenticated user."""

    if not _valid_token_format(token):
        return None

    return repository.get_session_user(
        _token_hash(token),
        _timestamp(now),
    )


def revoke_session(
    repository: SQLiteRepository,
    token: str,
) -> bool:
    """Invalidate a session immediately."""

    if not _valid_token_format(token):
        return False

    return repository.revoke_session(_token_hash(token))