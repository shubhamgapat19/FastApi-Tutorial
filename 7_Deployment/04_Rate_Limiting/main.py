"""
Rate Limiting + CORS Demo
============================
Run: uvicorn main:app --reload
Test: hit /limited/ more than 5 times in a minute
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.middleware.trustedhost import TrustedHostMiddleware

# ============ RATE LIMITER SETUP ============

limiter = Limiter(key_func=get_remote_address)

# ============ APP ============

app = FastAPI(title="Rate Limiting Demo")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ============ CORS ============

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React dev
        "http://localhost:5173",  # Vite dev
        # In production: "https://myapp.com"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

# ============ TRUSTED HOSTS ============

# Uncomment for production:
# app.add_middleware(
#     TrustedHostMiddleware,
#     allowed_hosts=["myapi.com", "*.myapi.com", "localhost"]
# )

# ============ ENDPOINTS ============


@app.get("/")
def root():
    return {"message": "rate limiting demo"}


@app.get("/unlimited/")
def unlimited():
    """No rate limit — call as much as you want."""
    return {"message": "no limit here"}


@app.get("/limited/")
@limiter.limit("5/minute")
def limited(request: Request):
    """5 requests per minute per IP."""
    return {"message": "you have limited access"}


@app.post("/login/")
@limiter.limit("3/minute")
def login(request: Request):
    """Very strict — prevent brute force."""
    return {"message": "login attempt recorded"}


@app.get("/api/data/")
@limiter.limit("100/hour")
def api_data(request: Request):
    """Standard API rate limit."""
    return {"data": [1, 2, 3, 4, 5]}


@app.get("/combined/")
@limiter.limit("2/second;30/minute;500/hour")
def combined_limits(request: Request):
    """Multiple limits — all must pass."""
    return {"message": "passed all rate limits"}
