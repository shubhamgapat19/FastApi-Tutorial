"""
Response Models & Status Codes
================================
Run: uvicorn main:app --reload
Docs: http://127.0.0.1:8000/docs
"""

from datetime import datetime
from fastapi import FastAPI, status
from pydantic import BaseModel, Field, EmailStr


app = FastAPI(title="Response Models & Status Codes")


# ============ MODEL INHERITANCE PATTERN ============

# Base model — shared fields
class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(examples=["user@example.com"])
    full_name: str | None = None


# Create model — what client sends (includes password)
class UserCreate(UserBase):
    password: str = Field(min_length=8)


# Response model — what API returns (NO password!)
class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime


# DB model — what's stored (has hashed password)
class UserInDB(UserBase):
    id: int
    hashed_password: str
    is_active: bool
    created_at: datetime


# ============ ITEM MODELS ============

class ItemBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0)
    description: str | None = None
    category: str = "general"


class ItemCreate(ItemBase):
    pass


class ItemUpdate(BaseModel):
    name: str | None = None
    price: float | None = Field(default=None, gt=0)
    description: str | None = None
    category: str | None = None


class ItemResponse(ItemBase):
    id: int
    created_at: datetime
    owner_id: int


# ============ FAKE DATABASE ============

fake_users_db: list[UserInDB] = [
    UserInDB(
        id=1,
        username="shubham",
        email="shubham@example.com",
        full_name="Shubham G",
        hashed_password="hashed_secret123",
        is_active=True,
        created_at=datetime(2024, 1, 15, 10, 30),
    ),
    UserInDB(
        id=2,
        username="alice",
        email="alice@example.com",
        full_name="Alice Smith",
        hashed_password="hashed_password456",
        is_active=True,
        created_at=datetime(2024, 2, 20, 14, 0),
    ),
]

fake_items_db: list[dict] = [
    {
        "id": 1,
        "name": "Laptop",
        "price": 55000.0,
        "description": "Gaming laptop",
        "category": "electronics",
        "created_at": datetime(2024, 3, 1),
        "owner_id": 1,
    },
    {
        "id": 2,
        "name": "Desk",
        "price": 8000.0,
        "description": None,
        "category": "furniture",
        "created_at": datetime(2024, 3, 5),
        "owner_id": 2,
    },
]


# ============ ENDPOINTS WITH response_model ============

@app.get("/")
def root():
    return {"message": "Response Models Demo", "docs": "/docs"}


# --- response_model filters out password ---
@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate):
    """
    Create a user. Notice: password is in input but NOT in response!
    The response_model=UserResponse strips it out automatically.
    """
    # Simulate hashing password and saving
    new_user = UserInDB(
        id=len(fake_users_db) + 1,
        **user.model_dump(exclude={"password"}),
        hashed_password=f"hashed_{user.password}",
        is_active=True,
        created_at=datetime.now(),
    )
    fake_users_db.append(new_user)

    # Even though new_user has hashed_password, response_model strips it!
    return new_user


@app.get("/users", response_model=list[UserResponse])
def get_users():
    """List all users — passwords never exposed."""
    return fake_users_db


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int):
    """Get single user by ID."""
    for user in fake_users_db:
        if user.id == user_id:
            return user
    return {"error": "Not found"}  # We'll handle this properly in Error Handling lesson


# --- Return type annotation (alternative syntax) ---
@app.get("/items")
def get_items() -> list[ItemResponse]:
    """Using return type annotation instead of response_model parameter."""
    return fake_items_db


@app.post("/items", status_code=status.HTTP_201_CREATED)
def create_item(item: ItemCreate) -> ItemResponse:
    """Create item with 201 status code."""
    new_item = {
        "id": len(fake_items_db) + 1,
        **item.model_dump(),
        "created_at": datetime.now(),
        "owner_id": 1,
    }
    fake_items_db.append(new_item)
    return new_item


# --- response_model_exclude_unset ---
@app.get(
    "/items/{item_id}/minimal",
    response_model=ItemResponse,
    response_model_exclude_unset=True,
)
def get_item_minimal(item_id: int):
    """
    Only returns fields that were explicitly set.
    If description is None, it won't appear in response at all.
    """
    for item in fake_items_db:
        if item["id"] == item_id:
            return item
    return {"error": "Not found"}


# --- response_model_exclude / include ---
@app.get(
    "/items/{item_id}/summary",
    response_model=ItemResponse,
    response_model_include={"id", "name", "price"},
)
def get_item_summary(item_id: int):
    """Only returns id, name, and price — everything else stripped."""
    for item in fake_items_db:
        if item["id"] == item_id:
            return item
    return {"error": "Not found"}


# --- Different status codes ---
@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int):
    """Delete returns 204 No Content — no response body."""
    for idx, item in enumerate(fake_items_db):
        if item["id"] == item_id:
            fake_items_db.pop(idx)
            return  # 204 = no body
    # If not found, we'd raise HTTPException (next lesson)


# --- Multiple response descriptions for docs ---
@app.get(
    "/items/{item_id}",
    response_model=ItemResponse,
    responses={
        200: {"description": "Item found successfully"},
        404: {"description": "Item not found"},
    },
)
def get_item(item_id: int):
    """Get item by ID with documented responses."""
    for item in fake_items_db:
        if item["id"] == item_id:
            return item
    return {"error": "Not found"}
