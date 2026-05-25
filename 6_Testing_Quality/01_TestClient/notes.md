# TestClient

FastAPI's TestClient = zero-server testing. It wraps `httpx` to let me call endpoints as if they were live.

## How It Works

```
TestClient ──wraps──> httpx ──calls──> ASGI app directly (no network, no uvicorn)
```

No server starts. No port is opened. Tests run at function-call speed.

## Install

```bash
pip install httpx pytest
```

`httpx` is needed because TestClient uses it internally (replaced `requests` in newer FastAPI).

## Basic Usage

```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "hello"}
```

## Testing Different HTTP Methods

```python
# POST with JSON body
def test_create_item():
    response = client.post("/items/", json={"name": "Laptop", "price": 999.99})
    assert response.status_code == 201
    assert response.json()["name"] == "Laptop"

# PUT
def test_update_item():
    response = client.put("/items/1", json={"name": "Updated", "price": 100.0})
    assert response.status_code == 200

# DELETE
def test_delete_item():
    response = client.delete("/items/1")
    assert response.status_code == 204
```

## Testing Query Parameters

```python
def test_search_items():
    response = client.get("/items/?q=laptop&skip=0&limit=10")
    assert response.status_code == 200
    assert len(response.json()) <= 10
```

## Testing Headers & Auth

```python
def test_protected_route():
    # Without token → 401
    response = client.get("/protected/")
    assert response.status_code == 401

    # With token → 200
    response = client.get(
        "/protected/",
        headers={"Authorization": "Bearer fake-token-123"}
    )
    assert response.status_code == 200
```

## Testing Validation Errors (422)

```python
def test_invalid_body():
    response = client.post("/items/", json={"name": 123})  # name should be str
    assert response.status_code == 422
    assert "detail" in response.json()
```

## Running Tests

```bash
# Run all tests
pytest

# Verbose output
pytest -v

# Run specific file
pytest test_main.py

# Run specific test
pytest test_main.py::test_root

# Show print statements
pytest -s
```

## Key Points

- `TestClient` is synchronous (even if endpoints are async)
- No server starts — direct ASGI call
- Returns `httpx.Response` with `.json()`, `.status_code`, `.headers`
- Perfect for unit testing individual endpoints
- For async testing, use `httpx.AsyncClient` (Lesson 05)
