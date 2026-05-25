# OAuth2 Password Flow

OAuth2 "Password Flow" (also called Resource Owner Password Credentials) is the standard way to do username/password login in APIs. FastAPI has built-in support.

## How It Works

```
Client sends: POST /token  (username + password in form data)
Server validates credentials
Server returns: { "access_token": "...", "token_type": "bearer" }
Client sends token in: Authorization: Bearer <token>
```

## FastAPI's Built-in OAuth2 Scheme

```python
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

# This tells FastAPI: "tokens come from /token endpoint"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
```

- `OAuth2PasswordBearer` → extracts token from `Authorization: Bearer xxx` header
- `OAuth2PasswordRequestForm` → parses login form (username + password fields)

## The Token Endpoint

```python
@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # 1. Find user
    user = get_user(form_data.username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # 2. Verify password
    if not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # 3. Create token
    token = create_access_token(data={"sub": user.username})

    # 4. Return in OAuth2 format
    return {"access_token": token, "token_type": "bearer"}
```

## Getting Current User from Token

```python
def get_current_user(token: str = Depends(oauth2_scheme)):
    """Extract user from Bearer token."""
    payload = decode_token(token)
    username = payload.get("sub")
    user = get_user(username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user

@app.get("/me")
def read_me(current_user: User = Depends(get_current_user)):
    return current_user
```

## Why Form Data (Not JSON)?

OAuth2 spec requires login data as `application/x-www-form-urlencoded` form fields. That's why we use `OAuth2PasswordRequestForm` instead of a JSON body. Need `python-multipart` installed.

## The Flow in Swagger UI

1. Click "Authorize" button in `/docs`
2. Enter username + password
3. Swagger sends POST to `/token`
4. Gets back access_token
5. Automatically adds `Authorization: Bearer <token>` to subsequent requests

## Key Takeaways

- OAuth2 Password Flow = POST credentials, get token back
- `OAuth2PasswordBearer(tokenUrl="token")` declares the scheme
- `OAuth2PasswordRequestForm` parses the login form
- Return `{"access_token": "...", "token_type": "bearer"}` format
- Protected endpoints use `Depends(get_current_user)`
- Swagger UI has built-in authorize button that works with this
