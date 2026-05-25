"""
JWT Token Authentication
=========================
Run: uvicorn main:app --reload
pip install python-jose[cryptography] python-multipart

Login: POST /token (username=shubham, password=secret123)
Returns a real JWT. Use it in Authorization: Bearer <jwt>
"""

from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt, JWTError
from pydantic import BaseModel

# ============ CONFIG ============

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# ============ MODELS ============

class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None


class User(BaseModel):
    username: str
    email: str
    full_name: str | None = None
    is_active: bool = True


# ============ FAKE DB ============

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

# ============ AUTH SETUP ============

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# ============ TOKEN FUNCTIONS ============

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create a JWT with claims + expiry."""
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> TokenData:
    """Decode JWT and extract username."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str | None = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Token missing 'sub' claim")
        return TokenData(username=username)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


# ============ HELPERS ============

def fake_hash_password(password: str) -> str:
    return f"fakehashed_{password}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return fake_hash_password(plain_password) == hashed_password


def get_user(username: str) -> dict | None:
    return fake_users_db.get(username)


def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    """Decode JWT → get username → lookup user."""
    token_data = decode_access_token(token)
    user = get_user(token_data.username)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return User(**user)


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Chain dependency: must be active."""
    if not current_user.is_active:
        raise HTTPException(status_code=403, detail="Inactive user")
    return current_user


# ============ APP ============

app = FastAPI(title="JWT Auth Demo")


@app.post("/token", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Login endpoint — returns JWT access token.
    Try: username=shubham, password=secret123
    """
    user = get_user(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create JWT with username as subject
    access_token = create_access_token(
        data={"sub": user["username"]},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return Token(access_token=access_token, token_type="bearer")


@app.get("/me", response_model=User)
def read_me(current_user: User = Depends(get_current_active_user)):
    """Protected: returns current user info from JWT."""
    return current_user


@app.get("/me/token-info")
def token_info(token: str = Depends(oauth2_scheme)):
    """Decode and show raw JWT payload (for learning)."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return {
            "raw_payload": payload,
            "username": payload.get("sub"),
            "expires_at": datetime.fromtimestamp(payload.get("exp", 0)).isoformat(),
        }
    except JWTError as e:
        return {"error": str(e)}


@app.get("/public")
def public():
    return {"message": "No auth needed here"}
