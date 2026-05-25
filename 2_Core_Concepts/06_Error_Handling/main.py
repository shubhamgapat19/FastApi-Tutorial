"""
Error Handling & Custom Exceptions
=====================================
Run: uvicorn main:app --reload
Docs: http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field

app = FastAPI(title="Error Handling Demo")


# ============ CUSTOM EXCEPTION CLASSES ============

class ItemNotFoundError(Exception):
    """Raised when item doesn't exist in database."""

    def __init__(self, item_id: int):
        self.item_id = item_id


class InsufficientStockError(Exception):
    """Raised when trying to order more than available."""

    def __init__(self, item_id: int, requested: int, available: int):
        self.item_id = item_id
        self.requested = requested
        self.available = available


class PermissionDeniedError(Exception):
    """Raised when user doesn't have required permission."""

    def __init__(self, action: str, role: str):
        self.action = action
        self.role = role


# ============ EXCEPTION HANDLERS ============

@app.exception_handler(ItemNotFoundError)
async def item_not_found_handler(request: Request, exc: ItemNotFoundError):
    """Custom handler for ItemNotFoundError — returns structured 404."""
    return JSONResponse(
        status_code=404,
        content={
            "error": "item_not_found",
            "message": f"Item with id {exc.item_id} does not exist",
            "item_id": exc.item_id,
        },
    )


@app.exception_handler(InsufficientStockError)
async def insufficient_stock_handler(request: Request, exc: InsufficientStockError):
    """Custom handler for stock errors."""
    return JSONResponse(
        status_code=400,
        content={
            "error": "insufficient_stock",
            "message": f"Not enough stock for item {exc.item_id}",
            "details": {
                "item_id": exc.item_id,
                "requested": exc.requested,
                "available": exc.available,
            },
        },
    )


@app.exception_handler(PermissionDeniedError)
async def permission_denied_handler(request: Request, exc: PermissionDeniedError):
    """Custom handler for permission errors."""
    return JSONResponse(
        status_code=403,
        content={
            "error": "permission_denied",
            "message": f"Role '{exc.role}' cannot perform '{exc.action}'",
        },
    )


# Override default validation error format
@app.exception_handler(RequestValidationError)
async def custom_validation_handler(request: Request, exc: RequestValidationError):
    """
    Override FastAPI's default 422 response format.
    Makes validation errors more readable.
    """
    errors = []
    for error in exc.errors():
        errors.append({
            "field": " → ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
        })

    return JSONResponse(
        status_code=422,
        content={
            "error": "validation_failed",
            "message": "Request data is invalid",
            "details": errors,
        },
    )


# ============ FAKE DATABASE ============

fake_items_db = {
    1: {"id": 1, "name": "Laptop", "price": 55000, "stock": 5},
    2: {"id": 2, "name": "Phone", "price": 25000, "stock": 10},
    3: {"id": 3, "name": "Keyboard", "price": 2500, "stock": 0},
}


# ============ REQUEST MODELS ============

class OrderCreate(BaseModel):
    item_id: int
    quantity: int = Field(gt=0, le=100)


class ItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0)
    stock: int = Field(ge=0)


# ============ ENDPOINTS ============

@app.get("/")
def root():
    return {"message": "Error Handling Demo", "docs": "/docs"}


# --- HTTPException (standard) ---
@app.get("/items/{item_id}")
def get_item(item_id: int):
    """
    Basic HTTPException usage.
    Try: /items/1 (works), /items/99 (404)
    """
    if item_id not in fake_items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item {item_id} not found",
        )
    return fake_items_db[item_id]


# --- HTTPException with custom headers ---
@app.get("/protected")
def protected_route():
    """
    HTTPException with extra headers.
    The WWW-Authenticate header tells the client how to authenticate.
    """
    # Simulating missing/invalid auth
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required",
        headers={"WWW-Authenticate": "Bearer realm='api'"},
    )


# --- Custom exception (ItemNotFoundError) ---
@app.get("/items-v2/{item_id}")
def get_item_v2(item_id: int):
    """
    Uses custom exception class.
    The exception_handler formats the response.
    Try: /items-v2/99
    """
    if item_id not in fake_items_db:
        raise ItemNotFoundError(item_id=item_id)

    return fake_items_db[item_id]


# --- Custom exception (InsufficientStockError) ---
@app.post("/orders")
def create_order(order: OrderCreate):
    """
    Multiple error scenarios:
    - Item doesn't exist → ItemNotFoundError
    - Not enough stock → InsufficientStockError
    - Valid → order created
    
    Try: {"item_id": 3, "quantity": 5} (out of stock)
    """
    if order.item_id not in fake_items_db:
        raise ItemNotFoundError(item_id=order.item_id)

    item = fake_items_db[order.item_id]

    if item["stock"] < order.quantity:
        raise InsufficientStockError(
            item_id=order.item_id,
            requested=order.quantity,
            available=item["stock"],
        )

    # Process order
    item["stock"] -= order.quantity
    return {
        "message": "Order placed successfully",
        "item": item["name"],
        "quantity": order.quantity,
        "total": item["price"] * order.quantity,
        "remaining_stock": item["stock"],
    }


# --- Permission error ---
@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    """
    Simulates permission check.
    Always raises PermissionDeniedError (no real auth here).
    """
    # Simulate: current user is "viewer" role
    current_role = "viewer"
    raise PermissionDeniedError(action="delete_item", role=current_role)


# --- Validation error (triggered by invalid request body) ---
@app.post("/items")
def create_item(item: ItemCreate):
    """
    Send invalid data to trigger custom validation error format:
    {"name": "", "price": -10, "stock": -1}
    """
    new_id = max(fake_items_db.keys()) + 1
    new_item = {"id": new_id, **item.model_dump()}
    fake_items_db[new_id] = new_item
    return {"message": "Item created", "item": new_item}


# --- Multiple validation in one endpoint ---
@app.put("/items/{item_id}/price")
def update_price(item_id: int, new_price: float):
    """
    Multiple checks with different error types.
    Try: /items/99/price?new_price=100 (not found)
    Try: /items/1/price?new_price=-50 (validation fails in query)
    """
    if item_id not in fake_items_db:
        raise HTTPException(
            status_code=404,
            detail={"error": "not_found", "item_id": item_id},
        )

    if new_price <= 0:
        raise HTTPException(
            status_code=400,
            detail={"error": "invalid_price", "message": "Price must be positive"},
        )

    old_price = fake_items_db[item_id]["price"]
    fake_items_db[item_id]["price"] = new_price

    return {
        "message": "Price updated",
        "item_id": item_id,
        "old_price": old_price,
        "new_price": new_price,
    }


# --- Documented error responses (for Swagger) ---
@app.get(
    "/orders/{order_id}",
    responses={
        200: {"description": "Order found"},
        404: {
            "description": "Order not found",
            "content": {
                "application/json": {
                    "example": {"detail": "Order 123 not found"}
                }
            },
        },
    },
)
def get_order(order_id: int):
    """Documented error responses show up in Swagger UI."""
    # Simulate: no orders exist
    raise HTTPException(
        status_code=404,
        detail=f"Order {order_id} not found",
    )
