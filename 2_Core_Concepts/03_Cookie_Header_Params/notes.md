# Cookie & Header Parameters

Beyond path/query/body, FastAPI can read cookies and HTTP headers the same way — with type hints and validation.

## Header Parameters

```python
from fastapi import Header

@app.get("/items")
def get_items(user_agent: str = Header()):
    return {"User-Agent": user_agent}
```

FastAPI auto-converts header names:
- Python: `user_agent` (underscore)
- HTTP: `User-Agent` (hyphen)
- Conversion is automatic!

## Common Headers

```python
@app.get("/info")
def get_info(
    user_agent: str = Header(default=None),
    accept_language: str = Header(default=None),
    x_request_id: str = Header(default=None),   # Custom header: X-Request-Id
    authorization: str = Header(default=None),   # Bearer token
):
    return {
        "user_agent": user_agent,
        "language": accept_language,
        "request_id": x_request_id,
        "has_auth": authorization is not None,
    }
```

## Duplicate Headers (list)

```python
@app.get("/items")
def get_items(x_token: list[str] = Header()):
    # If client sends multiple X-Token headers, all are collected
    return {"tokens": x_token}
```

## Cookie Parameters

```python
from fastapi import Cookie

@app.get("/dashboard")
def dashboard(session_id: str = Cookie(default=None)):
    if not session_id:
        return {"error": "No session cookie found"}
    return {"session": session_id}
```

## Setting Cookies in Response

```python
from fastapi.responses import JSONResponse

@app.post("/login")
def login():
    response = JSONResponse(content={"message": "logged in"})
    response.set_cookie(
        key="session_id",
        value="abc123",
        httponly=True,   # JavaScript can't access (security)
        max_age=3600,    # 1 hour
        samesite="lax",  # CSRF protection
    )
    return response
```

## Using Response Parameter

```python
from fastapi import Response

@app.post("/login")
def login(response: Response):
    response.set_cookie(key="session_id", value="abc123", httponly=True)
    return {"message": "logged in"}
```

## Disable Auto Header Conversion

```python
# If header is literally "x_token" (not X-Token)
@app.get("/items")
def get_items(x_token: str = Header(convert_underscores=False)):
    ...
```

## Custom Response Headers

```python
@app.get("/items")
def get_items(response: Response):
    response.headers["X-Custom-Header"] = "my-value"
    response.headers["X-Request-Time"] = "0.5s"
    return {"items": []}
```

## Key Takeaways

- `Header()` reads HTTP headers — auto-converts `_` to `-`
- `Cookie()` reads cookies from the request
- Both support defaults, validation, and type hints
- Set cookies via `response.set_cookie()` — always use `httponly=True` for sessions
- Custom headers traditionally start with `X-` prefix
- Headers are case-insensitive in HTTP, but FastAPI handles it
