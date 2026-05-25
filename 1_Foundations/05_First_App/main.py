"""
My First FastAPI App
=====================
Run: uvicorn main:app --reload
Visit: http://127.0.0.1:8000
Docs: http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI

# Create FastAPI instance with metadata
app = FastAPI(
    title="My Learning API",
    description="Building my first API while learning FastAPI",
    version="1.0.0",
)


# ============ GET ENDPOINTS ============

@app.get("/")
def root():
    """Root endpoint - returns welcome message."""
    return {
        "message": "Hello World! My first FastAPI app is running!",
        "docs": "Visit /docs for interactive API documentation"
    }


@app.get("/about")
def about():
    """About this API."""
    return {
        "app": "FastAPI Learning Project",
        "author": "Shubham",
        "phase": "Phase 1 - Foundations"
    }


@app.get("/health")
def health_check():
    """Health check endpoint - useful in production."""
    return {"status": "healthy"}


# ============ DIFFERENT HTTP METHODS ============

# In-memory "database" (just a list for now)
items = [
    {"id": 1, "name": "Laptop", "price": 55000},
    {"id": 2, "name": "Phone", "price": 25000},
    {"id": 3, "name": "Headphones", "price": 3000},
]


@app.get("/items")
def get_items():
    """GET - Fetch all items."""
    return {"items": items, "total": len(items)}


@app.post("/items")
def create_item():
    """POST - Create a new item (hardcoded for now, will use request body later)."""
    new_item = {"id": len(items) + 1, "name": "New Item", "price": 999}
    items.append(new_item)
    return {"message": "Item created", "item": new_item}


@app.put("/items")
def update_item():
    """PUT - Update an item (placeholder)."""
    return {"message": "Item updated (placeholder)"}


@app.delete("/items")
def delete_item():
    """DELETE - Delete an item (placeholder)."""
    return {"message": "Item deleted (placeholder)"}


# ============ MULTIPLE RETURN TYPES ============

@app.get("/stats")
def get_stats():
    """Returning different data structures - all auto-converted to JSON."""
    return {
        "total_items": len(items),
        "prices": [item["price"] for item in items],
        "cheapest": min(items, key=lambda x: x["price"]),
        "most_expensive": max(items, key=lambda x: x["price"]),
    }
