# Pydantic Models

Pydantic is THE library that FastAPI uses under the hood. It handles:
- **Data validation** — checks if data matches expected types
- **Data serialization** — converts Python objects to JSON and back
- **Settings management** — loads config from `.env` files

If I understand Pydantic well, I understand 60% of FastAPI already.

## Basic Model

```python
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int
    email: str
    is_active: bool = True  # default value
```

When I create a `User`, Pydantic automatically validates:
```python
user = User(name="Shubham", age=25, email="shubham@test.com")
# Works! ✓

user = User(name="Shubham", age="not a number", email="shubham@test.com")
# Raises ValidationError! ✗
```

## Key Features

### 1. Automatic Type Coercion
```python
user = User(name="Shubham", age="25", email="test@test.com")
# age becomes int 25 (string "25" auto-converted)
```

### 2. Validation Errors are Detailed
```python
# Returns exactly what went wrong:
# {
#   "type": "int_parsing",
#   "msg": "Input should be a valid integer",
#   "loc": ["age"]
# }
```

### 3. Model Methods I Use Most
```python
user.model_dump()        # → dict: {"name": "Shubham", "age": 25, ...}
user.model_dump_json()   # → JSON string
User.model_validate(data_dict)  # create from dict
User.model_json_schema() # → JSON Schema (FastAPI uses this for docs)
```

## Field Validators

```python
from pydantic import BaseModel, Field, field_validator

class Product(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0, description="Price must be positive")
    quantity: int = Field(ge=0, default=0)

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Name cannot be blank")
        return v.strip().title()
```

## Nested Models

```python
class Address(BaseModel):
    street: str
    city: str
    pincode: str

class User(BaseModel):
    name: str
    address: Address  # nested model

# Usage:
user = User(
    name="Shubham",
    address={"street": "MG Road", "city": "Pune", "pincode": "411001"}
)
```

## How FastAPI Uses Pydantic

```python
@app.post("/users/")
async def create_user(user: User):  # ← Pydantic model as request body
    # FastAPI automatically:
    # 1. Reads JSON body from request
    # 2. Validates it against User model
    # 3. Returns 422 error if validation fails
    # 4. Gives me a typed User object if valid
    return user
```

## Key Takeaways

- Pydantic models = data classes with superpowers (validation + serialization)
- `BaseModel` is the parent class for all models
- Field() gives extra validation (min/max, regex, description)
- `field_validator` for custom validation logic
- Models can be nested (Address inside User)
- FastAPI uses Pydantic models for request body, response body, and query params
- Always use Pydantic V2 syntax (`model_dump()` not `dict()`)
