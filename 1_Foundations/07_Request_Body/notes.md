# Request Body with Pydantic Models

When a client sends data to my API (POST, PUT, PATCH), it comes as a **request body** (usually JSON). FastAPI + Pydantic validate and parse it automatically.

## How It Works

```python
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    price: float
    quantity: int = 0

@app.post("/items")
def create_item(item: Item):  # ← Pydantic model = request body
    return {"created": item}
```

FastAPI sees `Item` (a Pydantic model) as parameter → reads JSON body → validates → gives me a typed object.

## Request Body JSON Example

```json
POST /items
Content-Type: application/json

{
    "name": "Keyboard",
    "price": 2500.0,
    "quantity": 10
}
```

## Mixing Body + Path + Query

```python
@app.put("/items/{item_id}")
def update_item(
    item_id: int,            # ← Path parameter
    item: Item,              # ← Request body
    notify: bool = False     # ← Query parameter
):
    return {"item_id": item_id, "item": item, "notify": notify}
```

**FastAPI knows automatically:**
- `item_id` is in path `{item_id}` → path param
- `item` is a Pydantic model → request body
- `notify` is a simple type not in path → query param

## Multiple Models in Body

```python
class Item(BaseModel):
    name: str
    price: float

class User(BaseModel):
    username: str
    email: str

@app.post("/orders")
def create_order(item: Item, user: User):
    return {"item": item, "user": user}
```

Expected JSON body:
```json
{
    "item": {"name": "Laptop", "price": 55000},
    "user": {"username": "shubham", "email": "s@test.com"}
}
```

## Field() for Extra Validation in Body

```python
from pydantic import BaseModel, Field

class Item(BaseModel):
    name: str = Field(min_length=1, max_length=100, examples=["Laptop"])
    price: float = Field(gt=0, description="Must be greater than zero")
    description: str | None = Field(default=None, max_length=500)
```

## Body() for Singular Values

```python
from fastapi import Body

@app.put("/items/{item_id}")
def update_item(
    item_id: int,
    item: Item,
    importance: int = Body(gt=0, le=5)  # ← singular body field
):
    return {"item_id": item_id, "item": item, "importance": importance}
```

## Common Pattern: Separate Create/Update Models

```python
class ItemCreate(BaseModel):
    """What client sends when creating."""
    name: str
    price: float
    description: str | None = None

class ItemResponse(BaseModel):
    """What API returns."""
    id: int
    name: str
    price: float
    description: str | None
    created_at: datetime

@app.post("/items", response_model=ItemResponse)
def create_item(item: ItemCreate):
    # item only has what client sent
    # return includes id + timestamp
    ...
```

## Key Takeaways

- Pydantic model as function parameter = request body (auto-validated)
- Path params, query params, and body can coexist — FastAPI figures it out
- Use separate models for Create (input) vs Response (output)
- `Field()` adds validation rules and shows up in auto-docs
- `Body()` is for embedding singular values in the body
- Invalid JSON body → automatic 422 response with detailed errors
