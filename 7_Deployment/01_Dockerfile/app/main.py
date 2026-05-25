"""
Sample FastAPI app for Docker demo.
Build:  docker build -t fastapi-demo .
Run:    docker run -p 8000:8000 fastapi-demo
"""

from fastapi import FastAPI
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "FastAPI Docker Demo"
    debug: bool = False
    database_url: str = "sqlite:///./app.db"

    model_config = {"env_file": ".env"}


settings = Settings()
app = FastAPI(title=settings.app_name, debug=settings.debug)


@app.get("/")
def root():
    return {"app": settings.app_name, "status": "running"}


@app.get("/health")
def health():
    return {"status": "healthy"}
