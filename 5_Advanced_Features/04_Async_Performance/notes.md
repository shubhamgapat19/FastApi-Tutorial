# Async vs Sync — When to Use Which

FastAPI supports both `async def` and regular `def` endpoints. Choosing wrong = wasted performance or blocked server.

## The Rule

| Operation Type | Use | Why |
|---------------|-----|-----|
| I/O waiting (network, DB, file) | `async def` + `await` | Doesn't block other requests |
| CPU-heavy (calculations, image processing) | `def` (sync) | FastAPI runs it in thread pool |
| Calling sync libraries (requests, psycopg2) | `def` (sync) | Can't await sync code |
| Calling async libraries (httpx, asyncpg) | `async def` | They provide `await`-able APIs |

## How FastAPI Handles Each

```python
# async def → runs directly on the event loop
@app.get("/async")
async def async_endpoint():
    result = await some_async_operation()  # Non-blocking
    return result

# def → FastAPI runs it in a thread pool (won't block event loop)
@app.get("/sync")
def sync_endpoint():
    result = some_blocking_operation()  # Blocking, but in separate thread
    return result
```

## The Danger: Blocking in async

```python
# ❌ BAD — blocks the entire event loop!
@app.get("/bad")
async def bad_endpoint():
    time.sleep(5)  # BLOCKS everything for 5 seconds!
    return {"data": "..."}

# ✅ GOOD — use await for async sleep
@app.get("/good")
async def good_endpoint():
    await asyncio.sleep(5)  # Non-blocking, other requests still work
    return {"data": "..."}

# ✅ ALSO GOOD — sync function (FastAPI handles threading)
@app.get("/also-good")
def also_good_endpoint():
    time.sleep(5)  # Blocking but in thread pool — safe
    return {"data": "..."}
```

## Common Libraries — Async vs Sync

| Task | Sync Library | Async Library |
|------|-------------|---------------|
| HTTP calls | `requests` | `httpx` (AsyncClient) |
| PostgreSQL | `psycopg2` | `asyncpg` |
| SQLAlchemy | sync engine | `create_async_engine` |
| Redis | `redis` | `aioredis` / `redis.asyncio` |
| File I/O | `open()` | `aiofiles` |
| Sleep | `time.sleep()` | `asyncio.sleep()` |

## Concurrency Model

```
async endpoint:     |--await DB--|  |--await API--|  |--respond--|
                         ↕ other requests run here ↕
sync endpoint:      |====blocking DB====|====respond====|
                    runs in thread pool, doesn't block event loop
```

## When to Use `async def`

- Calling async DB drivers (asyncpg, motor)
- Making HTTP requests with httpx.AsyncClient
- Using async file libraries (aiofiles)
- WebSocket endpoints (always async)
- Any `await`-able operation

## When to Use Plain `def`

- Calling sync DB libraries (psycopg2, sqlite3)
- CPU-intensive work (but consider moving to background task)
- Using `requests` library
- Simple endpoints with no I/O

## Key Takeaways

- `async def` + `await` = non-blocking I/O (best performance)
- Plain `def` = FastAPI auto-threads it (safe for sync code)
- NEVER block inside `async def` (no `time.sleep`, no sync DB calls)
- If unsure, use plain `def` — it's always safe
- Async shines with many concurrent I/O operations
- For CPU work, use background tasks or `run_in_executor`
