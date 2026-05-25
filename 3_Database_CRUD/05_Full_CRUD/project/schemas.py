"""
Schemas — Request/Response Models (no table=True)
===================================================
These handle API validation and serialization.
"""

from datetime import datetime
from sqlmodel import SQLModel, Field


# ============ USER SCHEMAS ============

class UserCreate(SQLModel):
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(max_length=100)
    full_name: str | None = Field(default=None, max_length=100)
    password: str = Field(min_length=6)


class UserUpdate(SQLModel):
    email: str | None = Field(default=None, max_length=100)
    full_name: str | None = None
    is_active: bool | None = None


class UserResponse(SQLModel):
    id: int
    username: str
    email: str
    full_name: str | None
    is_active: bool
    created_at: datetime


# ============ TASK SCHEMAS ============

class TaskCreate(SQLModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    priority: str = Field(default="medium")


class TaskUpdate(SQLModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: str | None = None
    priority: str | None = None


class TaskResponse(SQLModel):
    id: int
    title: str
    description: str | None
    status: str
    priority: str
    owner_id: int
    created_at: datetime
    updated_at: datetime | None
