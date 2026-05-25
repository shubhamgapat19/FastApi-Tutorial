# Database Relationships

Relationships connect tables: a User HAS MANY Tasks, a Task BELONGS TO a User. In SQLModel, I define these with `Relationship()` and foreign keys.

## One-to-Many (User → Tasks)

The most common: one user owns many tasks.

```python
from sqlmodel import SQLModel, Field, Relationship

class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str

    # One user → many tasks
    tasks: list["Task"] = Relationship(back_populates="owner")

class Task(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str
    owner_id: int = Field(foreign_key="user.id")

    # Many tasks → one user
    owner: User | None = Relationship(back_populates="tasks")
```

### How it works:
- `owner_id` = the foreign key column (actual DB column)
- `owner` = the relationship attribute (Python object, not in DB)
- `tasks` = reverse relationship (access user.tasks)
- `back_populates` = keeps both sides in sync

## Many-to-Many (Tasks ↔ Tags)

A task can have many tags, a tag can be on many tasks. Needs a **link table**.

```python
class TaskTagLink(SQLModel, table=True):
    """Link table — just two foreign keys."""
    task_id: int = Field(foreign_key="task.id", primary_key=True)
    tag_id: int = Field(foreign_key="tag.id", primary_key=True)

class Tag(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(unique=True)

    tasks: list["Task"] = Relationship(back_populates="tags", link_model=TaskTagLink)

class Task(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str

    tags: list[Tag] = Relationship(back_populates="tasks", link_model=TaskTagLink)
```

## Loading Related Data

By default, relationships are loaded lazily (only when accessed). In FastAPI this can cause issues because the session closes.

### Solution: Access relationship BEFORE returning

```python
@app.get("/users/{user_id}")
def get_user(user_id: int, session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    _ = user.tasks  # Force load before session closes
    return user
```

### Or use selectinload (eager loading):

```python
from sqlalchemy.orm import selectinload

@app.get("/users/{user_id}")
def get_user(user_id: int, session: Session = Depends(get_session)):
    query = select(User).where(User.id == user_id).options(selectinload(User.tasks))
    user = session.exec(query).first()
    return user
```

## Response Models with Relationships

```python
class TaskResponse(SQLModel):
    id: int
    title: str
    owner_id: int

class UserWithTasks(SQLModel):
    id: int
    username: str
    tasks: list[TaskResponse] = []
```

## Cascade Delete

When a user is deleted, what happens to their tasks?

```python
class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    tasks: list["Task"] = Relationship(
        back_populates="owner",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )
```

## Common Relationship Patterns

| Pattern | Example | Implementation |
|---------|---------|---------------|
| One-to-Many | User → Tasks | FK on "many" side |
| Many-to-One | Task → User | Same, from other direction |
| Many-to-Many | Tasks ↔ Tags | Link table |
| One-to-One | User → Profile | FK + unique constraint |

## Key Takeaways

- Foreign key = actual DB column (`owner_id: int = Field(foreign_key="user.id")`)
- Relationship = Python convenience (`owner: User = Relationship(...)`)
- `back_populates` links both sides of the relationship
- Many-to-many needs a link model (table with two FKs)
- Access relationships before session closes (or use eager loading)
- Use `sa_relationship_kwargs={"cascade": "all, delete-orphan"}` for cascade
- Separate response models for nested data (`UserWithTasks`)
