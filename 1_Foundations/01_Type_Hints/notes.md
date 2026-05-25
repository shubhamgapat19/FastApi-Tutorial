# Type Hints & Annotations in Python

Type hints tell Python (and my IDE) what type of data a variable or function expects. Python doesn't enforce them at runtime, but they help with:
- Better autocomplete in VS Code
- Catching bugs early
- FastAPI uses them to validate request data automatically

## Basic Types

| Type | Example |
|------|---------|
| `str` | `name: str = "Shubham"` |
| `int` | `age: int = 25` |
| `float` | `price: float = 99.9` |
| `bool` | `active: bool = True` |

## Collection Types

```python
# List of strings
tags: list[str] = ["python", "fastapi"]

# Dictionary with string keys and int values
scores: dict[str, int] = {"math": 95, "science": 88}

# Tuple
coordinates: tuple[float, float] = (19.07, 72.87)

# Set
unique_ids: set[int] = {1, 2, 3}
```

## Optional & Union

```python
from typing import Optional, Union

# Optional means it can be None
middle_name: Optional[str] = None  # same as str | None

# Union means it can be one of multiple types
result: Union[int, str] = 42       # same as int | str (Python 3.10+)

# Python 3.10+ syntax (cleaner)
middle_name: str | None = None
result: int | str = 42
```

## Function Type Hints

```python
def greet(name: str, times: int = 1) -> str:
    return f"Hello {name}! " * times

def get_items() -> list[dict[str, int]]:
    return [{"id": 1}, {"id": 2}]
```

## Why This Matters for FastAPI

FastAPI reads these type hints to:
1. **Validate** incoming request data
2. **Convert** data to the right type
3. **Generate** API documentation automatically

```python
@app.get("/items/{item_id}")
def read_item(item_id: int):  # FastAPI knows item_id must be an integer
    return {"item_id": item_id}
```

If someone sends `/items/abc`, FastAPI auto-returns a 422 validation error.

## Key Takeaways

- Always use type hints in FastAPI code — it's not optional, it's the foundation
- Use `str | None` (Python 3.10+) instead of `Optional[str]` for cleaner code
- Type hints don't slow down the code — they're ignored at runtime
- VS Code shows better autocomplete when I use type hints
