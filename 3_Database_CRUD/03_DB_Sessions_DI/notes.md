# Database Sessions & Dependency Injection

The session pattern is how FastAPI talks to the database safely — one session per request, auto-cleanup guaranteed.

## The Session Lifecycle

```
Request comes in
    → Dependency creates session
        → Endpoint uses session (query, add, commit)
    → Dependency closes session (even if error)
Response goes out
```

## The Standard Pattern

```python
from sqlmodel import Session

def get_session():
    with Session(engine) as session:
        yield session
```

`with Session()` ensures cleanup. `yield` gives it to the endpoint.

## Why yield (Not return)?

```python
# This WON'T work — session closes before endpoint uses it
def get_session():
    with Session(engine) as session:
        return session  # ← session is closed immediately!

# This WORKS — session stays open during endpoint, closes after
def get_session():
    with Session(engine) as session:
        yield session  # ← endpoint runs here, then cleanup happens
```

## Session Operations Cheat Sheet

```python
# Add new record
session.add(user)

# Add multiple
session.add_all([user1, user2, user3])

# Save changes to DB
session.commit()

# Reload object from DB (get auto-generated fields like id)
session.refresh(user)

# Undo uncommitted changes
session.rollback()

# Query (SQLModel style)
result = session.exec(select(User).where(User.id == 1)).first()
results = session.exec(select(User)).all()

# Get by primary key (shortcut)
user = session.get(User, 1)

# Delete
session.delete(user)
session.commit()
```

## Transaction Safety

```python
def get_session():
    with Session(engine) as session:
        try:
            yield session
            session.commit()  # commit if no error
        except Exception:
            session.rollback()  # rollback if error
            raise
```

Or let each endpoint handle its own commit (more explicit):

```python
@app.post("/users")
def create_user(user: UserCreate, session: Session = Depends(get_session)):
    db_user = User(**user.model_dump())
    session.add(db_user)
    session.commit()      # explicit commit
    session.refresh(db_user)
    return db_user
```

## Async Sessions (for async endpoints)

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

async_engine = create_async_engine("sqlite+aiosqlite:///./app.db")
AsyncSessionLocal = sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)

async def get_async_session():
    async with AsyncSessionLocal() as session:
        yield session

@app.get("/users")
async def get_users(session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(select(User))
    return result.scalars().all()
```

## Multiple Database Support

```python
def get_read_db():
    """Read replica — for GET requests."""
    with Session(read_engine) as session:
        yield session

def get_write_db():
    """Primary — for POST/PUT/DELETE."""
    with Session(write_engine) as session:
        yield session
```

## Key Takeaways

- Always use `yield` in session dependency (not return)
- `with Session()` ensures cleanup even on errors
- One session per request — never share across requests
- `commit()` saves, `refresh()` reloads, `rollback()` undoes
- Use `session.get(Model, id)` as shortcut for primary key lookup
- Async sessions need `aiosqlite` driver + `AsyncSession`
- Each endpoint should commit its own work (explicit > implicit)
