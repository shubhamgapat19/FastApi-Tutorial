# Class-Based & Nested Dependencies

Taking dependency injection further with classes, sub-dependencies, and dependency overrides for testing.

## Class as Dependency

Instead of functions, I can use classes. The `__init__` becomes the dependency logic:

```python
class Pagination:
    def __init__(self, skip: int = 0, limit: int = 10):
        self.skip = skip
        self.limit = limit

@app.get("/items")
def get_items(pagination: Pagination = Depends()):
    # pagination.skip, pagination.limit
    ...
```

When using a class, `Depends()` with no argument works — FastAPI infers the class.

## Why Classes Over Functions?

- Hold state and methods together
- Better IDE autocomplete (typed attributes)
- Cleaner when dependency has multiple outputs
- More natural for complex dependencies (DB repos, services)

## Sub-Dependencies (Nested)

Dependencies can depend on other dependencies:

```python
def get_db():
    yield db_session

def get_current_user(db = Depends(get_db), token = Depends(oauth2_scheme)):
    user = db.query(User).filter(...)
    return user

def get_admin_user(user = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(403)
    return user

@app.get("/admin")
def admin_panel(admin = Depends(get_admin_user)):
    # Resolution chain: get_db → get_current_user → get_admin_user
    ...
```

## Dependency Caching

If the same dependency is used multiple times in one request, FastAPI calls it only once and reuses the result:

```python
@app.get("/items")
def get_items(
    user = Depends(get_current_user),    # calls get_db inside
    db = Depends(get_db),                # same get_db — NOT called again!
):
    ...
```

To disable caching (call every time): `Depends(get_db, use_cache=False)`

## Dependency Overrides (Testing)

```python
# In tests:
def override_get_db():
    return fake_test_db

app.dependency_overrides[get_db] = override_get_db
```

This is the killer feature for testing — replace real DB with fake, real auth with mock.

## Router-Level Dependencies

```python
from fastapi import APIRouter

# All endpoints in this router require API key
admin_router = APIRouter(
    prefix="/admin",
    dependencies=[Depends(verify_admin)],
)

@admin_router.get("/users")
def list_users():  # verify_admin runs automatically
    ...
```

## Key Takeaways

- Classes with `__init__` work as dependencies — `Depends()` with no args
- Sub-dependencies create a resolution chain (like middleware but per-endpoint)
- FastAPI caches dependency results per-request (same dep = called once)
- `dependency_overrides` makes testing trivial — swap real for fake
- Router-level `dependencies=[]` applies to all routes in that router
- App-level `dependencies=[]` applies globally
