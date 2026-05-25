"""
Type Hints & Annotations - Practice File
==========================================
I'm practicing Python type hints which FastAPI heavily relies on.
"""

# ============ BASIC TYPES ============

name: str = "Shubham"
age: int = 25
height: float = 5.9
is_developer: bool = True

print(f"Name: {name}, Age: {age}, Height: {height}, Developer: {is_developer}")


# ============ COLLECTION TYPES ============

tags: list[str] = ["python", "fastapi", "backend"]
scores: dict[str, int] = {"python": 90, "javascript": 75, "sql": 85}
coordinates: tuple[float, float] = (19.0760, 72.8777)  # Mumbai
unique_ids: set[int] = {101, 102, 103, 101}  # duplicates removed

print(f"\nTags: {tags}")
print(f"Scores: {scores}")
print(f"Coordinates: {coordinates}")
print(f"Unique IDs: {unique_ids}")


# ============ OPTIONAL & UNION ============

# Python 3.10+ syntax
middle_name: str | None = None
response_code: int | str = 200


# Older syntax (still works everywhere)
from typing import Optional, Union

email: Optional[str] = None  # same as str | None
status: Union[int, str] = "active"  # same as int | str

print(f"\nMiddle Name: {middle_name}")
print(f"Email: {email}")
print(f"Status: {status}")


# ============ FUNCTION TYPE HINTS ============

def greet(name: str, times: int = 1) -> str:
    """Return greeting repeated 'times' number of times."""
    return (f"Hello, {name}! ") * times


def add_numbers(a: float, b: float) -> float:
    """Add two numbers and return result."""
    return a + b


def get_user_info(user_id: int) -> dict[str, str | int]:
    """Simulate fetching user info - returns a dictionary."""
    return {
        "id": user_id,
        "name": "Shubham",
        "role": "developer"
    }


def process_items(items: list[str]) -> list[str]:
    """Convert all items to uppercase."""
    return [item.upper() for item in items]


def find_item(items: list[str], target: str) -> int | None:
    """Find item index, return None if not found."""
    try:
        return items.index(target)
    except ValueError:
        return None


# Testing the functions
print(f"\n{greet('FastAPI', 2)}")
print(f"Sum: {add_numbers(10.5, 20.3)}")
print(f"User: {get_user_info(1)}")
print(f"Processed: {process_items(['python', 'fastapi', 'pydantic'])}")
print(f"Found at index: {find_item(['a', 'b', 'c'], 'b')}")
print(f"Not found: {find_item(['a', 'b', 'c'], 'z')}")


# ============ NESTED / COMPLEX TYPES ============

# List of dictionaries (common in APIs)
users: list[dict[str, str | int]] = [
    {"id": 1, "name": "Alice", "age": 30},
    {"id": 2, "name": "Bob", "age": 25},
]


def get_all_users() -> list[dict[str, str | int]]:
    """Return list of all users."""
    return users


def get_user_names(users: list[dict[str, str | int]]) -> list[str]:
    """Extract just the names from user list."""
    return [str(user["name"]) for user in users]


print(f"\nAll Users: {get_all_users()}")
print(f"Names: {get_user_names(users)}")


# ============ TYPE ALIAS (for cleaner code) ============

type UserDict = dict[str, str | int]  # Python 3.12+ syntax
# For older Python: UserDict = dict[str, str | int]

def create_user(name: str, age: int) -> dict[str, str | int]:
    """Create a new user dictionary."""
    new_id = len(users) + 1
    return {"id": new_id, "name": name, "age": age}


new_user = create_user("Charlie", 28)
print(f"\nNew User: {new_user}")
