# Alembic — Database Migrations

Alembic handles database schema changes over time — like Git but for database structure. When I add a column, rename a table, or change a type, Alembic creates a migration script to apply (or undo) that change.

## Installation

```bash
pip install alembic
```

## Setup (One-Time)

```bash
# In project root (where main.py lives)
alembic init alembic
```

This creates:
```
project/
├── alembic/
│   ├── versions/          # Migration scripts go here
│   ├── env.py             # Alembic configuration
│   └── script.py.mako     # Template for new migrations
├── alembic.ini            # Main config file
└── main.py
```

## Configuration

### alembic.ini — Set the database URL

```ini
sqlalchemy.url = sqlite:///./app.db
```

### alembic/env.py — Import my models

```python
# Add this near the top of env.py
from models import SQLModel  # or Base if using pure SQLAlchemy

# Change target_metadata line to:
target_metadata = SQLModel.metadata
```

This tells Alembic what my schema SHOULD look like.

## Creating Migrations

```bash
# Auto-generate migration by comparing models to DB
alembic revision --autogenerate -m "create user table"

# Manual migration (empty template)
alembic revision -m "add custom index"
```

### What autogenerate detects:
- New tables / dropped tables
- New columns / removed columns
- Changed column types
- New indexes / constraints

### What it does NOT detect:
- Table renames (sees as drop + create)
- Column renames (same issue)
- Data migrations

## Migration Script Structure

```python
"""create user table"""
revision = 'abc123'
down_revision = None  # first migration (no parent)

from alembic import op
import sqlalchemy as sa

def upgrade():
    """Apply changes."""
    op.create_table(
        'user',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('username', sa.String(50), nullable=False),
        sa.Column('email', sa.String(100), unique=True),
    )

def downgrade():
    """Undo changes."""
    op.drop_table('user')
```

## Running Migrations

```bash
# Apply all pending migrations
alembic upgrade head

# Apply next one migration
alembic upgrade +1

# Undo last migration
alembic downgrade -1

# Undo all (back to empty DB)
alembic downgrade base

# See current state
alembic current

# See history
alembic history
```

## Common Operations in Migrations

```python
# Add a column
op.add_column('user', sa.Column('is_active', sa.Boolean, default=True))

# Drop a column
op.drop_column('user', 'old_field')

# Rename a column
op.alter_column('user', 'name', new_column_name='full_name')

# Create an index
op.create_index('ix_user_email', 'user', ['email'])

# Add a foreign key
op.add_column('task', sa.Column('user_id', sa.Integer, sa.ForeignKey('user.id')))
```

## Workflow I Follow

```
1. Change my SQLModel/SQLAlchemy models
2. Run: alembic revision --autogenerate -m "describe change"
3. Review generated migration script (always review!)
4. Run: alembic upgrade head
5. Test the app
```

## Tips

- Always review auto-generated migrations — they can miss things
- Never edit a migration that's already been applied in production
- Use descriptive messages: "add_email_to_user" not "update1"
- For SQLite: some ALTER TABLE operations aren't supported (Alembic uses batch mode)
- Keep migrations in version control (Git)

## Alembic with SQLModel Gotcha

SQLModel's metadata includes all models with `table=True`. Make sure all model files are imported in `env.py` before Alembic reads the metadata.

```python
# env.py
from models import SQLModel, User, Task  # import ALL models
target_metadata = SQLModel.metadata
```

## Key Takeaways

- Alembic = version control for database schema
- `alembic revision --autogenerate` creates migrations by comparing models to DB
- `alembic upgrade head` applies all pending migrations
- `alembic downgrade -1` reverts one step
- Always review generated scripts before running
- Import all models in env.py so Alembic sees the full schema
- Like Git: commit (revision) → push (upgrade) → revert (downgrade)
