"""
Pytest Fixtures Demo — conftest.py
====================================
This file is auto-discovered by pytest. All fixtures here are
available to every test file in this directory.
"""

import pytest
from fastapi.testclient import TestClient

from main import app, items_db


@pytest.fixture
def client():
    """Fresh TestClient for each test."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_database():
    """Auto-clear the fake DB before and after each test."""
    items_db.clear()
    yield
    items_db.clear()


@pytest.fixture
def sample_item(client):
    """Create and return a sample item (fixture using fixture)."""
    response = client.post(
        "/items/",
        json={"name": "Test Item", "price": 42.0, "description": "A test item"},
    )
    return response.json()


@pytest.fixture
def multiple_items(client):
    """Create 5 items and return them."""
    items = []
    for i in range(1, 6):
        response = client.post(
            "/items/",
            json={"name": f"Item {i}", "price": float(i * 10)},
        )
        items.append(response.json())
    return items
