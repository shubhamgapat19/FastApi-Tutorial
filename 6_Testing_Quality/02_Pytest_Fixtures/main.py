"""
App to test — same as 01_TestClient but used here with fixtures.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator

app = FastAPI(title="Fixtures Demo")

# ============ MODELS ============


class ItemCreate(BaseModel):
    name: str
    price: float
    description: str | None = None

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Name cannot be empty")
        return v

    @field_validator("price")
    @classmethod
    def price_positive(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Price must be positive")
        return v


class ItemResponse(BaseModel):
    id: int
    name: str
    price: float
    description: str | None = None


# ============ FAKE DB ============

items_db: dict[int, dict] = {}
next_id = 1

# ============ ENDPOINTS ============


@app.get("/")
def root():
    return {"message": "fixtures demo"}


@app.get("/items/", response_model=list[ItemResponse])
def list_items(skip: int = 0, limit: int = 10):
    all_items = list(items_db.values())
    return all_items[skip : skip + limit]


@app.get("/items/{item_id}", response_model=ItemResponse)
def get_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    return items_db[item_id]


@app.post("/items/", response_model=ItemResponse, status_code=201)
def create_item(item: ItemCreate):
    global next_id
    new_item = {"id": next_id, **item.model_dump()}
    items_db[next_id] = new_item
    next_id += 1
    return new_item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    del items_db[item_id]
