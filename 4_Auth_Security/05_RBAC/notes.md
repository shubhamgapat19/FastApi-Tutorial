# Role-Based Access Control (RBAC)

RBAC = assign roles to users, then check roles before allowing actions. Instead of checking individual users, I check what ROLE they have.

## The Concept

```
User → has Role → Role has Permissions → Check permission on endpoint
```

Examples:
- `admin` → can do everything
- `manager` → can create/edit tasks, manage team
- `user` → can only view and edit own tasks

## Simple RBAC (role field on user)

```python
class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str
    role: str = "user"  # "user", "manager", "admin"
```

## Role Checker Dependency

```python
class RoleChecker:
    def __init__(self, allowed_roles: list[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, user: User = Depends(get_current_active_user)):
        if user.role not in self.allowed_roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user

# Create reusable checkers
allow_admin = RoleChecker(["admin"])
allow_manager = RoleChecker(["admin", "manager"])
allow_any = RoleChecker(["admin", "manager", "user"])
```

## Usage

```python
@app.get("/admin/settings")
def admin_settings(user: User = Depends(allow_admin)):
    return {"settings": "..."}

@app.post("/tasks")
def create_task(user: User = Depends(allow_manager)):
    return {"created": True}
```

## Permission-Based (More Granular)

```python
ROLE_PERMISSIONS = {
    "admin": ["read", "write", "delete", "manage_users"],
    "manager": ["read", "write", "delete"],
    "user": ["read", "write_own"],
}

class PermissionChecker:
    def __init__(self, required_permission: str):
        self.required_permission = required_permission

    def __call__(self, user: User = Depends(get_current_active_user)):
        user_permissions = ROLE_PERMISSIONS.get(user.role, [])
        if self.required_permission not in user_permissions:
            raise HTTPException(status_code=403, detail="Permission denied")
        return user

can_delete = PermissionChecker("delete")
can_manage_users = PermissionChecker("manage_users")
```

## Resource Ownership Check

```python
def get_own_task(task_id: int, user: User = Depends(get_current_active_user), session: Session = Depends(get_session)):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Not found")
    # Admin can access any, others only their own
    if user.role != "admin" and task.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Not your task")
    return task
```

## Key Takeaways

- RBAC = roles on users, check roles on endpoints
- Use callable class (`__call__`) for configurable role checkers
- Permission-based is more granular than role-based
- Always check resource ownership for non-admin users
- 403 Forbidden = authenticated but not authorized
- Admin role typically bypasses all checks
- Store role in JWT claims for stateless checks
