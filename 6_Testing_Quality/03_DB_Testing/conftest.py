"""
conftest.py — Test database setup with transaction rollback
=============================================================
Uses in-memory SQLite so no file cleanup needed.
Each test gets its own transaction that's rolled back after.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import Base, app, get_db

# ============ TEST DATABASE (in-memory) ============

SQLALCHEMY_TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=test_engine
)


# ============ CREATE TABLES ONCE ============


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Create all tables at start, drop at end."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


# ============ PER-TEST SESSION WITH ROLLBACK ============


@pytest.fixture
def db_session():
    """Each test gets a fresh session — rolled back after."""
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


# ============ TEST CLIENT WITH OVERRIDDEN DB ============


@pytest.fixture
def client(db_session):
    """TestClient that uses the test database session."""

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
