"""
Request Body with Pydantic Models
===================================
Run: uvicorn main:app --reload
Test: http://127.0.0.1:8000/docs (use "Try it out" to send POST requests)
"""

from datetime import datetime
from fastapi import FastAPI, Body
from pydantic import BaseModel, Field

app = FastAPI(title="Request Body Demo")


# ============ PYDANTIC MODELS ============

class ItemCreate(BaseModel):
    """Model for creating an item (what client sends)."""
    name: str = Field(min_length=1, max_length=100, examples=["Wireless Mouse"])
    price: float = Field(gt=0, examples=[599.0])
    description: str | None = Field(default=None, max_length=500)
    category: str = Field(default="general", examples=["electronics"])
    in_stock: bool = True


class ItemResponse(BaseModel):
    """Model for item response (what API returns)."""
    id: int
    name: str
    price: float
    description: str | None
    category: str
    in_stock: bool
    created_at: str


class ItemUpdate(BaseModel):
    """Model for updating an item (all fields optional)."""
    name: str | None = Field(default=None, min_length=1, max_length=100)
    price: float | None = Field(default=None, gt=0)
    description: str | None = None
    category: str | None = None
    in_stock: bool | None = None


class UserCreate(BaseModel):
    """User model for demonstrating multiple bodies."""
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(examples=["user@example.com"])
    full_name: str | None = None


# ============ FAKE DATABASE ============

items_db: list[dict] = [
    {
        "id": 1,
        "name": "Laptop",
        "price": 55000.0,
        "description": "Gaming laptop with RTX",
        "category": "electronics",
        "in_stock": True,
        "created_at": "2024-01-15T10:30:00"
    },
    {
        "id": 2,
        "name": "Standing Desk",
        "price": 12000.0,
        "description": "Adjustable height desk",
        "category": "furniture",
        "in_stock": True,
        "created_at": "2024-02-20T14:00:00"
    },
]


# ============ ENDPOINTS ============

@app.get("/")
def root():
    return {"message": "Request Body Demo - use /docs to test POST requests"}


@app.get("/items")
def get_all_items():
    """GET all items."""
    return {"items": items_db, "total": len(items_db)}


# --- BASIC REQUEST BODY ---

@app.post("/items", response_model=ItemResponse)
def create_item(item: ItemCreate):
    """
    Create a new item.
    
    Send JSON body:
    {
        "name": "Keyboard",
        "price": 2500.0,
        "description": "Mechanical keyboard",
        "category": "electronics"
    }
    """
    new_item = {
        "id": len(items_db) + 1,
        **item.model_dump(),
        "created_at": datetime.now().isoformat()
    }
    items_db.append(new_item)
    return new_item


# --- PATH + BODY + QUERY ---

@app.put("/items/{item_id}")
def update_item(
    item_id: int,                    # Path parameter
    item: ItemUpdate,                # Request body
    notify_subscribers: bool = False  # Query parameter
):
    """
    Update an item - demonstrates mixing path, body, and query params.
    
    FastAPI automatically knows:
    - item_id → from URL path
    - item → from JSON body (because it's a Pydantic model)
    - notify_subscribers → query param (simple type, not in path)
    """
    # Find the item
    for idx, existing in enumerate(items_db):
        if existing["id"] == item_id:
            # Only update fields that were provided (not None)
            update_data = item.model_dump(exclude_unset=True)
            items_db[idx].update(update_data)
            return {
                "message": "Item updated",
                "item": items_db[idx],
                "notified": notify_subscribers
            }

    return {"error": f"Item {item_id} not found"}


# --- MULTIPLE MODELS IN BODY ---

@app.post("/orders")
def create_order(item: ItemCreate, user: UserCreate):
    """
    Multiple Pydantic models = nested JSON body.
    
    Expected body:
    {
        "item": {"name": "Mouse", "price": 599},
        "user": {"username": "shubham", "email": "s@test.com"}
    }
    """
    return {
        "message": "Order created",
        "order": {
            "id": 1001,
            "item": item.model_dump(),
            "user": user.model_dump(),
            "ordered_at": datetime.now().isoformat()
        }
    }


# --- BODY WITH SINGULAR VALUES ---

@app.post("/items/{item_id}/rate")
def rate_item(
    item_id: int,
    rating: int = Body(ge=1, le=5, examples=[4]),
    review: str | None = Body(default=None, max_length=200)
):
    """
    Body() for singular values (not wrapped in a model).
    
    Body:
    {
        "rating": 4,
        "review": "Great product!"
    }
    """
    return {
        "item_id": item_id,
        "rating": rating,
        "review": review,
        "message": f"Rated item {item_id} with {rating}/5 stars"
    }


# --- NESTED MODELS IN BODY ---

class Address(BaseModel):
    street: str
    city: str
    state: str
    pincode: str = Field(pattern=r"^\d{6}$")


class OrderCreate(BaseModel):
    """Complex nested model."""
    items: list[ItemCreate]  # List of items
    shipping_address: Address  # Nested model
    notes: str | None = None
    express_delivery: bool = False


@app.post("/orders/bulk")
def create_bulk_order(order: OrderCreate):
    """
    Deeply nested request body.
    
    Body:
    {
        "items": [
            {"name": "Laptop", "price": 55000},
            {"name": "Mouse", "price": 599}
        ],
        "shipping_address": {
            "street": "MG Road",
            "city": "Pune",
            "state": "Maharashtra",
            "pincode": "411001"
        },
        "express_delivery": true
    }
    """
    total = sum(item.price for item in order.items)
    return {
        "message": "Bulk order placed",
        "total_items": len(order.items),
        "total_price": total,
        "shipping_to": order.shipping_address.city,
        "express": order.express_delivery
    }
