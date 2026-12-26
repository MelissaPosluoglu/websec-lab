import sqlite3

from typing import Annotated, Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    Response,
)
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from websec_lab.lab.auth import register_user
from websec_lab.lab.database import SQLiteRepository
from websec_lab.lab.models import (
    UserLogin,
    UserRecord,
    UserRegistration,
)
from websec_lab.lab.sessions import (
    login_user,
    resolve_session,
    revoke_session,
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)

bearer_scheme = HTTPBearer(auto_error=False)


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_at: int


def authentication_error() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail="Authentication failed",
        headers={
            "WWW-Authenticate": "Bearer",
            "Cache-Control": "no-store",
        },
    )


def get_repository(request: Request) -> SQLiteRepository:
    return request.app.state.repository


RepositoryDep = Annotated[
    SQLiteRepository,
    Depends(get_repository),
]


def get_bearer_token(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
) -> str:
    if credentials is None:
        raise authentication_error()

    return credentials.credentials


TokenDep = Annotated[str, Depends(get_bearer_token)]


def get_current_user(
    repository: RepositoryDep,
    token: TokenDep,
) -> UserRecord:
    user = resolve_session(repository, token)

    if user is None:
        raise authentication_error()

    return user


CurrentUserDep = Annotated[
    UserRecord,
    Depends(get_current_user),
]


@router.post(
    "/register",
    response_model=UserRecord,
    status_code=201,
)
def register(
    data: UserRegistration,
    repository: RepositoryDep,
    response: Response,
) -> UserRecord:
    try:
        user = register_user(repository, data)

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Unable to register account",
        ) from None

    response.headers["Cache-Control"] = "no-store"

    return user


@router.post("/login", response_model=TokenResponse)
def login(
    data: UserLogin,
    repository: RepositoryDep,
    response: Response,
) -> TokenResponse:
    session = login_user(repository, data)

    if session is None:
        raise authentication_error()

    response.headers["Cache-Control"] = "no-store"

    return TokenResponse(
        access_token=session.access_token,
        expires_at=session.expires_at,
    )


@router.get("/me", response_model=UserRecord)
def current_user(
    user: CurrentUserDep,
    response: Response,
) -> UserRecord:
    response.headers["Cache-Control"] = "no-store"

    return user


@router.post("/logout", status_code=204)
def logout(
    repository: RepositoryDep,
    token: TokenDep,
    user: CurrentUserDep,
) -> Response:
    revoke_session(repository, token)

    return Response(
        status_code=204,
        headers={"Cache-Control": "no-store"},
    )