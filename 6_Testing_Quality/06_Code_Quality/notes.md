# Code Quality Tools

Automate formatting, linting, and type checking so bugs are caught before they reach production.

## Ruff — Linting + Formatting (Replaces Black, isort, flake8)

One tool to rule them all. Written in Rust — insanely fast.

### Install

```bash
pip install ruff
```

### Configuration (pyproject.toml)

```toml
[tool.ruff]
target-version = "py312"
line-length = 88

[tool.ruff.lint]
select = [
    "E",    # pycodestyle errors
    "W",    # pycodestyle warnings
    "F",    # pyflakes
    "I",    # isort
    "B",    # flake8-bugbear
    "UP",   # pyupgrade
]
ignore = ["E501"]  # line too long (handled by formatter)

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
```

### Usage

```bash
# Lint
ruff check .

# Lint + auto-fix
ruff check --fix .

# Format (like Black)
ruff format .

# Check formatting without changing
ruff format --check .
```

## Mypy — Static Type Checking

Catches type errors WITHOUT running the code.

### Install

```bash
pip install mypy
```

### Configuration (pyproject.toml)

```toml
[tool.mypy]
python_version = "3.12"
strict = true
warn_return_any = true
warn_unused_configs = true

[[tool.mypy.overrides]]
module = "tests.*"
disallow_untyped_defs = false
```

### Usage

```bash
# Check all files
mypy .

# Check specific file
mypy app/main.py

# Show error codes
mypy --show-error-codes .
```

### Common Fixes

```python
# Before (mypy error: missing return type)
def get_items():
    return []

# After
def get_items() -> list[dict]:
    return []
```

## Pre-commit Hooks — Run Checks Before Every Commit

### Install

```bash
pip install pre-commit
```

### Configuration (.pre-commit-config.yaml)

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.13.0
    hooks:
      - id: mypy
        additional_dependencies: [fastapi, pydantic]
```

### Setup

```bash
# Install hooks (once per repo)
pre-commit install

# Run on all files manually
pre-commit run --all-files

# Now every `git commit` auto-runs these checks
```

## pyproject.toml — Single Config File

Everything in one place:

```toml
[project]
name = "my-fastapi-app"
version = "1.0.0"
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.32.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "httpx>=0.27",
    "pytest-asyncio>=0.24",
    "ruff>=0.8.0",
    "mypy>=1.13",
    "pre-commit>=4.0",
]

[tool.ruff]
line-length = 88

[tool.mypy]
strict = true

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
```

## Workflow Summary

```
1. Write code
2. ruff format .          → auto-format
3. ruff check --fix .    → auto-fix lint issues
4. mypy .                 → catch type errors
5. pytest                 → run tests
6. git commit             → pre-commit runs 2-4 automatically
```

## Key Points

- **Ruff** = formatting + linting in one (replaces Black + isort + flake8)
- **Mypy** = catches type errors at dev time (not runtime)
- **Pre-commit** = enforces quality on every commit
- **pyproject.toml** = single config for all tools
- Run `ruff format` first (fixes style), then `ruff check` (finds bugs)
