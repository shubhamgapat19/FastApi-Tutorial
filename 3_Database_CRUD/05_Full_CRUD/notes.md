# Full CRUD API — The Complete Pattern

This is the production-ready pattern: separate files for database, models, schemas, CRUD logic, and routes.

## Project Structure

```
project/
├── database.py     # Engine + session dependency
├── models.py       # SQLModel table classes
├── schemas.py      # Request/response schemas (no table=True)
├── crud.py         # All database operations isolated
├── main.py         # App + routes (thin layer)
```

## Why Separate CRUD Layer?

- **Testability** — test CRUD functions without HTTP
- **Reusability** — same CRUD used in routes, background tasks, CLI
- **Clean routes** — endpoints only handle HTTP logic (status codes, errors)
- **Single responsibility** — each file does one job

## The CRUD Pattern

```python
# crud.py
def get_user(session: Session, user_id: int) -> User | None:
    return session.get(User, user_id)

def get_users(session: Session, skip: int = 0, limit: int = 10) -> list[User]:
    return session.exec(select(User).offset(skip).limit(limit)).all()

def create_user(session: Session, user_data: UserCreate) -> User:
    user = User(**user_data.model_dump())
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

def update_user(session: Session, user: User, update_data: UserUpdate) -> User:
    fields = update_data.model_dump(exclude_unset=True)
    for key, value in fields.items():
        setattr(user, key, value)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

def delete_user(session: Session, user: User) -> None:
    session.delete(user)
    session.commit()
```

## Routes Stay Thin

```python
@app.get("/users/{user_id}", response_model=UserResponse)
def read_user(user_id: int, session: Session = Depends(get_session)):
    user = crud.get_user(session, user_id)
    if not user:
        raise HTTPException(404, "User not found")
    return user
```

## Key Patterns

| Pattern | What It Does |
|---------|-------------|
| `session.get(Model, id)` | Get by primary key (fast) |
| `select(Model).where(...)` | Filter with conditions |
| `model_dump(exclude_unset=True)` | Only update fields that were sent |
| `session.add()` → `commit()` → `refresh()` | Create/update cycle |
| `session.delete()` → `commit()` | Delete pattern |

## Key Takeaways

- Separate CRUD from routes — always
- CRUD functions take session + data, return model instances
- Routes handle HTTP concerns (status codes, error responses)
- Use `exclude_unset=True` for PATCH operations (partial updates)
- `session.get(Model, id)` is the fastest way to fetch by primary key
- This pattern scales: add services layer between routes and CRUD for complex logic
