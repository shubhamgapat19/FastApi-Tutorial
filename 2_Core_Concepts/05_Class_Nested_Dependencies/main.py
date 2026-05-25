"""
Class-Based & Nested Dependencies
====================================
Run: uvicorn main:app --reload
Docs: http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, Depends, Header, HTTPException, Query, status

app = FastAPI(title="Class & Nested Dependencies")


# ============ CLASS-BASED DEPENDENCY ============

class Pagination:
    """
    Class dependency for pagination.
    __init__ parameters become query params automatically.
    """

    def __init__(
        self,
        page: int = Query(ge=1, default=1, description="Page number"),
        per_page: int = Query(ge=1, le=100, default=10, description="Items per page"),
    ):
        self.page = page
        self.per_page = per_page
        self.skip = (page - 1) * per_page

    def paginate(self, items: list) -> dict:
        """Helper method to paginate any list."""
        paginated = items[self.skip: self.skip + self.per_page]
        return {
            "items": paginated,
            "page": self.page,
            "per_page": self.per_page,
            "total": len(items),
            "pages": -(-len(items) // self.per_page),  # ceil division
        }


class ItemFilter:
    """Filter dependency for items."""

    def __init__(
        self,
        category: str | None = None,
        min_price: float | None = Query(default=None, ge=0),
        max_price: float | None = Query(default=None, ge=0),
        in_stock: bool | None = None,
    ):
        self.category = category
        self.min_price = min_price
        self.max_price = max_price
        self.in_stock = in_stock

    def apply(self, items: list[dict]) -> list[dict]:
        """Apply all active filters."""
        result = items

        if self.category:
            result = [i for i in result if i["category"] == self.category]
        if self.min_price is not None:
            result = [i for i in result if i["price"] >= self.min_price]
        if self.max_price is not None:
            result = [i for i in result if i["price"] <= self.max_price]
        if self.in_stock is not None:
            result = [i for i in result if i["in_stock"] == self.in_stock]

        return result


# ============ FAKE DATA ============

fake_items = [
    {"id": 1, "name": "Laptop", "price": 55000, "category": "electronics", "in_stock": True},
    {"id": 2, "name": "Phone", "price": 25000, "category": "electronics", "in_stock": True},
    {"id": 3, "name": "Desk", "price": 8000, "category": "furniture", "in_stock": False},
    {"id": 4, "name": "Chair", "price": 12000, "category": "furniture", "in_stock": True},
    {"id": 5, "name": "Keyboard", "price": 2500, "category": "electronics", "in_stock": True},
    {"id": 6, "name": "Mouse", "price": 800, "category": "electronics", "in_stock": False},
    {"id": 7, "name": "Book", "price": 500, "category": "education", "in_stock": True},
    {"id": 8, "name": "Pen", "price": 50, "category": "stationery", "in_stock": True},
    {"id": 9, "name": "Notebook", "price": 200, "category": "stationery", "in_stock": True},
    {"id": 10, "name": "Monitor", "price": 18000, "category": "electronics", "in_stock": True},
    {"id": 11, "name": "Lamp", "price": 1500, "category": "furniture", "in_stock": True},
    {"id": 12, "name": "Tablet", "price": 35000, "category": "electronics", "in_stock": False},
]


# ============ USING CLASS DEPENDENCIES ============

@app.get("/")
def root():
    return {"message": "Class & Nested Dependencies Demo", "docs": "/docs"}


@app.get("/items")
def get_items(
    pagination: Pagination = Depends(),   # Depends() with no args — infers class
    filters: ItemFilter = Depends(),
):
    """
    Class dependencies with methods.

    Try:
      /items?page=1&per_page=5
      /items?category=electronics&min_price=10000
      /items?in_stock=true&max_price=5000
    """
    filtered = filters.apply(fake_items)
    return pagination.paginate(filtered)


# ============ SUB-DEPENDENCIES (CHAINED) ============

# Level 1: Database connection
class FakeDB:
    def __init__(self):
        self.users = {
            "token-shubham": {"id": 1, "username": "shubham", "role": "admin", "active": True},
            "token-alice": {"id": 2, "username": "alice", "role": "user", "active": True},
            "token-bob": {"id": 3, "username": "bob", "role": "user", "active": False},
        }

    def get_user_by_token(self, token: str) -> dict | None:
        return self.users.get(token)


def get_db():
    """Level 1 dependency — provides database."""
    db = FakeDB()
    yield db  # cleanup would go in finally block


# Level 2: Get current user (depends on DB)
def get_current_user(
    db: FakeDB = Depends(get_db),
    authorization: str = Header(),
):
    """
    Level 2 — depends on get_db.
    Extracts user from token using DB lookup.
    """
    token = authorization.replace("Bearer ", "")
    user = db.get_user_by_token(token)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    if not user["active"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated",
        )

    return user


# Level 3: Require admin role (depends on get_current_user)
def require_admin(user: dict = Depends(get_current_user)):
    """
    Level 3 — depends on get_current_user → which depends on get_db.
    Resolution chain: get_db → get_current_user → require_admin
    """
    if user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Admin required. Your role: {user['role']}",
        )
    return user


# ============ ENDPOINTS USING CHAINED DEPENDENCIES ============

@app.get("/profile")
def get_profile(user: dict = Depends(get_current_user)):
    """
    Requires authentication.
    Send: Authorization: Bearer token-shubham
    """
    return {"profile": user}


@app.get("/admin/dashboard")
def admin_dashboard(admin: dict = Depends(require_admin)):
    """
    Requires admin role.
    ✓ Authorization: Bearer token-shubham (admin)
    ✗ Authorization: Bearer token-alice (user → 403)
    """
    return {
        "message": f"Welcome admin {admin['username']}",
        "stats": {"users": 3, "items": 12, "revenue": 156000},
    }


# ============ DEPENDENCY CACHING DEMO ============

call_count = {"get_db": 0}


def get_db_counted():
    """Demonstrates that FastAPI caches dependencies per request."""
    call_count["get_db"] += 1
    print(f"[get_db_counted] Called! Total: {call_count['get_db']}")
    return {"connection": "active", "call_number": call_count["get_db"]}


def dep_a(db=Depends(get_db_counted)):
    """Uses get_db_counted."""
    return {"dep": "A", "db": db}


def dep_b(db=Depends(get_db_counted)):
    """Also uses get_db_counted — but it won't be called again (cached!)."""
    return {"dep": "B", "db": db}


@app.get("/caching-demo")
def caching_demo(a=Depends(dep_a), b=Depends(dep_b)):
    """
    Both dep_a and dep_b depend on get_db_counted.
    But get_db_counted is called ONLY ONCE per request (cached).
    Check terminal output to see.
    """
    return {
        "dep_a": a,
        "dep_b": b,
        "message": "get_db_counted was called only once! (check terminal)",
        "total_calls": call_count["get_db"],
    }


# ============ DEPENDENCY OVERRIDES EXAMPLE (for testing) ============

# In production code:
def get_settings():
    """Real settings dependency."""
    return {
        "app_name": "MyApp",
        "environment": "production",
        "debug": False,
    }


@app.get("/settings")
def read_settings(settings: dict = Depends(get_settings)):
    return settings


# --- How to override in tests (shown as comments) ---
# def fake_settings():
#     return {"app_name": "TestApp", "environment": "testing", "debug": True}
#
# app.dependency_overrides[get_settings] = fake_settings
# # Now /settings returns test config!
#
# # Clean up after tests:
# app.dependency_overrides.clear()
