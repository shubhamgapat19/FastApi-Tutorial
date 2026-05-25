"""
Dependency Injection Basics
=============================
Run: uvicorn main:app --reload
Docs: http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, Depends, Header, HTTPException, status

app = FastAPI(title="Dependency Injection Demo")


# ============ BASIC FUNCTION DEPENDENCY ============

def common_pagination(skip: int = 0, limit: int = 10):
    """
    Reusable pagination params.
    Any endpoint using Depends(common_pagination) gets skip & limit.
    """
    return {"skip": skip, "limit": limit}


# Fake data
fake_items = [{"id": i, "name": f"Item {i}", "price": i * 100} for i in range(1, 21)]
fake_users = [{"id": i, "name": f"User {i}"} for i in range(1, 11)]


@app.get("/")
def root():
    return {"message": "Dependency Injection Demo", "docs": "/docs"}


@app.get("/items")
def get_items(pagination: dict = Depends(common_pagination)):
    """Uses shared pagination dependency."""
    skip = pagination["skip"]
    limit = pagination["limit"]
    return {
        "items": fake_items[skip: skip + limit],
        "pagination": pagination,
        "total": len(fake_items),
    }


@app.get("/users")
def get_users(pagination: dict = Depends(common_pagination)):
    """Same pagination dependency reused — no duplicate code."""
    skip = pagination["skip"]
    limit = pagination["limit"]
    return {
        "users": fake_users[skip: skip + limit],
        "pagination": pagination,
        "total": len(fake_users),
    }


# ============ DEPENDENCY THAT VALIDATES / GUARDS ============

def verify_api_key(x_api_key: str = Header()):
    """
    Dependency that acts as a guard.
    If header is missing or wrong → 403 error.
    If valid → returns the key.
    """
    valid_keys = ["secret-key-123", "dev-key-456"]
    if x_api_key not in valid_keys:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key",
        )
    return x_api_key


@app.get("/protected-items")
def get_protected_items(
    api_key: str = Depends(verify_api_key),
    pagination: dict = Depends(common_pagination),
):
    """
    Multiple dependencies — both must pass.
    Requires: X-Api-Key header with valid key.
    """
    skip = pagination["skip"]
    limit = pagination["limit"]
    return {
        "message": "Access granted!",
        "api_key_used": api_key[:8] + "...",
        "items": fake_items[skip: skip + limit],
    }


# ============ DEPENDENCY THAT RETURNS DATA ============

def get_current_user(authorization: str = Header(default=None)):
    """
    Simulates extracting user from auth token.
    In real app: decode JWT, query DB for user.
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Simulate token → user mapping
    token = authorization.replace("Bearer ", "")
    fake_token_map = {
        "token-shubham": {"id": 1, "username": "shubham", "role": "admin"},
        "token-alice": {"id": 2, "username": "alice", "role": "user"},
    }

    user = fake_token_map.get(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )
    return user


@app.get("/me")
def read_current_user(user: dict = Depends(get_current_user)):
    """
    Protected endpoint — requires valid Bearer token.
    Try: Authorization: Bearer token-shubham
    """
    return {"current_user": user}


@app.get("/my-items")
def get_my_items(
    user: dict = Depends(get_current_user),
    pagination: dict = Depends(common_pagination),
):
    """Shows items owned by the current user."""
    # Simulate user-specific items
    user_items = [
        {"id": i, "name": f"{user['username']}'s Item {i}", "owner_id": user["id"]}
        for i in range(1, 6)
    ]
    skip = pagination["skip"]
    limit = pagination["limit"]
    return {
        "user": user["username"],
        "items": user_items[skip: skip + limit],
    }


# ============ DEPENDENCY WITH yield (cleanup) ============

class FakeDatabase:
    """Simulates a database connection."""

    def __init__(self):
        self.connected = True
        print("[DB] Connection opened")

    def query(self, table: str):
        return f"Results from {table}"

    def close(self):
        self.connected = False
        print("[DB] Connection closed")


def get_db():
    """
    Dependency with yield — setup/cleanup pattern.
    - Before yield: setup (open connection)
    - yield: gives the db to the endpoint
    - After yield: cleanup (close connection) — ALWAYS runs
    """
    db = FakeDatabase()
    try:
        yield db
    finally:
        db.close()  # Cleanup runs even if endpoint raises an error


@app.get("/db-items")
def get_db_items(db: FakeDatabase = Depends(get_db)):
    """
    Database dependency with automatic cleanup.
    Connection opens before endpoint, closes after.
    """
    result = db.query("items")
    return {"data": result, "db_connected": db.connected}


# ============ DEPENDENCY ON ANOTHER DEPENDENCY (chaining) ============

def get_admin_user(user: dict = Depends(get_current_user)):
    """
    Depends on get_current_user → which depends on auth header.
    Chain: Header → get_current_user → get_admin_user
    """
    if user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return user


@app.get("/admin/stats")
def admin_stats(admin: dict = Depends(get_admin_user)):
    """
    Only admins can access this.
    Try: Authorization: Bearer token-shubham (admin) ✓
    Try: Authorization: Bearer token-alice (user) ✗
    """
    return {
        "message": "Admin dashboard",
        "admin": admin["username"],
        "stats": {
            "total_users": 150,
            "total_items": 1200,
            "revenue": 5400000,
        }
    }
