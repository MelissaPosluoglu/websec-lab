from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from websec_lab.lab.auth_routes import router as auth_router
from websec_lab.lab.database import SQLiteRepository

from websec_lab.lab.document_routes import router as document_router
from websec_lab.lab.admin_routes import router as admin_router
from websec_lab.lab.security_headers import add_security_headers


def create_app(
    database_path: str | Path = "websec-lab.db",
) -> FastAPI:
    """Create and configure the websec-lab application."""

    repository = SQLiteRepository(database_path)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        repository.initialize()
        yield

    app = FastAPI(
        title="websec-lab",
        description="Controlled web application security assessment environment.",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.state.repository = repository
    app.middleware("http")(add_security_headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request,
        exc: RequestValidationError,
    ):
        return JSONResponse(
            status_code=422,
            content={"detail": "Invalid request payload"},
            headers={"Cache-Control": "no-store"},
        )

    @app.get("/health", tags=["System"])
    def health_check() -> dict[str, str]:
        return {
            "service": "websec-lab",
            "status": "ok",
        }

    app.include_router(auth_router)
    app.include_router(document_router)
    app.include_router(admin_router)

    return app


app = create_app()
