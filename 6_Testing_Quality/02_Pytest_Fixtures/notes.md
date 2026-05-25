# Pytest Fixtures

Fixtures = reusable setup code that pytest injects into tests automatically.

## Why Fixtures?

Without fixtures: repeating `client = TestClient(app)` and DB setup in every test file.
With fixtures: define once in `conftest.py`, pytest auto-injects everywhere.

## Basic Fixture

```python
import pytest
from fastapi.testclient import TestClient
from main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_root(client):  # ← pytest sees param name matches fixture
    response = client.get("/")
    assert response.status_code == 200
```

## conftest.py — Shared Fixtures

Any fixture in `conftest.py` is auto-discovered by all tests in same directory (and subdirectories).

```
tests/
├── conftest.py        ← fixtures here available to ALL test files
├── test_items.py
├── test_users.py
└── test_auth.py
```

## Fixture Scopes

```python
@pytest.fixture(scope="function")   # DEFAULT — runs per test
@pytest.fixture(scope="class")      # runs per test class
@pytest.fixture(scope="module")     # runs per test file
@pytest.fixture(scope="session")    # runs ONCE for entire test suite
```

For FastAPI: usually `function` scope (fresh state per test) or `session` scope (expensive setup like DB engine).

## Yield Fixtures (Setup + Teardown)

```python
@pytest.fixture
def client():
    # SETUP
    client = TestClient(app)
    yield client
    # TEARDOWN (runs after test finishes)
    # cleanup code here
```

## Fixture Composition (Fixtures Using Fixtures)

```python
@pytest.fixture
def db_session():
    session = SessionLocal()
    yield session
    session.close()

@pytest.fixture
def client(db_session):  # ← uses db_session fixture
    def override_get_db():
        yield db_session
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
```

## @pytest.mark.parametrize — Run Same Test with Different Data

```python
@pytest.mark.parametrize("name,price,expected_status", [
    ("Laptop", 999.99, 201),
    ("", 999.99, 422),        # empty name → validation error
    ("Mouse", -5.0, 422),     # negative price → validation error
])
def test_create_item(client, name, price, expected_status):
    response = client.post("/items/", json={"name": name, "price": price})
    assert response.status_code == expected_status
```

## autouse — Auto-Apply Fixture

```python
@pytest.fixture(autouse=True)
def clear_db():
    """Runs automatically before every test — no need to pass as param."""
    items_db.clear()
    yield
    items_db.clear()
```

## Key Points

- Fixtures are dependency injection for tests
- `conftest.py` = shared fixtures (no imports needed)
- `yield` = setup before, teardown after
- `scope` controls how often fixture runs
- `parametrize` = data-driven tests (one test, many inputs)
- `autouse=True` = applies to all tests without explicitly requesting
