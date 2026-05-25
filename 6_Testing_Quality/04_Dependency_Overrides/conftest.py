"""
conftest.py — Fixtures with dependency overrides
==================================================
"""

import pytest
from fastapi.testclient import TestClient

from main import app, get_current_user, get_email_service, EmailService


# ============ FAKE EMAIL SERVICE ============


class FakeEmailService:
    """Records emails instead of sending them."""

    def __init__(self):
        self.sent_emails: list[dict] = []

    def send(self, to: str, subject: str, body: str) -> dict:
        email = {"to": to, "subject": subject, "body": body}
        self.sent_emails.append(email)
        return email


# ============ FIXTURES ============


@pytest.fixture
def fake_email():
    """Provides access to the fake email service for assertions."""
    return FakeEmailService()


@pytest.fixture
def client(fake_email):
    """Basic client — no auth override (tests public routes)."""
    app.dependency_overrides[get_email_service] = lambda: fake_email
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def user_client(fake_email):
    """Client authenticated as a normal user."""

    def override_user():
        return {"id": 2, "username": "testuser", "role": "user"}

    app.dependency_overrides[get_current_user] = override_user
    app.dependency_overrides[get_email_service] = lambda: fake_email
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def admin_client(fake_email):
    """Client authenticated as an admin."""

    def override_admin():
        return {"id": 1, "username": "admin_user", "role": "admin"}

    app.dependency_overrides[get_current_user] = override_admin
    app.dependency_overrides[get_email_service] = lambda: fake_email
    yield TestClient(app)
    app.dependency_overrides.clear()
