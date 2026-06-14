from fastapi import FastAPI

from presentation.health.router import router as health_router


def create_app() -> FastAPI:
    app = FastAPI(title="CMD Portfolio Backend")
    app.include_router(health_router)
    return app


app = create_app()


def main() -> None:
    """Application entry point."""


if __name__ == "__main__":
    main()
