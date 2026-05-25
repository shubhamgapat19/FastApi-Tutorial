"""
Role-Based Access Control (RBAC)
==================================
Run: uvicorn main:app --reload

Users:
  - shubham / secret123  (role: admin)
  - priya / priya123     (role: manager)
  - rahul / rahul123     (role: user)
"""

from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, status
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
    role: str  # "admin", "manager", "user"
    is_active: bool = True


class Token(BaseModel):
    access_token: str
    token_type: str


# ============ PERMISSIONS MAP ============

ROLE_PERMISSIONS = {
    "admin": ["read", "write", "delete", "manage_users", "view_reports", "admin_settings"],
    "manager": ["read", "write", "delete", "view_reports"],
    "user": ["read", "write_own"],
}

# ============ FAKE DB ============

fake_users: dict[str, dict] = {
    "shubham": {
        "username": "shubham",
        "email": "shubham@example.com",
        "hashed_password": pwd_context.hash("secret123"),
        "role": "admin",
        "is_active": True,
    },
    "priya": {
        "username": "priya",
        "email": "priya@example.com",
        "hashed_password": pwd_context.hash("priya123"),
        "role": "manager",
        "is_active": True,
    },
    "rahul": {
        "username": "rahul",
        "email": "rahul@example.com",
        "hashed_password": pwd_context.hash("rahul123"),
        "role": "user",
        "is_active": True,
    },
}

# Fake tasks with owners
fake_tasks = [
    {"id": 1, "title": "Build API", "owner": "rahul"},
    {"id": 2, "title": "Review PR", "owner": "priya"},
    {"id": 3, "title": "Deploy app", "owner": "shubham"},
]

# ============ AUTH HELPERS ============

def create_token(username: str, role: str) -> str:
    expire = datetime.utcnow() + timedelta(minutes=30)
    return jwt.encode({"sub": username, "role": role, "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user_data = fake_users.get(username)
    if not user_data:
        raise HTTPException(status_code=401, detail="User not found")
    return User(**{k: v for k, v in user_data.items() if k != "hashed_password"})


def get_current_active_user(user: User = Depends(get_current_user)) -> User:
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Inactive account")
    return user


# ============ RBAC DEPENDENCIES ============

class RoleChecker:
    """
    Callable dependency — checks if user has one of the allowed roles.
    Usage: Depends(RoleChecker(["admin", "manager"]))
    """

    def __init__(self, allowed_roles: list[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, user: User = Depends(get_current_active_user)) -> User:
        if user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user.role}' not allowed. Required: {self.allowed_roles}",
            )
        return user


class PermissionChecker:
    """
    Callable dependency — checks if user's role includes a specific permission.
    More granular than role checking.
    """

    def __init__(self, required_permission: str):
        self.required_permission = required_permission

    def __call__(self, user: User = Depends(get_current_active_user)) -> User:
        user_permissions = ROLE_PERMISSIONS.get(user.role, [])
        if self.required_permission not in user_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{self.required_permission}' denied for role '{user.role}'",
            )
        return user


# Pre-built checkers
allow_admin = RoleChecker(["admin"])
allow_manager_or_admin = RoleChecker(["admin", "manager"])
allow_all_roles = RoleChecker(["admin", "manager", "user"])

can_delete = PermissionChecker("delete")
can_manage_users = PermissionChecker("manage_users")
can_view_reports = PermissionChecker("view_reports")


# ============ APP ============

app = FastAPI(title="RBAC Demo")


@app.post("/token", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = fake_users.get(form_data.username)
    if not user or not pwd_context.verify(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_token(user["username"], user["role"])
    return Token(access_token=token, token_type="bearer")


# --- Any authenticated user ---
@app.get("/me")
def read_me(user: User = Depends(get_current_active_user)):
    return user


# --- Any role (but must be logged in) ---
@app.get("/tasks")
def list_tasks(user: User = Depends(allow_all_roles)):
    """All users can see tasks."""
    return {"user": user.username, "role": user.role, "tasks": fake_tasks}


# --- Manager or Admin only ---
@app.post("/tasks")
def create_task(title: str, user: User = Depends(allow_manager_or_admin)):
    """Only managers and admins can create tasks."""
    new_task = {"id": len(fake_tasks) + 1, "title": title, "owner": user.username}
    fake_tasks.append(new_task)
    return {"message": "Task created", "task": new_task}


# --- Delete permission required ---
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, user: User = Depends(can_delete)):
    """Requires 'delete' permission (admin + manager have it)."""
    task = next((t for t in fake_tasks if t["id"] == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    fake_tasks.remove(task)
    return {"message": f"Task {task_id} deleted by {user.username}"}


# --- Admin only ---
@app.get("/admin/users")
def admin_list_users(admin: User = Depends(allow_admin)):
    """Only admin can list all users."""
    return [
        {"username": u["username"], "role": u["role"]}
        for u in fake_users.values()
    ]


@app.post("/admin/users/{username}/role")
def change_role(username: str, new_role: str, admin: User = Depends(can_manage_users)):
    """Only users with 'manage_users' permission (admin)."""
    if username not in fake_users:
        raise HTTPException(status_code=404, detail="User not found")
    if new_role not in ROLE_PERMISSIONS:
        raise HTTPException(status_code=400, detail=f"Invalid role. Choose: {list(ROLE_PERMISSIONS.keys())}")
    fake_users[username]["role"] = new_role
    return {"message": f"{username} role changed to {new_role}"}


# --- Reports (manager + admin) ---
@app.get("/reports")
def view_reports(user: User = Depends(can_view_reports)):
    """Requires 'view_reports' permission."""
    return {
        "report": "Monthly summary",
        "viewed_by": user.username,
        "total_tasks": len(fake_tasks),
        "users_count": len(fake_users),
    }


# --- Ownership check example ---
@app.get("/tasks/{task_id}/edit")
def edit_own_task(task_id: int, user: User = Depends(get_current_active_user)):
    """Users can only edit their own tasks. Admins can edit any."""
    task = next((t for t in fake_tasks if t["id"] == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if user.role != "admin" and task["owner"] != user.username:
        raise HTTPException(status_code=403, detail="You can only edit your own tasks")

    return {"message": f"Editing task {task_id}", "task": task, "editor": user.username}
