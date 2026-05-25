"""
Lifespan Events — Startup & Shutdown
=======================================
Run: uvicorn main:app --reload

Watch terminal for startup/shutdown messages.
Resources are shared via app.state.
"""

from contextlib import asynccontextmanager
from datetime import datetime
from fastapi import FastAPI, Request
import httpx

# ============ FAKE RESOURCES ============

class FakeDBPool:
    """Simulates a database connection pool."""

    def __init__(self):
        self.connected = False
        self.connections = 0

    async def connect(self):
        self.connected = True
        self.connections = 5
        print("  [DB] Pool created with 5 connections")

    async def close(self):
        self.connected = False
        self.connections = 0
        print("  [DB] All connections closed")

    def status(self):
        return {"connected": self.connected, "pool_size": self.connections}


class FakeCache:
    """Simulates a Redis cache."""

    def __init__(self):
        self.store: dict[str, str] = {}
        self.connected = False

    async def connect(self):
        self.connected = True
        print("  [Cache] Connected to Redis")

    async def close(self):
        self.connected = False
        self.store.clear()
        print("  [Cache] Disconnected from Redis")

    def get(self, key: str) -> str | None:
        return self.store.get(key)

    def set(self, key: str, value: str):
        self.store[key] = value


# ============ LIFESPAN ============

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Everything before yield = STARTUP
    Everything after yield = SHUTDOWN
    """
    print("\n🚀 APPLICATION STARTING UP...")
    print("=" * 40)

    # --- Startup: Initialize resources ---

    # 1. Database pool
    db = FakeDBPool()
    await db.connect()
    app.state.db = db

    # 2. Cache
    cache = FakeCache()
    await cache.connect()
    app.state.cache = cache

    # 3. HTTP client (for calling external APIs)
    http_client = httpx.AsyncClient(timeout=30.0)
    app.state.http_client = http_client
    print("  [HTTP] AsyncClient created")

    # 4. App metadata
    app.state.started_at = datetime.now()
    print(f"  [App] Started at {app.state.started_at.isoformat()}")

    print("=" * 40)
    print("✅ All resources ready!\n")

    yield  # ← App runs here. Handles requests until shutdown.

    # --- Shutdown: Cleanup resources ---
    print("\n⏹️  APPLICATION SHUTTING DOWN...")
    print("=" * 40)

    await http_client.aclose()
    print("  [HTTP] AsyncClient closed")

    await cache.close()
    await db.close()

    print("=" * 40)
    print("👋 Cleanup complete. Goodbye!\n")


# ============ APP ============

app = FastAPI(title="Lifespan Events Demo", lifespan=lifespan)


# ============ ENDPOINTS ============

@app.get("/")
def root():
    return {"message": "Lifespan Demo", "docs": "/docs"}


@app.get("/health")
def health_check(request: Request):
    """Check all resources are healthy."""
    return {
        "status": "healthy",
        "db": request.app.state.db.status(),
        "cache_connected": request.app.state.cache.connected,
        "uptime_seconds": (datetime.now() - request.app.state.started_at).total_seconds(),
    }


@app.get("/cache/{key}")
def get_from_cache(key: str, request: Request):
    """Read from cache."""
    value = request.app.state.cache.get(key)
    if value is None:
        return {"key": key, "value": None, "hit": False}
    return {"key": key, "value": value, "hit": True}


@app.post("/cache/{key}")
def set_in_cache(key: str, value: str, request: Request):
    """Write to cache."""
    request.app.state.cache.set(key, value)
    return {"key": key, "value": value, "stored": True}


@app.get("/external")
async def call_external_api(request: Request):
    """Use shared HTTP client to call external API."""
    client: httpx.AsyncClient = request.app.state.http_client
    try:
        response = await client.get("https://httpbin.org/get")
        return {"status": response.status_code, "origin": response.json().get("origin")}
    except httpx.RequestError as e:
        return {"error": str(e)}


@app.get("/db-status")
def db_status(request: Request):
    """Check database pool status."""
    return request.app.state.db.status()
