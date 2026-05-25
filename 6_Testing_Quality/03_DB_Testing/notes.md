# Database Testing

Testing with a real database — but isolated so tests don't corrupt production data.

## Strategy: Separate Test Database

```
Production DB:  app.db        (real data)
Test DB:        test_app.db   (created/destroyed per test run)
```

## Approach 1: Override the DB URL

```python
# conftest.py
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(SQLALCHEMY_TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=engine)

@pytest.fixture(scope="session")
def setup_database():
    """Create all tables once for the test session."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
```

## Approach 2: Transaction Rollback (Preferred)

Each test runs inside a transaction that gets rolled back → zero leftover data.

```python
@pytest.fixture
def db_session(setup_database):
    """Each test gets a session that rolls back."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()
```

## Approach 3: In-Memory SQLite

Fastest — DB lives only in RAM:

```python
SQLALCHEMY_TEST_DATABASE_URL = "sqlite://"  # in-memory

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
```

Caveat: PostgreSQL-specific features (JSONB, arrays) won't work with SQLite.

## Wiring Test DB into FastAPI

```python
@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
```

## Test Isolation Checklist

- [ ] Each test starts with a known state
- [ ] Tests don't depend on each other's data
- [ ] Tests can run in any order (`pytest-randomly`)
- [ ] No leftover data after test suite finishes

## Key Points

- Never test against production DB
- Transaction rollback = fastest isolation
- In-memory SQLite = no file cleanup needed
- `dependency_overrides` swaps the real DB session for the test one
- `scope="session"` for engine/table creation (expensive, do once)
- `scope="function"` for individual sessions (fresh per test)
