"""
Protected Routes — Layered Access Control
============================================
Run: uvicorn main:app --reload
pip install python-jose[cryptography] passlib[bcrypt] python-multipart

Pre-seeded users:
  - shubham / secret123 (role: admin)
  - alice / password456 (role: user)
  - bob / bobpass789 (role: user, is_active: False)
"""

from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, status, APIRouter
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt, JWTError
from passlib.context import CryptContext
from pydantic import BaseModel

# ============ CONFIG ============

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# ============ MODELS ============

class User(BaseModel):
    username: str
    email: str
    role: str = "user"
    is_active: bool = True


class Token(BaseModel):
    access_token: str
    token_type: str


# ============ FAKE DB ============

fake_users: dict[str, dict] = {
    "shubham": {
        "username": "shubham",
        "email": "shubham@example.com",
        "hashed_password": pwd_context.hash("secret123"),
        "role": "admin",
        "is_active": True,
    },
    "alice": {
        "username": "alice",
        "email": "alice@example.com",
        "hashed_password": pwd_context.hash("password456"),
        "role": "user",
        "is_active": True,
    },
    "bob": {
        "username": "bob",
        "email": "bob@example.com",
        "hashed_password": pwd_context.hash("bobpass789"),
        "role": "user",
        "is_active": False,  # Deactivated account
    },
}


# ============ AUTH DEPENDENCIES (layered) ============

def create_token(username: str) -> str:
    expire = datetime.utcnow() + timedelta(minutes=30)
    return jwt.encode({"sub": username, "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)


# Layer 1: Get user from token (basic auth)
def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    """Decode JWT and return user. Raises 401 if invalid."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user_data = fake_users.get(username)
    if user_data is None:
        raise credentials_exception
    return User(**{k: v for k, v in user_data.items() if k != "hashed_password"})


# Layer 2: Must be active
def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Must be authenticated AND account active."""
    if not current_user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated")
    return current_user


# Layer 3: Must be admin
def get_current_admin(current_user: User = Depends(get_current_active_user)) -> User:
    """Must be active AND have admin role."""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return current_user


# ============ APP ============

app = FastAPI(title="Protected Routes Demo")


# --- Public ---
@app.get("/")
def root():
    return {"message": "Public endpoint", "docs": "/docs"}


@app.post("/token", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """Login — returns JWT."""
    user = fake_users.get(form_data.username)
    if not user or not pwd_context.verify(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    return Token(access_token=create_token(form_data.username), token_type="bearer")


# --- Protected: any logged-in user ---
@app.get("/me")
def read_me(user: User = Depends(get_current_user)):
    """Any authenticated user can access (even inactive)."""
    return {"username": user.username, "email": user.email, "role": user.role}


# --- Protected: active users only ---
@app.get("/dashboard")
def dashboard(user: User = Depends(get_current_active_user)):
    """Active users only. Bob (inactive) gets 403."""
    return {"message": f"Welcome to dashboard, {user.username}!", "role": user.role}


# --- Protected: admin only ---
@app.get("/admin/users")
def admin_list_users(admin: User = Depends(get_current_admin)):
    """Only admins see this. Alice gets 403."""
    return {
        "admin": admin.username,
        "all_users": [
            {"username": u["username"], "role": u["role"], "active": u["is_active"]}
            for u in fake_users.values()
        ],
    }


# ============ ROUTER-LEVEL PROTECTION ============

# All endpoints in this router require active user
tasks_router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
    dependencies=[Depends(get_current_active_user)],
)


@tasks_router.get("/")
def list_tasks():
    """Protected by router-level dependency."""
    return [{"id": 1, "title": "Learn FastAPI"}, {"id": 2, "title": "Build project"}]


@tasks_router.get("/{task_id}")
def get_task(task_id: int):
    """Also protected — no need to add Depends() here."""
    return {"id": task_id, "title": f"Task {task_id}"}


app.include_router(tasks_router)
