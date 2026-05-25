"""
TestClient Demo — Testing FastAPI endpoints without a server
=============================================================
Run: pytest test_app.py -v

This file is the APP to be tested.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# ============ APP ============

app = FastAPI(title="TestClient Demo")

# ============ MODELS ============


class ItemCreate(BaseModel):
    name: str
    price: float
    description: str | None = None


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
    return {"message": "hello", "status": "running"}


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


@app.put("/items/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item: ItemCreate):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    items_db[item_id] = {"id": item_id, **item.model_dump()}
    return items_db[item_id]


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    del items_db[item_id]
