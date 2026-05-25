"""
Async vs Sync Performance Demo
================================
Run: uvicorn main:app --reload

Test with:
  curl http://localhost:8000/sync-slow   (blocks thread pool)
  curl http://localhost:8000/async-slow  (non-blocking)

Try hitting /async-slow 5 times simultaneously — all complete in ~2s
Try hitting /sync-slow 5 times — depends on thread pool size
"""

import asyncio
import time
from datetime import datetime
from fastapi import FastAPI
import httpx

app = FastAPI(title="Async vs Sync Performance Demo")


# ============ SYNC ENDPOINTS ============

@app.get("/sync-slow")
def sync_slow():
    """
    Sync endpoint with blocking sleep.
    FastAPI runs this in a thread pool — safe, but limited concurrency.
    """
    start = time.time()
    time.sleep(2)  # Simulates slow sync DB call
    return {
        "type": "sync",
        "waited": f"{time.time() - start:.2f}s",
        "note": "Ran in thread pool — safe but limited",
    }


@app.get("/sync-cpu")
def sync_cpu_heavy():
    """
    CPU-intensive work — always use sync (def) for this.
    FastAPI puts it in thread pool so it doesn't block event loop.
    """
    start = time.time()
    # Simulate CPU work
    total = sum(i * i for i in range(1_000_000))
    return {
        "type": "sync-cpu",
        "result": total,
        "time": f"{time.time() - start:.3f}s",
        "note": "CPU work should always be in sync def",
    }


# ============ ASYNC ENDPOINTS ============

@app.get("/async-slow")
async def async_slow():
    """
    Async endpoint with non-blocking sleep.
    Other requests are served while this waits!
    """
    start = time.time()
    await asyncio.sleep(2)  # Non-blocking! Other requests still work
    return {
        "type": "async",
        "waited": f"{time.time() - start:.2f}s",
        "note": "Non-blocking — other requests served during wait",
    }


@app.get("/async-http")
async def async_http_call():
    """
    Async HTTP call using httpx — proper way to call external APIs.
    """
    start = time.time()
    async with httpx.AsyncClient() as client:
        response = await client.get("https://httpbin.org/delay/1")
    return {
        "type": "async-http",
        "external_status": response.status_code,
        "time": f"{time.time() - start:.2f}s",
    }


@app.get("/async-parallel")
async def async_parallel():
    """
    Multiple async operations in parallel with gather.
    3 operations that each take 1s → total ~1s (not 3s).
    """
    start = time.time()

    # Run 3 slow operations in parallel
    results = await asyncio.gather(
        asyncio.sleep(1),      # 1 second
        asyncio.sleep(1),      # 1 second (parallel)
        asyncio.sleep(1),      # 1 second (parallel)
    )

    return {
        "type": "async-parallel",
        "operations": 3,
        "time": f"{time.time() - start:.2f}s",
        "note": "3 x 1s operations completed in ~1s total (parallel!)",
    }


# ============ BAD EXAMPLE (what NOT to do) ============

@app.get("/async-bad")
async def async_bad_example():
    """
    ❌ BAD: Blocking call inside async endpoint.
    This blocks the ENTIRE event loop for 2 seconds!
    All other async endpoints freeze during this time.

    DON'T DO THIS IN PRODUCTION — this is just to demonstrate the problem.
    """
    start = time.time()
    time.sleep(2)  # ← THIS BLOCKS EVERYTHING!
    return {
        "type": "async-BAD",
        "time": f"{time.time() - start:.2f}s",
        "WARNING": "This blocked the event loop! Never use time.sleep in async def",
        "fix": "Use 'await asyncio.sleep()' or change to plain 'def'",
    }


# ============ RUN_IN_EXECUTOR (sync code in async context) ============

@app.get("/async-executor")
async def async_with_executor():
    """
    When you MUST call sync code from async endpoint,
    use run_in_executor to run it in a thread.
    """
    start = time.time()

    loop = asyncio.get_event_loop()
    # Run blocking code in thread pool (doesn't block event loop)
    result = await loop.run_in_executor(None, heavy_sync_work)

    return {
        "type": "async-executor",
        "result": result,
        "time": f"{time.time() - start:.2f}s",
        "note": "Sync code ran in thread pool via run_in_executor",
    }


def heavy_sync_work() -> int:
    """Simulates sync work that can't be made async."""
    time.sleep(1)
    return sum(range(100_000))


# ============ COMPARISON ENDPOINT ============

@app.get("/compare")
async def compare():
    """Shows timing of sequential vs parallel async operations."""
    # Sequential (one after another)
    start = time.time()
    await asyncio.sleep(0.5)
    await asyncio.sleep(0.5)
    await asyncio.sleep(0.5)
    sequential_time = time.time() - start

    # Parallel (all at once)
    start = time.time()
    await asyncio.gather(
        asyncio.sleep(0.5),
        asyncio.sleep(0.5),
        asyncio.sleep(0.5),
    )
    parallel_time = time.time() - start

    return {
        "sequential_3x500ms": f"{sequential_time:.2f}s",
        "parallel_3x500ms": f"{parallel_time:.2f}s",
        "speedup": f"{sequential_time / parallel_time:.1f}x faster",
    }


@app.get("/")
def root():
    return {
        "message": "Async vs Sync Demo",
        "try": [
            "/sync-slow (2s, thread pool)",
            "/async-slow (2s, non-blocking)",
            "/async-parallel (3 ops in 1s)",
            "/async-bad (DON'T do this)",
            "/compare (sequential vs parallel)",
        ],
    }
