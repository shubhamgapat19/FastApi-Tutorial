# Rate Limiting & CORS

Protect your API from abuse and configure cross-origin access properly.

## Rate Limiting with slowapi

`slowapi` wraps the popular `limits` library for FastAPI.

### Install

```bash
pip install slowapi
```

### Basic Setup

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
```

### Rate Limit Syntax

```python
@app.get("/items/")
@limiter.limit("10/minute")      # 10 requests per minute per IP
def list_items(request: Request):
    ...

@app.post("/login")
@limiter.limit("5/minute")       # stricter for auth
def login(request: Request):
    ...
```

### Rate Limit Formats

| Format | Meaning |
|--------|---------|
| `"5/minute"` | 5 per minute |
| `"100/hour"` | 100 per hour |
| `"1000/day"` | 1000 per day |
| `"1/second"` | 1 per second |
| `"5/minute;100/hour"` | Combined: both must pass |

### Custom Key Function (by user, not IP)

```python
def get_user_id(request: Request) -> str:
    # Rate limit per authenticated user instead of IP
    token = request.headers.get("Authorization", "anonymous")
    return token

limiter = Limiter(key_func=get_user_id)
```

### Storage Backend (Redis for multi-worker)

```python
from slowapi import Limiter

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri="redis://localhost:6379"  # shared across workers
)
```

Without Redis: each worker has its own counter (bypassed with multiple workers).

## CORS Configuration

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://myapp.com",
        "https://www.myapp.com",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
```

### CORS Rules

| Setting | Dev | Production |
|---------|-----|------------|
| `allow_origins` | `["*"]` (any) | Explicit domains only |
| `allow_credentials` | True | True (for cookies/auth) |
| `allow_methods` | `["*"]` | Only what you need |
| `allow_headers` | `["*"]` | `Authorization`, `Content-Type` |

**NEVER use `allow_origins=["*"]` with `allow_credentials=True` in production** — it's a security hole.

## Trusted Hosts

```python
from starlette.middleware.trustedhost import TrustedHostMiddleware

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["myapi.com", "*.myapi.com"]
)
```

Prevents host header attacks.

## Key Points

- Rate limit auth endpoints more aggressively (brute force prevention)
- Use Redis backend for multi-worker deployments
- `Request` parameter is required in rate-limited endpoints
- CORS is per-origin — be explicit in production
- Combine rate limiting + CORS + trusted hosts for defense in depth
