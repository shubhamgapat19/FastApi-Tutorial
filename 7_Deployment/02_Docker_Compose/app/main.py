"""
FastAPI app configured for Docker Compose (PostgreSQL + Redis).
================================================================
Run: docker compose up --build
"""

from fastapi import FastAPI
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "FastAPI Compose Demo"
    debug: bool = False
    database_url: str = "postgresql://fastapi_user:fastapi_pass@db:5432/fastapi_db"
    redis_url: str = "redis://cache:6379"
    secret_key: str = "change-me"

    model_config = {"env_file": ".env"}


settings = Settings()
app = FastAPI(title=settings.app_name, debug=settings.debug)


@app.get("/")
def root():
    return {
        "app": settings.app_name,
        "database": settings.database_url.split("@")[1] if "@" in settings.database_url else "configured",
        "redis": settings.redis_url,
    }


@app.get("/health")
def health():
    """Health check endpoint for Docker/load balancers."""
    return {"status": "healthy"}
