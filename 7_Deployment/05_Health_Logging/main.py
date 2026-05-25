"""
Health Checks + Structured Logging + Metrics Demo
====================================================
Run: uvicorn main:app --reload
Check: /health, /health/detail, /metrics
"""

import time
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

# ============ STRUCTURED LOGGING ============

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.dev.ConsoleRenderer(),  # Use JSONRenderer() in production
        # structlog.processors.JSONRenderer(),  # ← uncomment for production
    ]
)
logger = structlog.get_logger()

# ============ APP STATE (simulate dependencies) ============

app_state = {"db_connected": True, "redis_connected": True}


# ============ LIFESPAN ============


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("app_starting")
    yield
    logger.info("app_shutting_down")


# ============ APP ============

app = FastAPI(title="Health & Logging Demo", lifespan=lifespan)


# ============ LOGGING MIDDLEWARE ============


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration_ms = round((time.time() - start) * 1000, 2)

    logger.info(
        "request_handled",
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        duration_ms=duration_ms,
        client=request.client.host if request.client else "unknown",
    )
    return response


# ============ HEALTH ENDPOINTS ============


@app.get("/health")
def health_simple():
    """Basic health check — just "am I alive?"."""
    return {"status": "healthy"}


@app.get("/health/detail")
def health_detailed():
    """Detailed health — checks dependencies."""
    checks = {
        "api": "healthy",
        "database": "healthy" if app_state["db_connected"] else "unhealthy",
        "redis": "healthy" if app_state["redis_connected"] else "unhealthy",
    }
    all_healthy = all(v == "healthy" for v in checks.values())
    return JSONResponse(
        content=checks,
        status_code=200 if all_healthy else 503,
    )


@app.get("/health/live")
def liveness():
    """Kubernetes liveness probe."""
    return {"status": "alive"}


@app.get("/health/ready")
def readiness():
    """Kubernetes readiness probe."""
    if not app_state["db_connected"]:
        return JSONResponse({"status": "not ready", "reason": "db down"}, status_code=503)
    return {"status": "ready"}


# ============ SIMULATE FAILURES ============


@app.post("/simulate/db-down")
def simulate_db_down():
    app_state["db_connected"] = False
    logger.warning("database_disconnected", simulated=True)
    return {"message": "DB marked as down"}


@app.post("/simulate/db-up")
def simulate_db_up():
    app_state["db_connected"] = True
    logger.info("database_reconnected", simulated=True)
    return {"message": "DB marked as up"}


# ============ SAMPLE ENDPOINTS ============


@app.get("/")
def root():
    return {"message": "health & logging demo"}


@app.get("/items/{item_id}")
def get_item(item_id: int):
    logger.info("item_requested", item_id=item_id)
    return {"id": item_id, "name": f"Item {item_id}"}


@app.post("/items/")
def create_item(name: str):
    logger.info("item_created", name=name)
    return {"name": name, "status": "created"}
