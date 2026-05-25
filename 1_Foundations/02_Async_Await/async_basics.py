"""
Async / Await Basics - Practice File
======================================
Learning how async works in Python before using it in FastAPI.
"""

import asyncio
import time


# ============ SYNC vs ASYNC COMPARISON ============

# --- Synchronous (blocking) ---
def fetch_data_sync(name: str, delay: int) -> str:
    """Simulates a slow operation (like DB query) - BLOCKING."""
    print(f"[SYNC] Starting {name}...")
    time.sleep(delay)  # Blocks everything
    print(f"[SYNC] Finished {name}")
    return f"{name} data"


def run_sync():
    """Run 3 tasks synchronously - one after another."""
    start = time.time()

    result1 = fetch_data_sync("User DB", 2)
    result2 = fetch_data_sync("Orders DB", 2)
    result3 = fetch_data_sync("Products DB", 2)

    elapsed = time.time() - start
    print(f"[SYNC] Total time: {elapsed:.1f}s")  # ~6 seconds
    print(f"[SYNC] Results: {result1}, {result2}, {result3}\n")


# --- Asynchronous (non-blocking) ---
async def fetch_data_async(name: str, delay: int) -> str:
    """Simulates a slow operation - NON-BLOCKING."""
    print(f"[ASYNC] Starting {name}...")
    await asyncio.sleep(delay)  # Lets other tasks run while waiting
    print(f"[ASYNC] Finished {name}")
    return f"{name} data"


async def run_async():
    """Run 3 tasks concurrently - all at the same time."""
    start = time.time()

    # asyncio.gather runs all tasks concurrently
    results = await asyncio.gather(
        fetch_data_async("User DB", 2),
        fetch_data_async("Orders DB", 2),
        fetch_data_async("Products DB", 2),
    )

    elapsed = time.time() - start
    print(f"[ASYNC] Total time: {elapsed:.1f}s")  # ~2 seconds (not 6!)
    print(f"[ASYNC] Results: {results}\n")


# ============ ASYNC PATTERNS ============

async def fetch_user(user_id: int) -> dict[str, str | int]:
    """Simulate async database fetch."""
    await asyncio.sleep(0.5)  # simulate network delay
    return {"id": user_id, "name": f"User_{user_id}"}


async def fetch_orders(user_id: int) -> list[dict[str, str | int]]:
    """Simulate fetching user orders."""
    await asyncio.sleep(0.3)
    return [
        {"order_id": 101, "item": "Laptop", "user_id": user_id},
        {"order_id": 102, "item": "Phone", "user_id": user_id},
    ]


async def get_user_with_orders(user_id: int) -> dict:
    """Fetch user and their orders concurrently."""
    # Both calls happen at the same time
    user, orders = await asyncio.gather(
        fetch_user(user_id),
        fetch_orders(user_id)
    )
    return {"user": user, "orders": orders}


# ============ SEQUENTIAL vs CONCURRENT ============

async def sequential_example():
    """Tasks run one after another (slow)."""
    start = time.time()

    user1 = await fetch_user(1)   # wait 0.5s
    user2 = await fetch_user(2)   # wait 0.5s
    user3 = await fetch_user(3)   # wait 0.5s

    elapsed = time.time() - start
    print(f"[SEQUENTIAL] Time: {elapsed:.1f}s, Got: {[u['name'] for u in [user1, user2, user3]]}")


async def concurrent_example():
    """Tasks run at the same time (fast)."""
    start = time.time()

    users = await asyncio.gather(
        fetch_user(1),
        fetch_user(2),
        fetch_user(3)
    )

    elapsed = time.time() - start
    print(f"[CONCURRENT] Time: {elapsed:.1f}s, Got: {[u['name'] for u in users]}")


# ============ ASYNC WITH ERROR HANDLING ============

async def risky_fetch(item_id: int) -> dict:
    """Simulates a fetch that might fail."""
    await asyncio.sleep(0.2)
    if item_id == 3:
        raise ValueError(f"Item {item_id} not found!")
    return {"id": item_id, "status": "ok"}


async def safe_fetch(item_id: int) -> dict:
    """Wraps risky fetch with error handling."""
    try:
        result = await risky_fetch(item_id)
        return result
    except ValueError as e:
        return {"id": item_id, "status": "error", "message": str(e)}


async def error_handling_example():
    """Demonstrates error handling in async code."""
    results = await asyncio.gather(
        safe_fetch(1),
        safe_fetch(2),
        safe_fetch(3),  # This one "fails"
        safe_fetch(4),
    )
    print(f"\n[ERROR HANDLING] Results:")
    for r in results:
        print(f"  {r}")


# ============ MAIN ============

async def main():
    """Run all examples."""
    print("=" * 50)
    print("SYNC vs ASYNC DEMO")
    print("=" * 50)

    # Sync demo
    run_sync()

    # Async demo
    await run_async()

    print("=" * 50)
    print("SEQUENTIAL vs CONCURRENT")
    print("=" * 50)
    await sequential_example()
    await concurrent_example()

    print("\n" + "=" * 50)
    print("USER WITH ORDERS (concurrent fetch)")
    print("=" * 50)
    result = await get_user_with_orders(1)
    print(f"  User: {result['user']}")
    print(f"  Orders: {result['orders']}")

    print("\n" + "=" * 50)
    print("ERROR HANDLING IN ASYNC")
    print("=" * 50)
    await error_handling_example()


# Entry point
if __name__ == "__main__":
    asyncio.run(main())
