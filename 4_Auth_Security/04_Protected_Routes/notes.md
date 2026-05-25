# Protected Routes with Depends

This is where it all comes together — using dependency injection to protect endpoints. Different levels of protection for different routes.

## The Core Pattern

```python
# 1. Define auth dependency
def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    # decode token, find user, return user or raise 401
    ...

# 2. Use in endpoint
@app.get("/protected")
def protected(user: User = Depends(get_current_user)):
    return {"message": f"Hello {user.username}"}
```

## Dependency Chaining

Build layers of protection by chaining dependencies:

```python
# Layer 1: Get user from token
def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    ...

# Layer 2: Must be active
def get_current_active_user(user: User = Depends(get_current_user)) -> User:
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Inactive user")
    return user

# Layer 3: Must be admin
def get_current_admin(user: User = Depends(get_current_active_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user
```

## Route-Level vs Router-Level Protection

```python
# Protect single endpoint
@app.get("/profile")
def profile(user: User = Depends(get_current_user)):
    ...

# Protect entire router (all endpoints in this router require auth)
router = APIRouter(dependencies=[Depends(get_current_active_user)])

@router.get("/tasks")
def list_tasks():  # Already protected by router dependency
    ...
```

## Optional Authentication

Sometimes I want to know WHO is logged in, but don't require login:

```python
def get_optional_user(token: str | None = Depends(oauth2_scheme_optional)) -> User | None:
    if token is None:
        return None
    try:
        return decode_and_get_user(token)
    except HTTPException:
        return None

@app.get("/feed")
def feed(user: User | None = Depends(get_optional_user)):
    if user:
        return {"feed": "personalized for " + user.username}
    return {"feed": "generic public feed"}
```

## Common Patterns

| Pattern | Use Case |
|---------|----------|
| `Depends(get_current_user)` | Must be logged in |
| `Depends(get_current_active_user)` | Logged in + account active |
| `Depends(get_current_admin)` | Must be admin |
| Router-level `dependencies=[]` | Protect all routes in router |
| Optional user | Personalize if logged in |

## Key Takeaways

- `Depends(get_current_user)` in endpoint = protected route
- Chain dependencies for layered access control
- Use router-level `dependencies` to protect groups of endpoints
- 401 = not authenticated (no/invalid token)
- 403 = authenticated but not authorized (wrong role/inactive)
- Keep auth logic in dependencies, keep routes thin
