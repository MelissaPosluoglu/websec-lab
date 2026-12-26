from uuid import UUID

from fastapi import APIRouter, HTTPException, Response

from websec_lab.lab.auth_routes import (
    CurrentUserDep,
    RepositoryDep,
)
from websec_lab.lab.models import (
    DocumentCreate,
    DocumentRecord,
)


router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


@router.post(
    "",
    response_model=DocumentRecord,
    status_code=201,
)
def create_document(
    data: DocumentCreate,
    repository: RepositoryDep,
    user: CurrentUserDep,
    response: Response,
) -> DocumentRecord:
    """Create a document owned by the authenticated user."""

    response.headers["Cache-Control"] = "no-store"

    return repository.create_document(
        owner_id=user.id,
        data=data,
    )


@router.get("", response_model=list[DocumentRecord])
def list_documents(
    repository: RepositoryDep,
    user: CurrentUserDep,
    response: Response,
) -> list[DocumentRecord]:
    """List documents belonging to the authenticated user."""

    response.headers["Cache-Control"] = "no-store"

    return repository.list_documents_for_owner(user.id)


@router.get(
    "/{document_id}",
    response_model=DocumentRecord,
)
def get_document(
    document_id: UUID,
    repository: RepositoryDep,
    user: CurrentUserDep,
    response: Response,
) -> DocumentRecord:
    """Retrieve an accessible document."""

    document = repository.get_document_for_owner(
        document_id,
        user.id,
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
            headers={"Cache-Control": "no-store"},
        )

    response.headers["Cache-Control"] = "no-store"

    return document