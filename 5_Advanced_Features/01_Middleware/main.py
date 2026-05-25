"""
Middleware Demo — CORS, Timing, Logging, Rate Limiting
========================================================
Run: uvicorn main:app --reload

Check response headers for X-Process-Time
Check terminal for request logs
"""

import time
from collections import defaultdict
from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

# ============ APP ============

app = FastAPI(title="Middleware Demo")


# ============ 1. CORS MIDDLEWARE ============
# Allows frontend on different port/domain to call this API

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",    # React dev server
        "http://localhost:5173",    # Vite dev server
        "https://myapp.com",       # Production frontend
    ],
    allow_credentials=True,
    allow_methods=["*"],            # Allow all HTTP methods
    allow_headers=["*"],            # Allow all headers
)


# ============ 2. GZIP MIDDLEWARE ============
# Compress responses larger than 500 bytes

app.add_middleware(GZipMiddleware, minimum_size=500)


# ============ 3. TIMING MIDDLEWARE (decorator style) ============

@app.middleware("http")
async def add_timing_header(request: Request, call_next):
    """Add X-Process-Time header to every response."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = f"{process_time:.4f}s"
    return response


# ============ 4. LOGGING MIDDLEWARE (class-based) ============

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log every request with method, path, status, and duration."""

    async def dispatch(self, request: Request, call_next):
        start = time.time()
        print(f"→ {request.method} {request.url.path}")

        response = await call_next(request)

        duration = time.time() - start
        print(f"← {response.status_code} ({duration:.3f}s)")

        return response


app.add_middleware(RequestLoggingMiddleware)


# ============ 5. RATE LIMITING MIDDLEWARE ============

class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Simple rate limiter: max 10 requests per minute per IP.
    In production, use Redis for distributed rate limiting.
    """

    def __init__(self, app, max_requests: int = 10, window_seconds: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: dict[str, list[float]] = defaultdict(list)

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()

        # Clean old entries
        self.requests[client_ip] = [
            t for t in self.requests[client_ip]
            if now - t < self.window_seconds
        ]

        # Check limit
        if len(self.requests[client_ip]) >= self.max_requests:
            return Response(
                content='{"detail": "Rate limit exceeded. Try again later."}',
                status_code=429,
                media_type="application/json",
            )

        # Record this request
        self.requests[client_ip].append(now)

        response = await call_next(request)
        # Add rate limit headers
        remaining = self.max_requests - len(self.requests[client_ip])
        response.headers["X-RateLimit-Limit"] = str(self.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response


app.add_middleware(RateLimitMiddleware, max_requests=10, window_seconds=60)


# ============ 6. CUSTOM HEADER MIDDLEWARE ============

@app.middleware("http")
async def add_custom_headers(request: Request, call_next):
    """Add security headers to every response."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Request-ID"] = f"req-{int(time.time() * 1000)}"
    return response


# ============ ENDPOINTS ============

@app.get("/")
def root():
    return {
        "message": "Middleware Demo",
        "check": "Look at response headers for X-Process-Time, X-RateLimit-*",
    }


@app.get("/items")
def list_items():
    """Normal endpoint — all middleware applies automatically."""
    return [
        {"id": 1, "name": "Laptop", "price": 55000},
        {"id": 2, "name": "Phone", "price": 25000},
        {"id": 3, "name": "Keyboard", "price": 2500},
    ]


@app.get("/slow")
async def slow_endpoint():
    """Simulates slow processing — check X-Process-Time header."""
    import asyncio
    await asyncio.sleep(2)
    return {"message": "This took 2 seconds — check X-Process-Time header"}


@app.get("/large")
def large_response():
    """Returns large data — GZip middleware compresses this."""
    return {"data": [{"id": i, "value": f"item_{i}" * 10} for i in range(100)]}
