# Project Structure & Settings

Scaling from a single `main.py` to a production codebase. This is how real FastAPI apps are organized.

## Production Project Layout

```
my_app/
├── app/
│   ├── __init__.py
│   ├── main.py              # App creation, middleware, router includes
│   ├── config.py            # Settings from environment variables
│   ├── database.py          # Engine, session, Base
│   ├── dependencies.py      # Shared dependencies (get_db, get_current_user)
│   ├── exceptions.py        # Custom exceptions + handlers
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── task.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── task.py
│   ├── crud/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── task.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── users.py
│   │   └── tasks.py
│   └── utils/
│       ├── __init__.py
│       └── security.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_users.py
├── alembic/
├── .env
├── .env.example
├── requirements.txt
└── pyproject.toml
```

## APIRouter — Modular Routes

```python
# app/routers/users.py
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/")
def list_users():
    ...

@router.get("/{user_id}")
def get_user(user_id: int):
    ...
```

```python
# app/main.py
from app.routers import auth, users, tasks

app = FastAPI()
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tasks.router)
```

## Settings with pydantic-settings

```bash
pip install pydantic-settings
```

```python
# app/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "My API"
    debug: bool = False
    database_url: str
    secret_key: str
    access_token_expire_minutes: int = 30

    class Config:
        env_file = ".env"

settings = Settings()
```

```env
# .env
DATABASE_URL=sqlite:///./app.db
SECRET_KEY=super-secret-change-me
DEBUG=true
```

## Using Settings as Dependency

```python
from functools import lru_cache
from app.config import Settings

@lru_cache
def get_settings() -> Settings:
    return Settings()

@app.get("/info")
def info(settings: Settings = Depends(get_settings)):
    return {"app": settings.app_name, "debug": settings.debug}
```

## Logging Configuration

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

@app.get("/items/{item_id}")
def get_item(item_id: int):
    logger.info(f"Fetching item {item_id}")
    ...
```

## Key Takeaways

- Split by feature: routers/ models/ schemas/ crud/
- `APIRouter` for modular routes with prefix and tags
- `pydantic-settings` reads from .env + environment variables
- `@lru_cache` on settings = load once, reuse everywhere
- Never commit `.env` — commit `.env.example` instead
- `app/main.py` is thin: create app, add middleware, include routers
- Each router is self-contained with its own endpoints
