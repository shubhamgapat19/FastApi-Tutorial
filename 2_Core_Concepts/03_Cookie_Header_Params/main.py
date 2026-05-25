"""
Cookie & Header Parameters
=============================
Run: uvicorn main:app --reload
Docs: http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, Header, Cookie, Response
from fastapi.responses import JSONResponse

app = FastAPI(title="Cookie & Header Parameters")


# ============ HEADER PARAMETERS ============

@app.get("/")
def root():
    return {"message": "Cookie & Header Params Demo", "docs": "/docs"}


@app.get("/headers/basic")
def read_basic_headers(
    user_agent: str = Header(default=None),
    accept: str = Header(default=None),
    host: str = Header(default=None),
):
    """
    Read common request headers.
    FastAPI auto-converts: user_agent → User-Agent (header name)
    """
    return {
        "user_agent": user_agent,
        "accept": accept,
        "host": host,
    }


@app.get("/headers/custom")
def read_custom_headers(
    x_request_id: str = Header(default=None),
    x_api_key: str = Header(default=None),
    x_client_version: str = Header(default=None),
):
    """
    Custom headers (prefixed with X-).
    Send: X-Request-Id, X-Api-Key, X-Client-Version
    """
    return {
        "request_id": x_request_id,
        "api_key": x_api_key,
        "client_version": x_client_version,
    }


@app.get("/headers/required")
def required_header(x_token: str = Header()):
    """
    Required header — no default means it MUST be provided.
    Without X-Token header → 422 validation error.
    """
    return {"token_received": x_token, "token_length": len(x_token)}


@app.get("/headers/duplicate")
def duplicate_headers(x_forwarded_for: list[str] = Header(default=[])):
    """
    Duplicate headers collected as a list.
    Useful for: X-Forwarded-For (proxy chains), multiple tokens, etc.
    """
    return {"forwarded_for": x_forwarded_for, "hop_count": len(x_forwarded_for)}


# ============ SIMULATED AUTH WITH HEADERS ============

@app.get("/protected")
def protected_route(authorization: str = Header(default=None)):
    """
    Simulated auth check via Authorization header.
    Send: Authorization: Bearer my-secret-token
    """
    if not authorization:
        return {"error": "Missing Authorization header", "status": "unauthorized"}

    # Check for Bearer token format
    if not authorization.startswith("Bearer "):
        return {"error": "Invalid format. Use: Bearer <token>"}

    token = authorization.replace("Bearer ", "")
    return {
        "message": "Access granted",
        "token_preview": f"{token[:4]}...{token[-4:]}" if len(token) > 8 else "***",
    }


# ============ COOKIE PARAMETERS ============

@app.get("/cookies/read")
def read_cookies(
    session_id: str = Cookie(default=None),
    theme: str = Cookie(default="light"),
    lang: str = Cookie(default="en"),
):
    """
    Read cookies from the request.
    Cookies are automatically parsed from the Cookie header.
    """
    return {
        "session_id": session_id,
        "theme": theme,
        "language": lang,
        "is_logged_in": session_id is not None,
    }


# ============ SETTING COOKIES ============

@app.post("/login")
def login(response: Response):
    """
    Set cookies using the Response parameter.
    After calling this, browser stores the cookies.
    """
    # Set session cookie
    response.set_cookie(
        key="session_id",
        value="sess_abc123xyz",
        httponly=True,     # Can't be read by JavaScript (security!)
        max_age=3600,      # Expires in 1 hour
        samesite="lax",    # CSRF protection
    )

    # Set preference cookies
    response.set_cookie(key="theme", value="dark", max_age=86400 * 30)  # 30 days
    response.set_cookie(key="lang", value="en", max_age=86400 * 30)

    return {"message": "Logged in! Cookies set.", "session": "sess_abc123xyz"}


@app.post("/logout")
def logout(response: Response):
    """Delete cookies by setting max_age=0."""
    response.delete_cookie("session_id")
    response.delete_cookie("theme")
    response.delete_cookie("lang")
    return {"message": "Logged out! Cookies cleared."}


# ============ COOKIES WITH JSONResponse ============

@app.post("/login-v2")
def login_v2():
    """Alternative: set cookies on JSONResponse directly."""
    content = {"message": "Logged in (v2)", "user": "shubham"}
    response = JSONResponse(content=content)

    response.set_cookie(
        key="session_id",
        value="sess_v2_token",
        httponly=True,
        secure=False,       # Set True in production (HTTPS only)
        samesite="lax",
        max_age=7200,       # 2 hours
    )

    return response


# ============ CUSTOM RESPONSE HEADERS ============

@app.get("/items")
def get_items(response: Response):
    """Set custom response headers."""
    items = [
        {"id": 1, "name": "Laptop"},
        {"id": 2, "name": "Phone"},
    ]

    # Add custom headers to response
    response.headers["X-Total-Count"] = str(len(items))
    response.headers["X-Page"] = "1"
    response.headers["X-Per-Page"] = "10"
    response.headers["X-Request-Time"] = "0.003s"

    return {"items": items}


# ============ COMBINING HEADERS + COOKIES + PATH/QUERY ============

@app.get("/dashboard/{section}")
def dashboard(
    section: str,                                # Path param
    page: int = 1,                               # Query param
    session_id: str = Cookie(default=None),      # Cookie
    x_client_version: str = Header(default=None), # Header
):
    """
    All parameter types in one endpoint:
    - Path: section
    - Query: page
    - Cookie: session_id
    - Header: X-Client-Version
    """
    if not session_id:
        return {"error": "Not logged in (no session cookie)"}

    return {
        "section": section,
        "page": page,
        "session": session_id[:10] + "...",
        "client_version": x_client_version,
        "message": f"Viewing {section} page {page}",
    }
