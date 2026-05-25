"""
Database Sessions & Dependency Injection Patterns
===================================================
Run: uvicorn main:app --reload
Demonstrates different session patterns.
"""

from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, status
from sqlmodel import SQLModel, Session, Field, create_engine, select

# ============ MODELS ============

class Item(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    price: float = Field(gt=0)
    in_stock: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.now)


class ItemCreate(SQLModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0)
    in_stock: bool = True


class ItemResponse(SQLModel):
    id: int
    name: str
    price: float
    in_stock: bool
    created_at: datetime


# ============ DATABASE ============

engine = create_engine("sqlite:///./sessions_demo.db", echo=True, connect_args={"check_same_thread": False})


# ============ SESSION DEPENDENCY PATTERNS ============

# Pattern 1: Simple yield (recommended for most cases)
def get_session():
    """
    Standard pattern — creates session, yields it, closes after.
    Each endpoint handles its own commit.
    """
    with Session(engine) as session:
        yield session


# Pattern 2: Auto-commit on success, rollback on error
def get_session_auto_commit():
    """
    Auto-commits if endpoint succeeds, rolls back on exception.
    Endpoint doesn't need to call commit() manually.
    """
    with Session(engine) as session:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise


# Pattern 3: Read-only session (for GET endpoints)
def get_read_session():
    """
    Read-only session — no commit needed.
    Useful for separating read/write concerns.
    """
    with Session(engine) as session:
        yield session
        # No commit — read-only


# ============ APP ============

app = FastAPI(title="DB Sessions & DI Patterns")


@app.on_event("startup")
def startup():
    SQLModel.metadata.create_all(engine)
    # Seed some data
    with Session(engine) as session:
        if not session.exec(select(Item)).first():
            items = [
                Item(name="Laptop", price=55000, in_stock=True),
                Item(name="Phone", price=25000, in_stock=True),
                Item(name="Tablet", price=35000, in_stock=False),
                Item(name="Keyboard", price=2500, in_stock=True),
                Item(name="Mouse", price=800, in_stock=True),
            ]
            session.add_all(items)
            session.commit()


@app.get("/")
def root():
    return {"message": "DB Sessions Demo", "docs": "/docs"}


# --- Pattern 1: Explicit commit in endpoint ---
@app.post("/items", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
def create_item(item_data: ItemCreate, session: Session = Depends(get_session)):
    """
    Uses standard session — endpoint commits manually.
    This gives full control over when changes are saved.
    """
    item = Item(**item_data.model_dump())
    session.add(item)
    session.commit()          # I decide when to commit
    session.refresh(item)     # Get auto-generated fields (id, created_at)
    return item


# --- Pattern 2: Auto-commit session ---
@app.post("/items-v2", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
def create_item_v2(item_data: ItemCreate, session: Session = Depends(get_session_auto_commit)):
    """
    Uses auto-commit session — no manual commit needed.
    If this endpoint raises an exception, changes are rolled back.
    """
    item = Item(**item_data.model_dump())
    session.add(item)
    session.flush()           # Sends to DB (gets id) but doesn't commit yet
    session.refresh(item)
    return item
    # commit() happens automatically after this returns (in dependency)


# --- Pattern 3: Read-only session ---
@app.get("/items", response_model=list[ItemResponse])
def list_items(session: Session = Depends(get_read_session)):
    """
    Uses read-only session — just queries, no writes.
    """
    items = session.exec(select(Item)).all()
    return items


@app.get("/items/{item_id}", response_model=ItemResponse)
def get_item(item_id: int, session: Session = Depends(get_read_session)):
    """Get by primary key — session.get() is the shortcut."""
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


# --- Multiple operations in one transaction ---
@app.post("/items/bulk", response_model=list[ItemResponse], status_code=status.HTTP_201_CREATED)
def create_items_bulk(items_data: list[ItemCreate], session: Session = Depends(get_session)):
    """
    All-or-nothing: either all items are created, or none.
    If one fails, the entire batch is rolled back.
    """
    items = []
    for item_data in items_data:
        item = Item(**item_data.model_dump())
        session.add(item)
        items.append(item)

    session.commit()  # One commit for all items (atomic)

    for item in items:
        session.refresh(item)

    return items


# --- Update with session ---
@app.patch("/items/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, name: str | None = None, price: float | None = None, session: Session = Depends(get_session)):
    """Update fields on an item."""
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    if name is not None:
        item.name = name
    if price is not None:
        item.price = price

    session.add(item)   # Mark as modified
    session.commit()
    session.refresh(item)
    return item


# --- Delete with session ---
@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, session: Session = Depends(get_session)):
    """Delete an item."""
    item = session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    session.delete(item)
    session.commit()
