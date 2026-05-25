"""
Database Configuration
========================
Sets up SQLAlchemy engine, session factory, and base class.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# SQLite for learning (file-based, no server needed)
DATABASE_URL = "sqlite:///./app.db"

# Create engine
# check_same_thread=False is needed for SQLite with FastAPI (multi-threaded)
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=True,  # Prints SQL queries — turn off in production
)

# Session factory — creates new sessions when called
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


# Base class for all models
class Base(DeclarativeBase):
    pass
