# SQLAlchemy Setup with FastAPI

SQLAlchemy is the most popular Python ORM. It maps Python classes to database tables so I write Python instead of raw SQL.

## Installation

```bash
pip install sqlalchemy
```

For SQLite (file-based, no server needed — great for learning):
```bash
# No extra driver needed — Python has sqlite3 built in
```

For PostgreSQL (production):
```bash
pip install psycopg2-binary  # sync
pip install asyncpg           # async
```

## The 3 Core Components

### 1. Engine — The connection to the database

```python
from sqlalchemy import create_engine

# SQLite (file-based)
engine = create_engine("sqlite:///./app.db", echo=True)

# PostgreSQL
engine = create_engine("postgresql://user:password@localhost:5432/mydb")
```

`echo=True` prints all SQL queries (useful for learning, disable in production).

### 2. SessionLocal — Factory for database sessions

```python
from sqlalchemy.orm import sessionmaker

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
```

A session = one "conversation" with the database. Open it, do work, commit/rollback, close it.

### 3. Base — Parent class for all models

```python
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass
```

All my table classes inherit from this.

## Defining a Model (Table)

```python
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
```

## SQLAlchemy 2.0 Style (Mapped Columns)

```python
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
```

The 2.0 style uses type annotations — feels more like Python, better IDE support.

## Creating Tables

```python
Base.metadata.create_all(bind=engine)
```

This creates all tables defined by classes that inherit from `Base`.

## Database URL Formats

| Database | URL Format |
|----------|-----------|
| SQLite | `sqlite:///./app.db` |
| PostgreSQL | `postgresql://user:pass@host:5432/dbname` |
| MySQL | `mysql+pymysql://user:pass@host:3306/dbname` |
| In-memory SQLite | `sqlite://` (testing) |

## The Full Setup Pattern

```python
# database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DATABASE_URL = "sqlite:///./app.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

class Base(DeclarativeBase):
    pass
```

`check_same_thread=False` is needed only for SQLite (it's single-threaded by default).

## Key Takeaways

- SQLAlchemy maps Python classes → database tables
- Engine = connection config, Session = one unit of work, Base = parent class
- Use 2.0 style (`Mapped`, `mapped_column`) for better type hints
- `Base.metadata.create_all()` creates tables (fine for dev, use Alembic for prod)
- SQLite for learning, PostgreSQL for production
- Never put database URL with passwords in code — use environment variables
