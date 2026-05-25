"""
OAuth2 Scopes — Fine-Grained Token Permissions
=================================================
Run: uvicorn main:app --reload

Login with scopes:
  - shubham / secret123 → can request any scope
  - alice / password456 → can request tasks:read, tasks:write, users:read

In Swagger UI (/docs):
  1. Click Authorize
  2. Enter credentials
  3. Select which scopes you want
  4. Try different endpoints — some will 403 if scope missing
"""

from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, status, Security
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm, SecurityScopes
from jose import jwt, JWTError
from passlib.context import CryptContext
from pydantic import BaseModel

# ============ CONFIG ============

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Define available scopes (shown in Swagger UI)
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="token",
    scopes={
        "users:read": "Read user profiles",
        "users:write": "Create and update users",
        "tasks:read": "Read tasks",
        "tasks:write": "Create and update tasks",
        "tasks:delete": "Delete tasks",
        "admin": "Full administrative access",
    },
)

# ============ MODELS ============

class User(BaseModel):
    username: str
    email: str
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str


# ============ ROLE → ALLOWED SCOPES ============

# What scopes each role is allowed to request
ROLE_SCOPES = {
    "admin": ["users:read", "users:write", "tasks:read", "tasks:write", "tasks:delete", "admin"],
    "user": ["users:read", "tasks:read", "tasks:write"],
}

# ============ FAKE DB ============

fake_users = {
    "shubham": {
        "username": "shubham",
        "email": "shubham@example.com",
        "hashed_password": pwd_context.hash("secret123"),
        "role": "admin",
    },
    "alice": {
        "username": "alice",
        "email": "alice@example.com",
        "hashed_password": pwd_context.hash("password456"),
        "role": "user",
    },
}

fake_tasks = [
    {"id": 1, "title": "Complete Phase 4", "owner": "shubham"},
    {"id": 2, "title": "Write tests", "owner": "alice"},
]

# ============ TOKEN FUNCTIONS ============

def create_access_token(username: str, scopes: list[str]) -> str:
    """Create JWT with scopes embedded."""
    payload = {
        "sub": username,
        "scopes": scopes,
        "exp": datetime.utcnow() + timedelta(minutes=30),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# ============ SCOPE-AWARE AUTH DEPENDENCY ============

def get_current_user(security_scopes: SecurityScopes, token: str = Depends(oauth2_scheme)) -> User:
    """
    Validates JWT AND checks that token has required scopes.
    `security_scopes` is automatically populated from Security(..., scopes=[...])
    """
    # Build authenticate header with required scopes
    if security_scopes.scopes:
        authenticate_value = f'Bearer scope="{security_scopes.scope_str}"'
    else:
        authenticate_value = "Bearer"

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": authenticate_value},
    )

    # Decode token
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_scopes = payload.get("scopes", [])
    except JWTError:
        raise credentials_exception

    # Check user exists
    user_data = fake_users.get(username)
    if not user_data:
        raise credentials_exception

    # Check required scopes are in token
    for scope in security_scopes.scopes:
        if scope not in token_scopes:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required scope: '{scope}'. Token has: {token_scopes}",
                headers={"WWW-Authenticate": authenticate_value},
            )

    return User(**{k: v for k, v in user_data.items() if k != "hashed_password"})


# ============ APP ============

app = FastAPI(title="OAuth2 Scopes Demo")


@app.post("/token", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Login with scopes.
    In Swagger: select which scopes you want when authorizing.
    Server validates your role allows those scopes.
    """
    user = fake_users.get(form_data.username)
    if not user or not pwd_context.verify(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Filter requested scopes — only allow what user's role permits
    allowed = ROLE_SCOPES.get(user["role"], [])
    granted_scopes = [s for s in form_data.scopes if s in allowed]

    # If no scopes requested, grant all allowed
    if not form_data.scopes:
        granted_scopes = allowed

    token = create_access_token(user["username"], granted_scopes)
    return Token(access_token=token, token_type="bearer")


# --- Endpoints with scope requirements ---

@app.get("/users/me")
def read_me(user: User = Security(get_current_user, scopes=["users:read"])):
    """Requires scope: users:read"""
    return user


@app.get("/users")
def list_users(user: User = Security(get_current_user, scopes=["users:read", "admin"])):
    """Requires BOTH scopes: users:read AND admin"""
    return [{"username": u["username"], "role": u["role"]} for u in fake_users.values()]


@app.get("/tasks")
def list_tasks(user: User = Security(get_current_user, scopes=["tasks:read"])):
    """Requires scope: tasks:read"""
    return {"user": user.username, "tasks": fake_tasks}


@app.post("/tasks")
def create_task(title: str, user: User = Security(get_current_user, scopes=["tasks:write"])):
    """Requires scope: tasks:write"""
    task = {"id": len(fake_tasks) + 1, "title": title, "owner": user.username}
    fake_tasks.append(task)
    return {"message": "Created", "task": task}


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, user: User = Security(get_current_user, scopes=["tasks:delete"])):
    """Requires scope: tasks:delete (only admin role has this)"""
    task = next((t for t in fake_tasks if t["id"] == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Not found")
    fake_tasks.remove(task)
    return {"message": f"Deleted task {task_id}"}


@app.get("/admin/dashboard")
def admin_dashboard(user: User = Security(get_current_user, scopes=["admin"])):
    """Requires scope: admin"""
    return {
        "admin": user.username,
        "stats": {"users": len(fake_users), "tasks": len(fake_tasks)},
    }


@app.get("/public")
def public():
    """No auth needed."""
    return {"message": "Public endpoint — no scopes required"}
