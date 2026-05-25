# Async TestClient

`TestClient` is synchronous. For testing async endpoints properly (or if you need async fixtures), use `httpx.AsyncClient`.

## Why Async Testing?

- `TestClient` runs async endpoints in a thread pool (not truly async)
- `AsyncClient` runs in the same event loop as the app
- Required when testing WebSockets, async DB operations, or async dependencies
- Better simulation of real async behavior

## Setup

```bash
pip install httpx pytest-asyncio
```

## pytest-asyncio Configuration

```ini
# pytest.ini or pyproject.toml
[tool.pytest.ini_options]
asyncio_mode = "auto"   # all async tests run automatically
```

Or mark each test:

```python
@pytest.mark.asyncio
async def test_something():
    ...
```

## Basic Async Test

```python
import pytest
from httpx import ASGITransport, AsyncClient
from main import app

@pytest.mark.asyncio
async def test_root():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/")
        assert response.status_code == 200
```

## Async Fixture

```python
@pytest_asyncio.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

@pytest.mark.asyncio
async def test_items(async_client):
    response = await async_client.get("/items/")
    assert response.status_code == 200
```

## When to Use Which

| Scenario | Use |
|----------|-----|
| Simple endpoint tests | `TestClient` (simpler) |
| Async DB operations | `AsyncClient` |
| WebSocket testing | `AsyncClient` |
| Async fixtures needed | `AsyncClient` |
| Mixing sync + async | `TestClient` is fine |

## Key Differences

```python
# Sync (TestClient)
def test_sync():
    response = client.get("/")

# Async (AsyncClient)
async def test_async():
    response = await async_client.get("/")
```

## Key Points

- `ASGITransport(app=app)` connects httpx directly to the ASGI app
- `base_url="http://test"` is required but fake (no real HTTP)
- Use `async with` for proper resource cleanup
- `pytest-asyncio` handles the event loop
- `asyncio_mode = "auto"` saves writing `@pytest.mark.asyncio` everywhere
