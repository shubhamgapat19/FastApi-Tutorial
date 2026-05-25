"""
SQLAlchemy + FastAPI Setup
============================
Run: uvicorn main:app --reload
This creates app.db file on first run.
"""

from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from database import engine, SessionLocal, Base
from models import User, Task

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="SQLAlchemy Setup Demo")


# ============ DB DEPENDENCY ============

def get_db():
    """Yield a database session, auto-close after request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============ ENDPOINTS ============

@app.get("/")
def root():
    return {"message": "SQLAlchemy Setup Demo", "database": "SQLite (app.db)"}


@app.post("/users")
def create_user(username: str, email: str, password: str, db: Session = Depends(get_db)):
    """Create a user directly in the database."""
    user = User(
        username=username,
        email=email,
        hashed_password=f"hashed_{password}",
    )
    db.add(user)
    db.commit()
    db.refresh(user)  # reload from DB to get id and created_at
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "created_at": str(user.created_at),
    }


@app.get("/users")
def list_users(db: Session = Depends(get_db)):
    """Query all users from database."""
    users = db.query(User).all()
    return [
        {"id": u.id, "username": u.username, "email": u.email, "active": u.is_active}
        for u in users
    ]


@app.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get single user by ID."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"error": "User not found"}
    return {"id": user.id, "username": user.username, "email": user.email}


@app.post("/tasks")
def create_task(title: str, owner_id: int, priority: str = "medium", db: Session = Depends(get_db)):
    """Create a task."""
    task = Task(title=title, owner_id=owner_id, priority=priority)
    db.add(task)
    db.commit()
    db.refresh(task)
    return {"id": task.id, "title": task.title, "status": task.status}


@app.get("/tasks")
def list_tasks(db: Session = Depends(get_db)):
    """Query all tasks."""
    tasks = db.query(Task).all()
    return [
        {"id": t.id, "title": t.title, "status": t.status, "priority": t.priority}
        for t in tasks
    ]
