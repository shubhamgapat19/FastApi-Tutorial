"""
Full CRUD API — Main Application
==================================
Run: uvicorn main:app --reload
Routes are thin — they call CRUD functions and handle HTTP.
"""

from fastapi import FastAPI, Depends, HTTPException, status
from sqlmodel import Session

import crud
from database import create_tables, get_session
from schemas import (
    UserCreate, UserUpdate, UserResponse,
    TaskCreate, TaskUpdate, TaskResponse,
)

# ============ APP ============

app = FastAPI(title="Full CRUD Demo", version="1.0.0")


@app.on_event("startup")
def startup():
    create_tables()


@app.get("/")
def root():
    return {"message": "Full CRUD API", "docs": "/docs"}


# ============ USER ROUTES ============

@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data: UserCreate, session: Session = Depends(get_session)):
    """Register a new user."""
    # Check duplicates
    if crud.get_user_by_username(session, user_data.username):
        raise HTTPException(status_code=409, detail="Username already taken")
    if crud.get_user_by_email(session, user_data.email):
        raise HTTPException(status_code=409, detail="Email already registered")

    return crud.create_user(session, user_data)


@app.get("/users", response_model=list[UserResponse])
def list_users(skip: int = 0, limit: int = 20, session: Session = Depends(get_session)):
    """List all users."""
    return crud.get_users(session, skip=skip, limit=limit)


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, session: Session = Depends(get_session)):
    """Get single user."""
    user = crud.get_user(session, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.patch("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, update_data: UserUpdate, session: Session = Depends(get_session)):
    """Update user (partial)."""
    user = crud.get_user(session, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return crud.update_user(session, user, update_data)


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, session: Session = Depends(get_session)):
    """Delete a user."""
    user = crud.get_user(session, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    crud.delete_user(session, user)


# ============ TASK ROUTES ============

@app.post("/users/{user_id}/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(user_id: int, task_data: TaskCreate, session: Session = Depends(get_session)):
    """Create a task for a user."""
    user = crud.get_user(session, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return crud.create_task(session, task_data, owner_id=user_id)


@app.get("/tasks", response_model=list[TaskResponse])
def list_tasks(
    owner_id: int | None = None,
    skip: int = 0,
    limit: int = 20,
    session: Session = Depends(get_session),
):
    """List tasks with optional owner filter."""
    return crud.get_tasks(session, owner_id=owner_id, skip=skip, limit=limit)


@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, session: Session = Depends(get_session)):
    """Get single task."""
    task = crud.get_task(session, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, update_data: TaskUpdate, session: Session = Depends(get_session)):
    """Update task (partial)."""
    task = crud.get_task(session, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return crud.update_task(session, task, update_data)


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, session: Session = Depends(get_session)):
    """Delete a task."""
    task = crud.get_task(session, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    crud.delete_task(session, task)
