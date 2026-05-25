"""
OAuth2 Password Flow — Basic Demo
====================================
Run: uvicorn main:app --reload
pip install python-multipart

Login: POST /token with username=shubham, password=secret123
Then use the token to access /me
"""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

# ============ FAKE DATABASE ============

fake_users_db = {
    "shubham": {
        "username": "shubham",
        "full_name": "Shubham Gapat",
        "email": "shubham@example.com",
        "hashed_password": "fakehashed_secret123",
        "is_active": True,
    },
    "alice": {
        "username": "alice",
        "full_name": "Alice Smith",
        "email": "alice@example.com",
        "hashed_password": "fakehashed_password456",
        "is_active": True,
    },
}

# Fake token store (in real app, use JWT)
fake_tokens_db: dict[str, str] = {}


# ============ OAUTH2 SCHEME ============

# This tells FastAPI where the token endpoint is
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# ============ HELPERS ============

def fake_hash_password(password: str) -> str:
    """Fake password hasher (real one uses bcrypt — next lesson)."""
    return f"fakehashed_{password}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Fake verification."""
    return fake_hash_password(plain_password) == hashed_password


def get_user(username: str) -> dict | None:
    """Lookup user in fake DB."""
    return fake_users_db.get(username)


def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """
    Dependency: extract user from Bearer token.
    oauth2_scheme automatically reads Authorization header.
    """
    username = fake_tokens_db.get(token)
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = get_user(username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    if not user["is_active"]:
        raise HTTPException(status_code=403, detail="Inactive user")
    return user


# ============ APP ============

app = FastAPI(title="OAuth2 Password Flow Demo")


@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    OAuth2 token endpoint.
    Accepts: application/x-www-form-urlencoded (username + password)
    Returns: { access_token, token_type }
    """
    # 1. Find user
    user = get_user(form_data.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 2. Verify password
    if not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 3. Create a simple token (in real app, use JWT — next lesson)
    token = f"token-{user['username']}-abc123"
    fake_tokens_db[token] = user["username"]

    # 4. Return in standard OAuth2 format
    return {"access_token": token, "token_type": "bearer"}


@app.get("/me")
def read_current_user(current_user: dict = Depends(get_current_user)):
    """Protected endpoint — requires valid Bearer token."""
    return {
        "username": current_user["username"],
        "email": current_user["email"],
        "full_name": current_user["full_name"],
    }


@app.get("/me/items")
def read_my_items(current_user: dict = Depends(get_current_user)):
    """Another protected endpoint."""
    return [
        {"item": "Laptop", "owner": current_user["username"]},
        {"item": "Phone", "owner": current_user["username"]},
    ]


@app.get("/public")
def public_endpoint():
    """This endpoint is open — no auth needed."""
    return {"message": "This is public, no token needed"}
