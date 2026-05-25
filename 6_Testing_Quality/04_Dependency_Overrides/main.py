"""
Dependency Overrides Demo — App with auth + external service
==============================================================
"""

from fastapi import Depends, FastAPI, HTTPException

# ============ FAKE EXTERNAL SERVICE (simulates email/payment) ============


class EmailService:
    """In production, this would call SendGrid/SES."""

    def send(self, to: str, subject: str, body: str) -> dict:
        # In reality: makes HTTP call to email provider
        raise RuntimeError("Should not call real email service in tests!")


def get_email_service() -> EmailService:
    return EmailService()


# ============ AUTH DEPENDENCY ============


def get_current_user(x_token: str | None = None) -> dict:
    """
    In production: validate JWT from header.
    Simplified here with X-Token header.
    """
    if x_token != "secret-token":
        raise HTTPException(status_code=401, detail="Invalid token")
    return {"id": 1, "username": "real_user", "role": "user"}


# ============ APP ============

app = FastAPI(title="Dependency Overrides Demo")


@app.get("/public/")
def public_endpoint():
    return {"message": "anyone can see this"}


@app.get("/protected/")
def protected_endpoint(user: dict = Depends(get_current_user)):
    return {"message": f"hello {user['username']}", "role": user["role"]}


@app.post("/send-email/")
def send_email(
    to: str,
    subject: str = "Hello",
    user: dict = Depends(get_current_user),
    email_service: EmailService = Depends(get_email_service),
):
    result = email_service.send(to=to, subject=subject, body=f"From {user['username']}")
    return {"status": "sent", "result": result}


@app.get("/admin/")
def admin_only(user: dict = Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admins only")
    return {"message": "welcome admin", "user": user["username"]}
