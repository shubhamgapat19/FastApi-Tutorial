# Middleware

Middleware = code that runs BEFORE every request and AFTER every response. Think of it as a wrapper around all my endpoints.

## Request → Middleware → Endpoint → Middleware → Response

```
Client Request
    → Middleware 1 (before)
        → Middleware 2 (before)
            → Endpoint (handles request)
        ← Middleware 2 (after)
    ← Middleware 1 (after)
Client Response
```

## CORS Middleware (Most Common)

Cross-Origin Resource Sharing — allows frontends on different domains to call my API.

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://myapp.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Without CORS: browser blocks requests from `localhost:3000` to `localhost:8000`.

## Custom Middleware with @app.middleware

```python
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response
```

## Class-Based Middleware (BaseHTTPMiddleware)

```python
from starlette.middleware.base import BaseHTTPMiddleware

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        print(f"→ {request.method} {request.url.path}")
        response = await call_next(request)
        print(f"← {response.status_code}")
        return response

app.add_middleware(LoggingMiddleware)
```

## Pure ASGI Middleware (Best Performance)

```python
class TimingMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            start = time.time()
            await self.app(scope, receive, send)
            duration = time.time() - start
            print(f"Request took {duration:.3f}s")
        else:
            await self.app(scope, receive, send)

app.add_middleware(TimingMiddleware)
```

## Middleware Execution Order

```python
# Added LAST → runs FIRST (outermost)
app.add_middleware(CORSMiddleware, ...)     # Runs 1st
app.add_middleware(LoggingMiddleware)        # Runs 2nd
app.add_middleware(TimingMiddleware)         # Runs 3rd (closest to endpoint)
```

Middleware is added like a stack — last added = outermost = first to execute.

## Common Middleware Uses

| Middleware | Purpose |
|-----------|---------|
| CORS | Allow cross-origin requests |
| Timing | Measure request duration |
| Logging | Log all requests/responses |
| Auth | Check tokens before reaching endpoint |
| Rate Limiting | Throttle requests per IP |
| GZip | Compress responses |
| Trusted Host | Only allow specific hostnames |

## Built-in Middleware

```python
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["myapp.com", "*.myapp.com"])
```

## Key Takeaways

- Middleware wraps ALL requests — runs before and after every endpoint
- `call_next(request)` passes to the next middleware/endpoint
- CORS middleware is essential when frontend and API are on different origins
- Order matters: last `add_middleware()` runs first
- Use `@app.middleware("http")` for simple cases
- Use `BaseHTTPMiddleware` class for complex cases
- Don't do heavy work in middleware — it slows EVERY request
