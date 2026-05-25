# Dependency Injection

Dependency Injection (DI) is FastAPI's **superpower**. It lets me declare "this endpoint needs X" and FastAPI provides it automatically. No manual wiring.

## The Concept

Instead of every endpoint doing its own setup:
```python
# BAD — repeated in every endpoint
@app.get("/items")
def get_items():
    db = connect_to_database()  # repeated everywhere
    user = verify_token(...)    # repeated everywhere
    ...
```

I declare dependencies once and FastAPI injects them:
```python
# GOOD — declare once, inject everywhere
@app.get("/items")
def get_items(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    ...
```

## Basic Depends()

```python
from fastapi import Depends

def common_params(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}

@app.get("/items")
def get_items(params: dict = Depends(common_params)):
    return params

@app.get("/users")
def get_users(params: dict = Depends(common_params)):
    return params
```

Both endpoints now accept `?skip=&limit=` without duplicating code.

## How It Works Under the Hood

1. FastAPI sees `Depends(some_function)`
2. Calls `some_function` with the request's parameters
3. Returns the result to my endpoint function
4. If the dependency has its own `Depends()` — resolves those first (recursive!)

## Common Use Cases

| Use Case | Dependency Function |
|----------|-------------------|
| Database session | `get_db()` → yields DB session |
| Auth/current user | `get_current_user()` → returns User |
| Pagination | `pagination_params()` → skip, limit |
| Rate limiting | `check_rate_limit()` → raises or passes |
| Feature flags | `get_feature_flags()` → config dict |

## Dependency with yield (cleanup)

```python
def get_db():
    db = SessionLocal()
    try:
        yield db      # ← gives db to the endpoint
    finally:
        db.close()    # ← runs AFTER endpoint returns (cleanup)
```

## Dependency at Router/App Level

```python
# Applied to ALL routes in this router
router = APIRouter(dependencies=[Depends(verify_api_key)])

# Applied to ALL routes in the app
app = FastAPI(dependencies=[Depends(log_request)])
```

## Key Takeaways

- `Depends()` declares "this endpoint needs something"
- Dependency functions are regular Python functions
- They can have their own parameters (FastAPI resolves them too)
- `yield` in a dependency = setup/cleanup pattern (like DB sessions)
- Dependencies can be nested (dependency calling another dependency)
- App/Router-level dependencies apply to all endpoints automatically
- Testing becomes easy: override any dependency with `app.dependency_overrides`
