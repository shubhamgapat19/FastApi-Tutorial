"""
Production-Ready FastAPI App — ready to deploy
=================================================
This is a template you can deploy to Railway/Render/Azure.

Local: uvicorn app.main:app --reload
Prod:  uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 4
"""

import os
import time

import structlog
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings

# ============ SETTINGS ============


class Settings(BaseSettings):
    app_name: str = "My FastAPI App"
    debug: bool = False
    database_url: str = "sqlite:///./app.db"
    redis_url: str = "redis://localhost:6379"
    secret_key: str = "change-me-in-production"
    allowed_origins: list[str] = ["http://localhost:3000"]
    sentry_dsn: str = ""

    model_config = {"env_file": ".env"}


settings = Settings()

# ============ LOGGING ============

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer() if not settings.debug
        else structlog.dev.ConsoleRenderer(),
    ]
)
logger = structlog.get_logger()

# ============ SENTRY (optional) ============

if settings.sentry_dsn:
    import sentry_sdk
    sentry_sdk.init(dsn=settings.sentry_dsn, traces_sample_rate=0.1)

# ============ APP ============

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    docs_url="/docs" if settings.debug else None,  # disable docs in prod
    redoc_url=None,
)

# ============ CORS ============

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

# ============ LOGGING MIDDLEWARE ============


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    logger.info(
        "request",
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        ms=round((time.time() - start) * 1000),
    )
    return response


# ============ HEALTH ============


@app.get("/health")
def health():
    return {"status": "healthy", "app": settings.app_name}


# ============ ROUTES ============


@app.get("/")
def root():
    return {"message": f"Welcome to {settings.app_name}", "docs": "/docs" if settings.debug else "disabled"}
