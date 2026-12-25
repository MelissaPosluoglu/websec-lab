from fastapi import FastAPI


def create_app() -> FastAPI:
    """Create and configure the websec-lab application."""

    app = FastAPI(
        title="websec-lab",
        description="Controlled web application security assessment environment.",
        version="0.1.0",
    )

    @app.get("/health", tags=["System"])
    def health_check() -> dict[str, str]:
        """Return the current application health status."""

        return {
            "service": "websec-lab",
            "status": "ok",
        }

    return app


app = create_app()