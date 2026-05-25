# Path Parameters & Query Parameters

FastAPI uses Python function parameters + type hints to automatically handle URL parameters. No manual parsing needed.

## Path Parameters

Part of the URL path itself — used to identify a specific resource.

```python
@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {"user_id": user_id}
```

- URL: `/users/42` → `user_id = 42`
- URL: `/users/abc` → 422 Validation Error (not an int!)

### Multiple Path Parameters

```python
@app.get("/companies/{company_id}/employees/{emp_id}")
def get_employee(company_id: int, emp_id: int):
    return {"company": company_id, "employee": emp_id}
```

### Order Matters!

```python
@app.get("/users/me")      # ← This MUST come first
def get_current_user():
    return {"user": "current user"}

@app.get("/users/{user_id}")  # ← This catches everything else
def get_user(user_id: int):
    return {"user_id": user_id}
```

If I put `{user_id}` first, `/users/me` would try to convert "me" to int → error.

## Query Parameters

Come after `?` in the URL — used for filtering, pagination, optional params.

```python
@app.get("/items")
def get_items(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}
```

- URL: `/items` → skip=0, limit=10 (defaults)
- URL: `/items?skip=20&limit=5` → skip=20, limit=5

### Required vs Optional Query Params

```python
@app.get("/search")
def search(
    q: str,                    # Required (no default)
    page: int = 1,             # Optional (has default)
    category: str | None = None # Optional (can be None)
):
    return {"query": q, "page": page, "category": category}
```

- `/search` → 422 Error (q is required!)
- `/search?q=python` → Works ✓
- `/search?q=python&page=2&category=books` → Works ✓

## Mixing Path + Query Parameters

```python
@app.get("/users/{user_id}/orders")
def get_user_orders(
    user_id: int,              # Path parameter
    status: str | None = None, # Query parameter
    limit: int = 10            # Query parameter
):
    return {
        "user_id": user_id,
        "status_filter": status,
        "limit": limit
    }
```

URL: `/users/5/orders?status=delivered&limit=3`

**Rule:** FastAPI knows the difference automatically:
- If it's in the path `{user_id}` → path parameter
- If it's NOT in the path → query parameter

## Enum for Fixed Choices

```python
from enum import Enum

class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"

@app.get("/items")
def get_items(sort: SortOrder = SortOrder.asc):
    return {"sort_order": sort}
```

Only `?sort=asc` or `?sort=desc` will work. Anything else → validation error.

## Key Takeaways

- Path params = `{param}` in URL path → identifies resources
- Query params = `?key=value` → filtering, pagination, optional stuff
- Type hints do the heavy lifting — validation is automatic
- Default values make params optional
- No default = required parameter
- Order of fixed paths matters (put specific before dynamic)
- Enums restrict values to a fixed set
