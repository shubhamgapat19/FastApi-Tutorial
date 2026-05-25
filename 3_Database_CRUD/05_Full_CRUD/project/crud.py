"""
CRUD Operations — All Database Logic Lives Here
=================================================
Pure database operations. No HTTP knowledge.
"""

from datetime import datetime
from sqlmodel import Session, select

from models import User, Task
from schemas import UserCreate, UserUpdate, TaskCreate, TaskUpdate


# ============ USER CRUD ============

def get_user(session: Session, user_id: int) -> User | None:
    """Get user by primary key."""
    return session.get(User, user_id)


def get_user_by_username(session: Session, username: str) -> User | None:
    """Get user by username."""
    return session.exec(select(User).where(User.username == username)).first()


def get_user_by_email(session: Session, email: str) -> User | None:
    """Get user by email."""
    return session.exec(select(User).where(User.email == email)).first()


def get_users(session: Session, skip: int = 0, limit: int = 20) -> list[User]:
    """List users with pagination."""
    return session.exec(select(User).offset(skip).limit(limit)).all()


def create_user(session: Session, user_data: UserCreate) -> User:
    """Create a new user."""
    user = User(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        hashed_password=f"hashed_{user_data.password}",  # fake hash for demo
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def update_user(session: Session, user: User, update_data: UserUpdate) -> User:
    """Update user — only fields that were sent."""
    fields = update_data.model_dump(exclude_unset=True)
    for key, value in fields.items():
        setattr(user, key, value)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def delete_user(session: Session, user: User) -> None:
    """Delete a user."""
    session.delete(user)
    session.commit()


# ============ TASK CRUD ============

def get_task(session: Session, task_id: int) -> Task | None:
    """Get task by primary key."""
    return session.get(Task, task_id)


def get_tasks(session: Session, owner_id: int | None = None, skip: int = 0, limit: int = 20) -> list[Task]:
    """List tasks, optionally filtered by owner."""
    query = select(Task)
    if owner_id is not None:
        query = query.where(Task.owner_id == owner_id)
    return session.exec(query.offset(skip).limit(limit)).all()


def create_task(session: Session, task_data: TaskCreate, owner_id: int) -> Task:
    """Create a task for a user."""
    task = Task(**task_data.model_dump(), owner_id=owner_id)
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def update_task(session: Session, task: Task, update_data: TaskUpdate) -> Task:
    """Update task — only fields that were sent."""
    fields = update_data.model_dump(exclude_unset=True)
    for key, value in fields.items():
        setattr(task, key, value)
    task.updated_at = datetime.now()
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def delete_task(session: Session, task: Task) -> None:
    """Delete a task."""
    session.delete(task)
    session.commit()
