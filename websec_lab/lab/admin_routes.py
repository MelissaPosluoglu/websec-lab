from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
)

from websec_lab.lab.auth_routes import (
    CurrentUserDep,
    RepositoryDep,
)
from websec_lab.lab.models import UserRecord, UserRole


router = APIRouter(
    prefix="/admin",
    tags=["Administration"],
)


def require_admin(user: CurrentUserDep) -> UserRecord:
    """Restrict access to administrators."""

    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=403,
            detail="Insufficient permissions",
            headers={"Cache-Control": "no-store"},
        )

    return user


AdminUserDep = Annotated[
    UserRecord,
    Depends(require_admin),
]


@router.get("/statistics")
def get_statistics(
    repository: RepositoryDep,
    admin: AdminUserDep,
    response: Response,
) -> dict[str, int]:
    """Return statistics to authorized administrators."""

    response.headers["Cache-Control"] = "no-store"

    return repository.get_statistics()