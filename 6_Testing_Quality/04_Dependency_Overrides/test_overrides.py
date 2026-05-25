"""
Tests demonstrating dependency overrides
==========================================
Run: pytest test_overrides.py -v
"""


class TestPublicRoutes:
    """No auth needed."""

    def test_public_endpoint(self, client):
        response = client.get("/public/")
        assert response.status_code == 200
        assert response.json()["message"] == "anyone can see this"


class TestProtectedRoutes:
    """Using auth-overridden clients."""

    def test_protected_without_auth(self, client):
        """No override for auth → should fail."""
        response = client.get("/protected/")
        assert response.status_code == 401

    def test_protected_as_user(self, user_client):
        """user_client fixture overrides auth."""
        response = user_client.get("/protected/")
        assert response.status_code == 200
        assert response.json()["message"] == "hello testuser"
        assert response.json()["role"] == "user"

    def test_protected_as_admin(self, admin_client):
        response = admin_client.get("/protected/")
        assert response.status_code == 200
        assert response.json()["message"] == "hello admin_user"


class TestRBAC:
    """Role-based access control testing."""

    def test_admin_route_as_admin(self, admin_client):
        response = admin_client.get("/admin/")
        assert response.status_code == 200
        assert response.json()["message"] == "welcome admin"

    def test_admin_route_as_user(self, user_client):
        """Normal user → 403 Forbidden."""
        response = user_client.get("/admin/")
        assert response.status_code == 403
        assert response.json()["detail"] == "Admins only"


class TestEmailService:
    """External service is faked — no real emails sent."""

    def test_send_email(self, user_client, fake_email):
        response = user_client.post("/send-email/?to=test@example.com&subject=Hi")
        assert response.status_code == 200
        assert response.json()["status"] == "sent"

        # Verify the fake captured the email
        assert len(fake_email.sent_emails) == 1
        assert fake_email.sent_emails[0]["to"] == "test@example.com"
        assert fake_email.sent_emails[0]["subject"] == "Hi"

    def test_send_email_captures_sender(self, admin_client, fake_email):
        admin_client.post("/send-email/?to=x@x.com")

        assert "admin_user" in fake_email.sent_emails[0]["body"]
