"""
Async Tests using httpx.AsyncClient
======================================
Run: pytest test_async.py -v

Requires: pip install pytest-asyncio httpx
"""

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from main import app, reset_store


# ============ ASYNC FIXTURE ============


@pytest_asyncio.fixture
async def async_client():
    """Async test client — connects directly to ASGI app."""
    reset_store()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


# ============ ASYNC TESTS ============


@pytest.mark.asyncio
async def test_root(async_client):
    response = await async_client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "async app"}


@pytest.mark.asyncio
async def test_create_note(async_client):
    response = await async_client.post(
        "/notes/", json={"title": "Async Note", "content": "Written async"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Async Note"
    assert data["id"] == 1


@pytest.mark.asyncio
async def test_list_notes(async_client):
    # Create two notes
    await async_client.post("/notes/", json={"title": "A", "content": "a"})
    await async_client.post("/notes/", json={"title": "B", "content": "b"})

    # List
    response = await async_client.get("/notes/")
    assert response.status_code == 200
    assert len(response.json()) == 2


@pytest.mark.asyncio
async def test_get_note(async_client):
    create_resp = await async_client.post(
        "/notes/", json={"title": "Find Me", "content": "here"}
    )
    note_id = create_resp.json()["id"]

    response = await async_client.get(f"/notes/{note_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Find Me"


@pytest.mark.asyncio
async def test_get_note_not_found(async_client):
    response = await async_client.get("/notes/999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_concurrent_creates(async_client):
    """Test that async operations handle concurrency."""
    import asyncio

    tasks = [
        async_client.post("/notes/", json={"title": f"Note {i}", "content": str(i)})
        for i in range(10)
    ]
    responses = await asyncio.gather(*tasks)

    assert all(r.status_code == 201 for r in responses)

    # All 10 should exist
    list_resp = await async_client.get("/notes/")
    assert len(list_resp.json()) == 10
