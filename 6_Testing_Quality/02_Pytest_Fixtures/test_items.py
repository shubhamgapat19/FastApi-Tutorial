"""
Test file using fixtures from conftest.py
==========================================
Run: pytest test_items.py -v

Notice: no imports of fixtures needed — pytest finds them in conftest.py.
"""

import pytest


# ============ BASIC TESTS USING client FIXTURE ============


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "fixtures demo"


def test_create_item(client):
    response = client.post("/items/", json={"name": "Pen", "price": 2.50})
    assert response.status_code == 201
    assert response.json()["name"] == "Pen"


# ============ TESTS USING sample_item FIXTURE ============


def test_get_existing_item(client, sample_item):
    """sample_item fixture already created an item for us."""
    item_id = sample_item["id"]
    response = client.get(f"/items/{item_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Test Item"


def test_delete_existing_item(client, sample_item):
    item_id = sample_item["id"]
    response = client.delete(f"/items/{item_id}")
    assert response.status_code == 204


# ============ TESTS USING multiple_items FIXTURE ============


def test_list_items_pagination(client, multiple_items):
    """5 items exist from fixture."""
    response = client.get("/items/?limit=3")
    assert len(response.json()) == 3

    response = client.get("/items/?skip=3")
    assert len(response.json()) == 2


# ============ PARAMETRIZE — Data-Driven Tests ============


@pytest.mark.parametrize(
    "name,price,expected_status",
    [
        ("Laptop", 999.99, 201),  # valid
        ("Mouse", 25.0, 201),  # valid
        ("", 10.0, 422),  # empty name → validation error
        ("  ", 10.0, 422),  # whitespace name → validation error
        ("Keyboard", -5.0, 422),  # negative price → validation error
    ],
)
def test_create_item_validation(client, name, price, expected_status):
    response = client.post("/items/", json={"name": name, "price": price})
    assert response.status_code == expected_status


# ============ PARAMETRIZE — Multiple Assertions ============


@pytest.mark.parametrize(
    "item_id,expected_status",
    [
        (999, 404),
        (0, 404),
        (-1, 404),
    ],
)
def test_get_nonexistent_items(client, item_id, expected_status):
    response = client.get(f"/items/{item_id}")
    assert response.status_code == expected_status
