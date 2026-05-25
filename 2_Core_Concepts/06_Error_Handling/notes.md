# Error Handling & Custom Exceptions

FastAPI has a structured way to handle errors. No more returning `{"error": "..."}` manually — raise exceptions and let FastAPI format the response.

## HTTPException (Built-in)

```python
from fastapi import HTTPException

@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in db:
        raise HTTPException(status_code=404, detail="Item not found")
    return db[item_id]
```

Response:
```json
{"detail": "Item not found"}
```

## HTTPException with Custom Headers

```python
raise HTTPException(
    status_code=401,
    detail="Invalid credentials",
    headers={"WWW-Authenticate": "Bearer"},
)
```

## Custom Exception Classes

```python
class ItemNotFoundError(Exception):
    def __init__(self, item_id: int):
        self.item_id = item_id

@app.exception_handler(ItemNotFoundError)
async def item_not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"error": "item_not_found", "item_id": exc.item_id},
    )
```

Now anywhere in the code: `raise ItemNotFoundError(item_id=42)` → proper 404 JSON.

## Override Default Validation Error (422)

```python
from fastapi.exceptions import RequestValidationError

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={
            "error": "validation_failed",
            "details": exc.errors(),  # Pydantic error list
        },
    )
```

## Override Default 500 Error

```python
@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"error": "internal_server_error", "message": "Something went wrong"},
    )
```

## Structured Error Response Pattern

```python
class ErrorResponse(BaseModel):
    error: str
    message: str
    details: dict | None = None

# Use in responses parameter for documentation
@app.get("/items/{item_id}", responses={
    404: {"model": ErrorResponse, "description": "Item not found"},
})
```

## Hierarchy of Error Handling

1. **Pydantic validation** → 422 (automatic)
2. **HTTPException** → whatever status I set
3. **Custom exception + handler** → custom format
4. **Unhandled exception** → 500 (or custom if overridden)

## Key Takeaways

- `raise HTTPException(status_code=404, detail="...")` for standard errors
- Custom exception classes + `@app.exception_handler()` for app-specific errors
- Override `RequestValidationError` handler to customize 422 format
- Always return consistent error format: `{"error": "code", "message": "human-readable"}`
- Document error responses with `responses={}` parameter for Swagger docs
- Never expose internal details (stack traces, DB errors) to clients
