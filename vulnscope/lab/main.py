from fastapi import FastAPI


def create_app() -> FastAPI:
    """Create and configure the VulnScope lab application."""

    app = FastAPI(
        title="VulnScope Lab",
        description="Controlled web application security assessment environment.",
        version="0.1.0",
    )

    @app.get("/health", tags=["System"])
    def health_check() -> dict[str, str]:
        """Return the current application health status."""

        return {
            "service": "vulnscope-lab",
            "status": "ok",
        }

    return app


app = create_app()