"""
SQLModel Models
=================
One class = database table + Pydantic validation.
"""

from datetime import datetime
from sqlmodel import SQLModel, Field


# ============ USER MODELS ============

class UserBase(SQLModel):
    """Shared fields — no table, just a schema."""
    username: str = Field(min_length=3, max_length=50, index=True)
    email: str = Field(max_length=100)
    full_name: str | None = Field(default=None, max_length=100)


class User(UserBase, table=True):
    """Database table — has id and password (not exposed in API)."""
    id: int | None = Field(default=None, primary_key=True)
    hashed_password: str = Field(max_length=200)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.now)


class UserCreate(UserBase):
    """API input — client sends this to register."""
    password: str = Field(min_length=6)


class UserResponse(UserBase):
    """API output — what client sees (NO password)."""
    id: int
    is_active: bool
    created_at: datetime


# ============ TASK MODELS ============

class TaskBase(SQLModel):
    """Shared task fields."""
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    priority: str = Field(default="medium")


class Task(TaskBase, table=True):
    """Database table for tasks."""
    id: int | None = Field(default=None, primary_key=True)
    status: str = Field(default="todo")
    owner_id: int = Field(foreign_key="user.id")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime | None = Field(default=None)


class TaskCreate(TaskBase):
    """API input for creating a task."""
    pass


class TaskUpdate(SQLModel):
    """API input for updating (all optional)."""
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    priority: str | None = None
    status: str | None = None


class TaskResponse(TaskBase):
    """API output for tasks."""
    id: int
    status: str
    owner_id: int
    created_at: datetime
    updated_at: datetime | None
