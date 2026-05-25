"""
Password Hashing with bcrypt
==============================
Run: uvicorn main:app --reload
pip install passlib[bcrypt] python-jose[cryptography] python-multipart

Register user → password is hashed with bcrypt
Login → password verified against hash → JWT returned
"""

from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt, JWTError
from passlib.context import CryptContext
from pydantic import BaseModel, Field

# ============ CONFIG ============

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# ============ PASSWORD HASHING ============

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a plain password with bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify plain password against stored hash."""
    return pwd_context.verify(plain_password, hashed_password)


# ============ MODELS ============

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str
    password: str = Field(min_length=6)


class UserResponse(BaseModel):
    username: str
    email: str
    message: str = "User created successfully"


class Token(BaseModel):
    access_token: str
    token_type: str


# ============ FAKE DB ============

# In-memory user store (simulates DB)
users_db: dict[str, dict] = {}

# ============ AUTH ============

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = users_db.get(username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


# ============ APP ============

app = FastAPI(title="Password Hashing Demo")


@app.post("/register", response_model=UserResponse)
def register(user_data: UserCreate):
    """
    Register a new user.
    Password is hashed with bcrypt before storing.
    """
    if user_data.username in users_db:
        raise HTTPException(status_code=409, detail="Username already exists")

    # Hash the password — NEVER store plain text!
    hashed = hash_password(user_data.password)

    users_db[user_data.username] = {
        "username": user_data.username,
        "email": user_data.email,
        "hashed_password": hashed,
    }

    return UserResponse(username=user_data.username, email=user_data.email)


@app.post("/token", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Login — verify password against bcrypt hash.
    Same error for wrong username OR wrong password (prevents enumeration).
    """
    user = users_db.get(form_data.username)

    # Same error message whether user doesn't exist OR password is wrong
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(
        data={"sub": user["username"]},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return Token(access_token=token, token_type="bearer")


@app.get("/me")
def read_me(current_user: dict = Depends(get_current_user)):
    """Protected endpoint."""
    return {
        "username": current_user["username"],
        "email": current_user["email"],
    }


@app.get("/demo-hash")
def demo_hash(password: str = "hello123"):
    """
    Demo: hash the same password twice — different result each time!
    This proves bcrypt uses random salts.
    """
    hash1 = hash_password(password)
    hash2 = hash_password(password)
    return {
        "password": password,
        "hash_1": hash1,
        "hash_2": hash2,
        "same_hash": hash1 == hash2,  # Always False!
        "verify_1": verify_password(password, hash1),  # True
        "verify_2": verify_password(password, hash2),  # True
    }
