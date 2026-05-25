"""
Path Parameters & Query Parameters
====================================
Run: uvicorn main:app --reload
Test: http://127.0.0.1:8000/docs
"""

from enum import Enum
from fastapi import FastAPI

app = FastAPI(title="Path & Query Params Demo")


# ============ FAKE DATABASE ============

fake_users_db = {
    1: {"id": 1, "name": "Shubham", "city": "Pune", "role": "developer"},
    2: {"id": 2, "name": "Alice", "city": "Mumbai", "role": "designer"},
    3: {"id": 3, "name": "Bob", "city": "Delhi", "role": "developer"},
    4: {"id": 4, "name": "Charlie", "city": "Pune", "role": "manager"},
    5: {"id": 5, "name": "Diana", "city": "Mumbai", "role": "developer"},
}

fake_items_db = [
    {"id": 1, "name": "Laptop", "price": 55000, "category": "electronics"},
    {"id": 2, "name": "Phone", "price": 25000, "category": "electronics"},
    {"id": 3, "name": "Book", "price": 500, "category": "education"},
    {"id": 4, "name": "Desk", "price": 8000, "category": "furniture"},
    {"id": 5, "name": "Chair", "price": 12000, "category": "furniture"},
    {"id": 6, "name": "Pen", "price": 50, "category": "stationery"},
    {"id": 7, "name": "Notebook", "price": 200, "category": "stationery"},
    {"id": 8, "name": "Keyboard", "price": 2500, "category": "electronics"},
]


# ============ PATH PARAMETERS ============

@app.get("/")
def root():
    return {"message": "Path & Query Parameters Demo", "docs": "/docs"}


# Simple path parameter
@app.get("/users/{user_id}")
def get_user(user_id: int):
    """Fetch a single user by ID (path parameter)."""
    if user_id in fake_users_db:
        return fake_users_db[user_id]
    return {"error": "User not found", "user_id": user_id}


# IMPORTANT: Fixed paths BEFORE dynamic paths
@app.get("/users/me")
def get_current_user():
    """This won't work if placed AFTER /users/{user_id} — order matters!"""
    return {"user": "This is the current logged-in user", "id": 1}


# Multiple path parameters
@app.get("/companies/{company_id}/departments/{dept_id}")
def get_department(company_id: int, dept_id: int):
    """Multiple path parameters in one URL."""
    return {
        "company_id": company_id,
        "department_id": dept_id,
        "name": f"Department {dept_id} of Company {company_id}"
    }


# ============ QUERY PARAMETERS ============

@app.get("/items")
def get_items(skip: int = 0, limit: int = 10):
    """
    Query parameters with defaults.
    
    Try:
      /items              → first 10 items
      /items?skip=2       → skip first 2
      /items?limit=3      → only 3 items
      /items?skip=2&limit=3
    """
    return {
        "items": fake_items_db[skip: skip + limit],
        "skip": skip,
        "limit": limit,
        "total": len(fake_items_db)
    }


# Required query parameter (no default value)
@app.get("/search")
def search_items(q: str, max_price: float | None = None):
    """
    Search with required query param.
    
    Try:
      /search?q=lap        → search for "lap"
      /search              → 422 error (q is required!)
      /search?q=e&max_price=5000
    """
    results = [
        item for item in fake_items_db
        if q.lower() in item["name"].lower()
    ]

    if max_price is not None:
        results = [item for item in results if item["price"] <= max_price]

    return {"query": q, "max_price": max_price, "results": results, "count": len(results)}


# Optional query parameter
@app.get("/filter-users")
def filter_users(city: str | None = None, role: str | None = None):
    """
    Filter users by optional query params.
    
    Try:
      /filter-users                    → all users
      /filter-users?city=Pune          → users in Pune
      /filter-users?role=developer     → all developers
      /filter-users?city=Mumbai&role=developer
    """
    results = list(fake_users_db.values())

    if city:
        results = [u for u in results if u["city"].lower() == city.lower()]
    if role:
        results = [u for u in results if u["role"].lower() == role.lower()]

    return {"filters": {"city": city, "role": role}, "users": results, "count": len(results)}


# ============ MIXING PATH + QUERY PARAMS ============

@app.get("/users/{user_id}/orders")
def get_user_orders(
    user_id: int,
    status: str | None = None,
    limit: int = 5
):
    """
    Path param (user_id) + Query params (status, limit).
    
    Try: /users/1/orders?status=delivered&limit=2
    """
    # Fake orders
    orders = [
        {"order_id": 101, "item": "Laptop", "status": "delivered"},
        {"order_id": 102, "item": "Phone", "status": "pending"},
        {"order_id": 103, "item": "Book", "status": "delivered"},
    ]

    if status:
        orders = [o for o in orders if o["status"] == status]

    return {
        "user_id": user_id,
        "status_filter": status,
        "orders": orders[:limit],
    }


# ============ ENUM PATH PARAMETER ============

class Category(str, Enum):
    electronics = "electronics"
    furniture = "furniture"
    stationery = "stationery"
    education = "education"


@app.get("/category/{category_name}")
def get_items_by_category(category_name: Category):
    """
    Enum restricts path parameter to fixed values.
    
    Try:
      /category/electronics  → works
      /category/furniture    → works
      /category/food         → 422 error (not a valid category)
    """
    results = [
        item for item in fake_items_db
        if item["category"] == category_name.value
    ]
    return {"category": category_name, "items": results, "count": len(results)}


# ============ BOOL QUERY PARAMETER ============

@app.get("/items-v2")
def get_items_v2(
    skip: int = 0,
    limit: int = 10,
    sort_by_price: bool = False,
    expensive_first: bool = False,
):
    """
    Boolean query params - FastAPI accepts: true/false, 1/0, yes/no, on/off
    
    Try:
      /items-v2?sort_by_price=true
      /items-v2?sort_by_price=1&expensive_first=yes
    """
    results = fake_items_db.copy()

    if sort_by_price:
        results = sorted(results, key=lambda x: x["price"], reverse=expensive_first)

    return {"items": results[skip: skip + limit], "sorted": sort_by_price}
