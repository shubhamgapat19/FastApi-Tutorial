# Phase 3: Database & CRUD

This phase connects FastAPI to a real database. Moving from in-memory fake data to proper persistence with SQLAlchemy/SQLModel and migrations.

## Folder Structure

```
Phase_3_Database_CRUD/
├── 01_SQLAlchemy_Setup/
│   ├── notes.md
│   └── project/
│       ├── main.py
│       ├── database.py
│       └── models.py
├── 02_SQLModel/
│   ├── notes.md
│   └── project/
│       ├── main.py
│       └── models.py
├── 03_DB_Sessions_DI/
│   ├── notes.md
│   └── main.py
├── 04_Alembic_Migrations/
│   └── notes.md
├── 05_Full_CRUD/
│   ├── notes.md
│   └── project/
│       ├── main.py
│       ├── database.py
│       ├── models.py
│       ├── schemas.py
│       └── crud.py
├── 06_Pagination_Filter_Sort/
│   ├── notes.md
│   └── main.py
├── 07_Relationships/
│   ├── notes.md
│   └── project/
│       ├── main.py
│       ├── database.py
│       └── models.py
└── README.md
```

## Timeline

- Week 5: SQLAlchemy/SQLModel setup + DB sessions (01-04)
- Week 6: Full CRUD + Pagination + Relationships (05-07)

## Prerequisites

```bash
pip install sqlalchemy sqlmodel alembic aiosqlite
```
