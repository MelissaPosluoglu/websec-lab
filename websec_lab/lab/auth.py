from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from uuid import uuid4

from websec_lab.lab.database import SQLiteRepository
from websec_lab.lab.models import UserRecord, UserRegistration

password_hasher = PasswordHasher()

def hash_password(password: str) -> str:
    """Generate an Argon2id password hash."""

    return password_hasher.hash(password)

def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against a trusted stored hash."""

    try:
        return password_hasher.verify(stored_hash, password)

    except (VerificationError, InvalidHashError):
        return False


def register_user(
    repository: SQLiteRepository,
    data: UserRegistration,
) -> UserRecord:
    """Create a user account with hashed credentials."""

    user = UserRecord(
        id=uuid4(),
        username=data.username,
    )

    password_hash = hash_password(
        data.password.get_secret_value()
    )

    repository.add_user_with_credentials(
        user,
        password_hash,
    )

    return user