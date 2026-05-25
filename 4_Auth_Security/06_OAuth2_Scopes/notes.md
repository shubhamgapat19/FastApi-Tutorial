# OAuth2 Scopes

Scopes are fine-grained permissions embedded in the token itself. Instead of checking roles on the server, the TOKEN declares what it's allowed to do.

## How Scopes Work

```
Login request: "I want access to read tasks and write tasks"
Server: "Here's a token with scopes: tasks:read, tasks:write"
Endpoint: "This requires scope tasks:write — let me check the token... ✓"
```

## FastAPI's Built-in Scope Support

```python
from fastapi.security import OAuth2PasswordBearer, SecurityScopes

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="token",
    scopes={
        "users:read": "Read user information",
        "users:write": "Create/update users",
        "tasks:read": "Read tasks",
        "tasks:write": "Create/update tasks",
        "admin": "Full admin access",
    },
)
```

## Requesting Scopes at Login

```python
@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # form_data.scopes = ["tasks:read", "tasks:write"]
    # Validate user can have these scopes based on role
    token = create_token(user.username, scopes=form_data.scopes)
    return {"access_token": token, "token_type": "bearer"}
```

## Encoding Scopes in JWT

```python
def create_token(username: str, scopes: list[str]) -> str:
    payload = {
        "sub": username,
        "scopes": scopes,
        "exp": datetime.utcnow() + timedelta(minutes=30),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
```

## Checking Scopes on Endpoints

```python
from fastapi import Security

@app.get("/tasks")
def list_tasks(user: User = Security(get_current_user, scopes=["tasks:read"])):
    return tasks

@app.post("/tasks")
def create_task(user: User = Security(get_current_user, scopes=["tasks:write"])):
    return {"created": True}
```

## The get_current_user with Scope Validation

```python
from fastapi.security import SecurityScopes

def get_current_user(security_scopes: SecurityScopes, token: str = Depends(oauth2_scheme)):
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    token_scopes = payload.get("scopes", [])

    # Check all required scopes are in token
    for scope in security_scopes.scopes:
        if scope not in token_scopes:
            raise HTTPException(
                status_code=403,
                detail=f"Missing scope: {scope}",
                headers={"WWW-Authenticate": f'Bearer scope="{security_scopes.scope_str}"'},
            )
    ...
```

## Scopes vs Roles

| Feature | Roles | Scopes |
|---------|-------|--------|
| Where checked | Server-side (DB lookup) | Token itself |
| Granularity | Coarse (admin/user) | Fine (tasks:read) |
| Flexibility | Fixed per user | Different per login session |
| Use case | Internal apps | APIs with third-party clients |
| OAuth2 standard | No | Yes |

## Key Takeaways

- Scopes = permissions inside the token
- `Security(dependency, scopes=["scope"])` instead of `Depends()`
- `SecurityScopes` parameter gives access to required scopes
- Client requests scopes at login time
- Server validates client is allowed those scopes
- Standard for APIs that have third-party integrations
- More granular than roles — one user can get different scopes in different sessions
