"""
Relationships Demo — One-to-Many & Many-to-Many
=================================================
Run: uvicorn main:app --reload

Models:
- User has many Tasks (one-to-many)
- Task has many Tags, Tag has many Tasks (many-to-many)
"""

from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import selectinload
from sqlmodel import SQLModel, Session, Field, Relationship, create_engine, select

# ============ LINK TABLE (many-to-many) ============

class TaskTagLink(SQLModel, table=True):
    """Bridge table for Task ↔ Tag many-to-many."""
    task_id: int = Field(foreign_key="task.id", primary_key=True)
    tag_id: int = Field(foreign_key="tag.id", primary_key=True)


# ============ MODELS ============

class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(max_length=50, unique=True, index=True)
    email: str = Field(max_length=100)

    # One-to-Many: user → tasks
    tasks: list["Task"] = Relationship(
        back_populates="owner",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class Tag(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=30, unique=True, index=True)

    # Many-to-Many: tag → tasks
    tasks: list["Task"] = Relationship(back_populates="tags", link_model=TaskTagLink)


class Task(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)
    status: str = Field(default="todo")
    owner_id: int = Field(foreign_key="user.id")
    created_at: datetime = Field(default_factory=datetime.now)

    # Many-to-One: task → user
    owner: User | None = Relationship(back_populates="tasks")

    # Many-to-Many: task → tags
    tags: list[Tag] = Relationship(back_populates="tasks", link_model=TaskTagLink)


# ============ SCHEMAS ============

class UserCreate(SQLModel):
    username: str = Field(min_length=3, max_length=50)
    email: str


class TagResponse(SQLModel):
    id: int
    name: str


class TaskResponse(SQLModel):
    id: int
    title: str
    status: str
    owner_id: int
    created_at: datetime
    tags: list[TagResponse] = []


class UserResponse(SQLModel):
    id: int
    username: str
    email: str


class UserWithTasks(SQLModel):
    id: int
    username: str
    email: str
    tasks: list[TaskResponse] = []


class TaskCreate(SQLModel):
    title: str = Field(min_length=1, max_length=200)
    tag_names: list[str] = []  # Pass tag names, I'll find/create them


# ============ DATABASE ============

engine = create_engine("sqlite:///./relationships_demo.db", connect_args={"check_same_thread": False})


def get_session():
    with Session(engine) as session:
        yield session


# ============ APP ============

app = FastAPI(title="Relationships Demo")


@app.on_event("startup")
def startup():
    SQLModel.metadata.create_all(engine)


@app.get("/")
def root():
    return {"message": "Relationships Demo", "docs": "/docs"}


# ============ USER ROUTES ============

@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate, session: Session = Depends(get_session)):
    user = User(username=data.username, email=data.email)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@app.get("/users", response_model=list[UserResponse])
def list_users(session: Session = Depends(get_session)):
    return session.exec(select(User)).all()


@app.get("/users/{user_id}", response_model=UserWithTasks)
def get_user_with_tasks(user_id: int, session: Session = Depends(get_session)):
    """Get user WITH all their tasks (eager loaded)."""
    query = select(User).where(User.id == user_id).options(
        selectinload(User.tasks).selectinload(Task.tags)
    )
    user = session.exec(query).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, session: Session = Depends(get_session)):
    """Delete user — cascades to delete all their tasks too."""
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    session.delete(user)
    session.commit()


# ============ TAG ROUTES ============

@app.post("/tags", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
def create_tag(name: str, session: Session = Depends(get_session)):
    existing = session.exec(select(Tag).where(Tag.name == name)).first()
    if existing:
        raise HTTPException(status_code=409, detail="Tag already exists")
    tag = Tag(name=name)
    session.add(tag)
    session.commit()
    session.refresh(tag)
    return tag


@app.get("/tags", response_model=list[TagResponse])
def list_tags(session: Session = Depends(get_session)):
    return session.exec(select(Tag)).all()


# ============ TASK ROUTES ============

@app.post("/users/{user_id}/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(user_id: int, data: TaskCreate, session: Session = Depends(get_session)):
    """Create task for user, with tags (creates tags if they don't exist)."""
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Find or create tags
    tags = []
    for tag_name in data.tag_names:
        tag = session.exec(select(Tag).where(Tag.name == tag_name)).first()
        if not tag:
            tag = Tag(name=tag_name)
            session.add(tag)
            session.flush()  # get tag.id without committing
        tags.append(tag)

    task = Task(title=data.title, owner_id=user_id, tags=tags)
    session.add(task)
    session.commit()
    session.refresh(task)
    # Force load tags for response
    _ = task.tags
    return task


@app.get("/tasks", response_model=list[TaskResponse])
def list_tasks(session: Session = Depends(get_session)):
    """List all tasks with their tags (eager loaded)."""
    query = select(Task).options(selectinload(Task.tags))
    tasks = session.exec(query).all()
    return tasks


@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, session: Session = Depends(get_session)):
    query = select(Task).where(Task.id == task_id).options(selectinload(Task.tags))
    task = session.exec(query).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/tasks/{task_id}/tags/{tag_name}", response_model=TaskResponse)
def add_tag_to_task(task_id: int, tag_name: str, session: Session = Depends(get_session)):
    """Add a tag to an existing task."""
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Find or create tag
    tag = session.exec(select(Tag).where(Tag.name == tag_name)).first()
    if not tag:
        tag = Tag(name=tag_name)
        session.add(tag)
        session.flush()

    if tag not in task.tags:
        task.tags.append(tag)
        session.add(task)
        session.commit()
        session.refresh(task)

    _ = task.tags
    return task


@app.delete("/tasks/{task_id}/tags/{tag_name}", response_model=TaskResponse)
def remove_tag_from_task(task_id: int, tag_name: str, session: Session = Depends(get_session)):
    """Remove a tag from a task."""
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    tag = session.exec(select(Tag).where(Tag.name == tag_name)).first()
    if tag and tag in task.tags:
        task.tags.remove(tag)
        session.add(task)
        session.commit()
        session.refresh(task)

    _ = task.tags
    return task
