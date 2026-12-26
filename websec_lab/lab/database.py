import sqlite3

from collections.abc import Iterator
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4

from websec_lab.lab.models import (
    DocumentCreate,
    DocumentRecord,
    UserRecord,
)


class SQLiteRepository:
    """Persistent storage for users and documents."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        with closing(sqlite3.connect(self.path)) as connection:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")

            with connection:
                yield connection

    def initialize(self) -> None:
        """Create the database schema."""

        with self._connection() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY NOT NULL,
                    username TEXT NOT NULL UNIQUE,
                    role TEXT NOT NULL
                        CHECK (role IN ('user', 'admin'))
                );

                CREATE TABLE IF NOT EXISTS user_credentials (
                    user_id TEXT PRIMARY KEY NOT NULL,
                    password_hash TEXT NOT NULL,
                    FOREIGN KEY (user_id)
                    REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS sessions (
                    token_hash TEXT PRIMARY KEY NOT NULL,
                    user_id TEXT NOT NULL,
                    expires_at INTEGER NOT NULL,
                    FOREIGN KEY (user_id)
                    REFERENCES user_credentials(user_id)
                    ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_sessions_user
                ON sessions(user_id);

                CREATE TABLE IF NOT EXISTS documents (
                    id TEXT PRIMARY KEY NOT NULL,
                    owner_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (owner_id) REFERENCES users(id)
                );

                CREATE INDEX IF NOT EXISTS idx_documents_owner
                ON documents(owner_id);
                """
            )

    def add_user(self, user: UserRecord) -> None:
        """Store an internally created user."""

        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO users (id, username, role)
                VALUES (?, ?, ?)
                """,
                (str(user.id), user.username, user.role.value),
            )

    def create_document(
        self,
        owner_id: UUID,
        data: DocumentCreate,
    ) -> DocumentRecord:
        """Create a document belonging to an existing user."""

        document = DocumentRecord(
            id=uuid4(),
            owner_id=owner_id,
            created_at=datetime.now(timezone.utc),
            **data.model_dump(),
        )

        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO documents
                (id, owner_id, title, content, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    str(document.id),
                    str(document.owner_id),
                    document.title,
                    document.content,
                    document.created_at.isoformat(),
                ),
            )

        return document

    def get_document_for_owner(
        self,
        document_id: UUID,
        owner_id: UUID,
    ) -> DocumentRecord | None:
        """Retrieve a document restricted to its owner."""

        with self._connection() as connection:
            row = connection.execute(
                """
                SELECT * FROM documents
                WHERE id = ? AND owner_id = ?
                """,
                (str(document_id), str(owner_id)),
            ).fetchone()

        if row is None:
            return None

        return DocumentRecord.model_validate(dict(row))

    def list_documents_for_owner(
        self,
        owner_id: UUID,
    ) -> list[DocumentRecord]:
        """Retrieve documents belonging to a specific user."""

        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT * FROM documents
                WHERE owner_id = ?
                ORDER BY created_at, id
                """,
                (str(owner_id),),
            ).fetchall()

        return [
            DocumentRecord.model_validate(dict(row))
            for row in rows
        ]

    def add_user_with_credentials(
        self,
        user: UserRecord,
        password_hash: str,
    ) -> None:
        """Store a user and credentials atomically."""

        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO users (id, username, role)
                VALUES (?, ?, ?)
                """,
                (str(user.id), user.username, user.role.value),
            )

            connection.execute(
                """
                INSERT INTO user_credentials
                (user_id, password_hash)
                VALUES (?, ?)
                """,
                (str(user.id), password_hash),
            )

    def get_user_credentials(
        self,
        username: str,
    ) -> tuple[UserRecord, str] | None:
        """Retrieve user information and its stored password hash."""

        with self._connection() as connection:
            row = connection.execute(
                """
                SELECT users.id, users.username, users.role,
                       user_credentials.password_hash
                FROM users
                INNER JOIN user_credentials
                    ON users.id = user_credentials.user_id
                WHERE users.username = ?
                """,
                (username,),
            ).fetchone()

        if row is None:
            return None

        user = UserRecord(
            id=row["id"],
            username=row["username"],
            role=row["role"],
        )

        return user, row["password_hash"]



    def add_session(
        self,
        user_id: UUID,
        token_hash: str,
        expires_at: int,
    ) -> None:
        """Store an authenticated session."""

        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO sessions
                (token_hash, user_id, expires_at)
                VALUES (?, ?, ?)
                """,
                (token_hash, str(user_id), expires_at),
            )

    def get_session_user(
        self,
        token_hash: str,
        now: int,
    ) -> UserRecord | None:
        """Retrieve the user of a valid session."""

        with self._connection() as connection:
            row = connection.execute(
                """
                SELECT users.id, users.username, users.role
                FROM sessions
                INNER JOIN users
                    ON sessions.user_id = users.id
                WHERE sessions.token_hash = ?
                    AND sessions.expires_at > ?
                """,
                (token_hash, now),
            ).fetchone()

        if row is None:
            return None

        return UserRecord.model_validate(dict(row))

    def revoke_session(self, token_hash: str) -> bool:
        """Remove an authenticated session."""

        with self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM sessions WHERE token_hash = ?",
                (token_hash,),
            )

            return cursor.rowcount == 1


    def get_statistics(self) -> dict[str, int]:
        """Retrieve aggregate lab statistics."""

        with self._connection() as connection:
            row = connection.execute(
                """
                SELECT
                    (SELECT COUNT(*) FROM users) AS users,
                    (SELECT COUNT(*) FROM documents) AS documents
                """
            ).fetchone()

        return {
            "users": row["users"],
            "documents": row["documents"],
        }