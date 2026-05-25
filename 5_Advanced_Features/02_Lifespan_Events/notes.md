# Lifespan Events — Startup & Shutdown

Lifespan events let me run code when the app starts (setup) and when it stops (cleanup). Perfect for database connections, caches, ML models, etc.

## The Modern Way: `lifespan` Context Manager

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    # === STARTUP ===
    print("Starting up...")
    db_pool = await create_db_pool()
    app.state.db = db_pool

    yield  # App runs here

    # === SHUTDOWN ===
    print("Shutting down...")
    await db_pool.close()

app = FastAPI(lifespan=lifespan)
```

Everything before `yield` = startup. Everything after `yield` = shutdown.

## Old Way (deprecated but still works)

```python
@app.on_event("startup")
async def startup():
    app.state.db = await create_pool()

@app.on_event("shutdown")
async def shutdown():
    await app.state.db.close()
```

Use the new `lifespan` pattern instead — it's cleaner and not deprecated.

## Common Use Cases

| Resource | Startup | Shutdown |
|----------|---------|----------|
| DB pool | Create connection pool | Close all connections |
| Redis cache | Connect to Redis | Disconnect |
| ML model | Load model into memory | Free memory |
| HTTP client | Create httpx.AsyncClient | Close client |
| Scheduler | Start background scheduler | Stop scheduler |

## Sharing State with `app.state`

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.http_client = httpx.AsyncClient()
    app.state.model = load_ml_model()
    yield
    await app.state.http_client.aclose()

@app.get("/predict")
async def predict(request: Request):
    model = request.app.state.model
    return model.predict(...)
```

## Key Takeaways

- Use `lifespan` async context manager (not deprecated `on_event`)
- Before `yield` = startup, after `yield` = shutdown
- Store shared resources in `app.state`
- Access via `request.app.state.resource` in endpoints
- Async startup/shutdown — can `await` async operations
- Guaranteed cleanup even on crashes (shutdown code runs)
