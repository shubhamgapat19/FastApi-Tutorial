# Async / Await in Python

Async programming lets my code do other things while waiting for slow operations (database queries, API calls, file reads). Instead of blocking and waiting, it can handle other requests.

## Why Async Matters for FastAPI

FastAPI is built on top of **Starlette** (async web framework) and supports both:
- `async def` — non-blocking (use for I/O operations like DB, HTTP calls)
- `def` — blocking (FastAPI runs these in a thread pool automatically)

## Sync vs Async — The Analogy

**Sync (blocking):** I go to a restaurant, order food, stand at the counter doing nothing until it's ready.

**Async (non-blocking):** I go to a restaurant, order food, sit down and read a book. The waiter calls me when food is ready.

## Basic Syntax

```python
import asyncio

# Regular function (sync)
def get_data_sync():
    # blocks until done
    return "data"

# Async function (coroutine)
async def get_data_async():
    await asyncio.sleep(1)  # simulates waiting (non-blocking)
    return "data"
```

## Key Rules

1. `async def` makes a function a **coroutine**
2. `await` can ONLY be used inside `async def`
3. `await` tells Python: "wait for this, but let other tasks run meanwhile"
4. To run async functions, I need an event loop (`asyncio.run()`)

## Common Patterns

```python
# Running multiple async tasks concurrently
async def main():
    # These run at the SAME TIME (not one after another)
    results = await asyncio.gather(
        fetch_user(1),
        fetch_user(2),
        fetch_user(3)
    )
    return results
```

## In FastAPI Context

```python
# Async endpoint — use when calling async DB, HTTP clients
@app.get("/users/{user_id}")
async def get_user(user_id: int):
    user = await database.fetch_user(user_id)  # non-blocking DB call
    return user

# Sync endpoint — FastAPI handles threading for me
@app.get("/cpu-task")
def heavy_computation():
    result = sum(range(1000000))  # CPU-bound, no await needed
    return {"result": result}
```

## When to Use What in FastAPI

| Situation | Use |
|-----------|-----|
| Calling async libraries (httpx, asyncpg, aiofiles) | `async def` |
| CPU-bound work (calculations, image processing) | `def` (regular) |
| Simple return, no I/O | Either works |
| Not sure | Use `def` — FastAPI handles it safely |

## Key Takeaways

- FastAPI handles both sync and async — I don't need to force everything to be async
- Use `async def` when I have `await` calls inside
- Use regular `def` when there's no async I/O — FastAPI runs it in a thread pool
- `asyncio.gather()` is powerful for running multiple operations concurrently
- Never use `time.sleep()` in async code — use `await asyncio.sleep()` instead
