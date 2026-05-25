# SQLModel — Pydantic + SQLAlchemy Combined

SQLModel is created by the same author as FastAPI (Sebastián Ramírez). It merges Pydantic and SQLAlchemy into one class — one model for both database AND API validation.

## Installation

```bash
pip install sqlmodel
```

## The Problem SQLModel Solves

With pure SQLAlchemy + FastAPI, I need:
- SQLAlchemy model (for database)
- Pydantic model (for API validation)
- Manual conversion between them

With SQLModel: **one class does both**.

## Basic SQLModel

```python
from sqlmodel import SQLModel, Field

class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(index=True, max_length=50)
    email: str = Field(unique=True)
    is_active: bool = Field(default=True)
```

- `table=True` → this is a database table
- Without `table=True` → just a Pydantic schema (no table)

## The Pattern: Base + Table + Schema

```python
# Shared fields (no table=True → just Pydantic)
class UserBase(SQLModel):
    username: str = Field(max_length=50)
    email: str

# Database table (table=True)
class User(UserBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    hashed_password: str
    is_active: bool = Field(default=True)

# API input (no password in response)
class UserCreate(UserBase):
    password: str

# API output
class UserResponse(UserBase):
    id: int
    is_active: bool
```

## Engine & Session (same as SQLAlchemy)

```python
from sqlmodel import create_engine, Session

engine = create_engine("sqlite:///app.db", echo=True)

def get_session():
    with Session(engine) as session:
        yield session
```

## CRUD with SQLModel

```python
from sqlmodel import select

# CREATE
user = User(username="shubham", email="s@test.com", hashed_password="xxx")
session.add(user)
session.commit()
session.refresh(user)

# READ (all)
users = session.exec(select(User)).all()

# READ (filter)
user = session.exec(select(User).where(User.id == 1)).first()

# UPDATE
user.email = "new@test.com"
session.add(user)
session.commit()

# DELETE
session.delete(user)
session.commit()
```

## SQLModel vs Pure SQLAlchemy

| Feature | SQLAlchemy | SQLModel |
|---------|-----------|----------|
| DB models | ✓ | ✓ |
| API validation | ✗ (need Pydantic) | ✓ (built-in) |
| JSON serialization | Manual | Automatic |
| Type hints | 2.0 style | Native |
| Learning curve | Steeper | Easier |
| Flexibility | More control | Simpler API |
| FastAPI integration | Good | Perfect |

## When to Use What

- **SQLModel** → new FastAPI projects, simpler apps, rapid prototyping
- **SQLAlchemy** → complex queries, existing projects, need full ORM power
- Both use the same engine underneath — can mix them

## Key Takeaways

- SQLModel = one class for database + API (less code, less bugs)
- `table=True` makes it a DB table, without it it's just a Pydantic model
- Use the Base → Table → Create → Response pattern
- `session.exec(select(Model))` for queries (not `session.query()`)
- Same engine/session concepts as SQLAlchemy
- Created by FastAPI's author — designed to work together perfectly
