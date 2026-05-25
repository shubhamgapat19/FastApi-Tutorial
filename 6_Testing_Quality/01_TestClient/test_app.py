"""
Tests for the items API using TestClient.
==========================================
Run: pytest test_app.py -v
"""

from fastapi.testclient import TestClient

from main import app, items_db

client = TestClient(app)


# ============ SETUP/TEARDOWN ============

def setup_function():
    """Clear DB before each test for isolation."""
    items_db.clear()


# ============ TEST ROOT ============

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "hello", "status": "running"}


# ============ TEST CREATE ============

def test_create_item():
    payload = {"name": "Laptop", "price": 999.99, "description": "A fast laptop"}
    response = client.post("/items/", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Laptop"
    assert data["price"] == 999.99
    assert "id" in data


def test_create_item_minimal():
    """Only required fields."""
    response = client.post("/items/", json={"name": "Mouse", "price": 25.0})
    assert response.status_code == 201
    assert response.json()["description"] is None


def test_create_item_invalid():
    """Missing required field → 422."""
    response = client.post("/items/", json={"name": "No Price"})
    assert response.status_code == 422


# ============ TEST READ ============

def test_get_item():
    # Create first
    client.post("/items/", json={"name": "Book", "price": 15.0})
    # Then get
    response = client.get("/items/1")
    assert response.status_code == 200
    assert response.json()["name"] == "Book"


def test_get_item_not_found():
    response = client.get("/items/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Item not found"


def test_list_items_empty():
    response = client.get("/items/")
    assert response.status_code == 200
    assert response.json() == []


def test_list_items_with_pagination():
    # Create 5 items
    for i in range(5):
        client.post("/items/", json={"name": f"Item {i}", "price": float(i)})

    # Get first 2
    response = client.get("/items/?skip=0&limit=2")
    assert len(response.json()) == 2

    # Skip 3, get rest
    response = client.get("/items/?skip=3&limit=10")
    assert len(response.json()) == 2


# ============ TEST UPDATE ============

def test_update_item():
    client.post("/items/", json={"name": "Old Name", "price": 10.0})
    response = client.put("/items/1", json={"name": "New Name", "price": 20.0})

    assert response.status_code == 200
    assert response.json()["name"] == "New Name"
    assert response.json()["price"] == 20.0


def test_update_item_not_found():
    response = client.put("/items/999", json={"name": "X", "price": 1.0})
    assert response.status_code == 404


# ============ TEST DELETE ============

def test_delete_item():
    client.post("/items/", json={"name": "Delete Me", "price": 5.0})
    response = client.delete("/items/1")
    assert response.status_code == 204

    # Verify it's gone
    response = client.get("/items/1")
    assert response.status_code == 404


def test_delete_item_not_found():
    response = client.delete("/items/999")
    assert response.status_code == 404
