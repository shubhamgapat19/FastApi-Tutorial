"""
SQLModel + FastAPI Demo
=========================
Run: uvicorn main:app --reload
Creates sqlmodel_app.db on first run.
"""

from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, status
from sqlmodel import SQLModel, Session, create_engine, select

from models import (
    User, UserCreate, UserResponse,
    Task, TaskCreate, TaskUpdate, TaskResponse,
)

# ============ DATABASE SETUP ============

DATABASE_URL = "sqlite:///./sqlmodel_app.db"
engine = create_engine(DATABASE_URL, echo=True, connect_args={"check_same_thread": False})


def create_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


# ============ APP ============

app = FastAPI(title="SQLModel Demo")


@app.on_event("startup")
def on_startup():
    create_tables()


# ============ USER ENDPOINTS ============

@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data: UserCreate, session: Session = Depends(get_session)):
    """Register a new user — password is hashed (simulated) and stored."""
    # Check duplicate
    existing = session.exec(select(User).where(User.username == user_data.username)).first()
    if existing:
        raise HTTPException(status_code=409, detail="Username already exists")

    user = User(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        hashed_password=f"hashed_{user_data.password}",
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@app.get("/users", response_model=list[UserResponse])
def list_users(session: Session = Depends(get_session)):
    """List all users."""
    users = session.exec(select(User)).all()
    return users


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, session: Session = Depends(get_session)):
    """Get user by ID."""
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# ============ TASK ENDPOINTS ============

@app.post("/users/{user_id}/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(user_id: int, task_data: TaskCreate, session: Session = Depends(get_session)):
    """Create a task for a specific user."""
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    task = Task(**task_data.model_dump(), owner_id=user_id)
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@app.get("/tasks", response_model=list[TaskResponse])
def list_tasks(
    owner_id: int | None = None,
    task_status: str | None = None,
    session: Session = Depends(get_session),
):
    """List tasks with optional filters."""
    query = select(Task)
    if owner_id:
        query = query.where(Task.owner_id == owner_id)
    if task_status:
        query = query.where(Task.status == task_status)

    tasks = session.exec(query).all()
    return tasks


@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, session: Session = Depends(get_session)):
    """Get single task."""
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task_data: TaskUpdate, session: Session = Depends(get_session)):
    """Partial update a task."""
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_fields = task_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(task, field, value)

    task.updated_at = datetime.now()
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, session: Session = Depends(get_session)):
    """Delete a task."""
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    session.delete(task)
    session.commit()
