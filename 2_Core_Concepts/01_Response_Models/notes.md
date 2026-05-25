# Response Models & Status Codes

FastAPI separates **input models** (what client sends) from **output models** (what API returns). This prevents accidentally leaking sensitive fields like passwords.

## response_model Parameter

```python
@app.post("/users", response_model=UserResponse)
def create_user(user: UserCreate):
    ...
```

- `UserCreate` → what the client sends (includes password)
- `UserResponse` → what API returns (NO password)
- FastAPI filters out any fields not in `response_model`

## Why Not Just Return the Same Model?

```python
# DANGEROUS - leaks password hash!
@app.post("/users")
def create_user(user: UserInDB):
    return user  # includes hashed_password field 😱

# SAFE - response_model filters it
@app.post("/users", response_model=UserResponse)
def create_user(user: UserCreate):
    db_user = save_to_db(user)
    return db_user  # even if db_user has password, it's stripped
```

## response_model Options

```python
@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
    ...

# Exclude unset fields (useful for PATCH responses)
@app.get("/items/{item_id}", response_model=Item, response_model_exclude_unset=True)

# Exclude specific fields
@app.get("/items/{item_id}", response_model=Item, response_model_exclude={"description"})

# Include only specific fields
@app.get("/items/{item_id}", response_model=Item, response_model_include={"name", "price"})
```

## Status Codes

```python
from fastapi import status

@app.post("/items", status_code=status.HTTP_201_CREATED)
def create_item(item: Item):
    return item

@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int):
    ...
```

### Common Status Codes

| Code | Constant | Meaning |
|------|----------|---------|
| 200 | `HTTP_200_OK` | Success (default for GET) |
| 201 | `HTTP_201_CREATED` | Resource created (POST) |
| 204 | `HTTP_204_NO_CONTENT` | Deleted, nothing to return |
| 400 | `HTTP_400_BAD_REQUEST` | Client sent bad data |
| 401 | `HTTP_401_UNAUTHORIZED` | Not authenticated |
| 403 | `HTTP_403_FORBIDDEN` | Authenticated but not allowed |
| 404 | `HTTP_404_NOT_FOUND` | Resource doesn't exist |
| 422 | `HTTP_422_UNPROCESSABLE_ENTITY` | Validation error (FastAPI default) |
| 500 | `HTTP_500_INTERNAL_SERVER_ERROR` | Server bug |

## Return Type Annotation (Alternative to response_model)

```python
# Python 3.10+ — cleaner syntax
@app.get("/items/{item_id}")
def get_item(item_id: int) -> Item:
    ...

# Same as: response_model=Item
```

## Multiple Response Types (Responses Parameter)

```python
@app.get("/items/{item_id}", responses={
    200: {"description": "Item found", "model": Item},
    404: {"description": "Item not found"},
})
def get_item(item_id: int):
    ...
```

## The Model Inheritance Pattern

```python
class ItemBase(BaseModel):
    name: str
    price: float
    description: str | None = None

class ItemCreate(ItemBase):
    pass  # Same fields for creation

class ItemResponse(ItemBase):
    id: int
    created_at: datetime

class ItemInDB(ItemBase):
    id: int
    created_at: datetime
    internal_code: str  # never exposed to client
```

## Key Takeaways

- `response_model` controls what gets sent back — acts as a security filter
- Always separate input models from output models
- Use `status_code=` to return proper HTTP codes
- `response_model_exclude_unset=True` is great for partial update responses
- Return type annotation (`-> Item`) works as shorthand for response_model
- The Base → Create → Response → InDB pattern is industry standard
