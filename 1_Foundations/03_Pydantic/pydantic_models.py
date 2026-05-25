"""
Pydantic Models - Practice File
=================================
Learning Pydantic which is the backbone of FastAPI's data validation.
"""

from pydantic import BaseModel, Field, field_validator, ValidationError
from datetime import datetime


# ============ BASIC MODEL ============

class User(BaseModel):
    name: str
    age: int
    email: str
    is_active: bool = True  # default value


# Creating instances
user1 = User(name="Shubham", age=25, email="shubham@example.com")
print("=== Basic Model ===")
print(f"User: {user1}")
print(f"Name: {user1.name}")
print(f"Type of age: {type(user1.age)}")

# Type coercion - string "25" becomes int 25
user2 = User(name="Alice", age="30", email="alice@example.com")
print(f"\nAuto-coercion: age='30' → {user2.age} (type: {type(user2.age)})")


# Validation error
print("\n=== Validation Error ===")
try:
    bad_user = User(name="Bob", age="not_a_number", email="bob@test.com")
except ValidationError as e:
    print(f"Error: {e.error_count()} validation error(s)")
    for error in e.errors():
        print(f"  Field: {error['loc'][0]}, Message: {error['msg']}")


# ============ MODEL METHODS ============

print("\n=== Model Methods ===")
print(f"model_dump(): {user1.model_dump()}")
print(f"model_dump_json(): {user1.model_dump_json()}")
print(f"model_fields: {list(User.model_fields.keys())}")


# Create from dictionary
user_data = {"name": "Charlie", "age": 28, "email": "charlie@test.com"}
user3 = User.model_validate(user_data)
print(f"From dict: {user3}")


# ============ FIELD VALIDATION ============

print("\n=== Field Validation ===")


class Product(BaseModel):
    name: str = Field(min_length=1, max_length=100, description="Product name")
    price: float = Field(gt=0, description="Price must be positive")
    quantity: int = Field(ge=0, default=0, description="Stock quantity")
    sku: str = Field(pattern=r"^[A-Z]{2}-\d{4}$", description="Format: XX-0000")

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        """Strip whitespace and title case the name."""
        if not v.strip():
            raise ValueError("Name cannot be blank")
        return v.strip().title()


# Valid product
product = Product(name="  wireless mouse  ", price=599.0, quantity=50, sku="WM-1234")
print(f"Product: {product}")
print(f"Name cleaned: '{product.name}'")

# Invalid product
try:
    bad_product = Product(name="X", price=-100, quantity=-5, sku="invalid")
except ValidationError as e:
    print(f"\nInvalid product errors:")
    for error in e.errors():
        print(f"  {error['loc'][0]}: {error['msg']}")


# ============ NESTED MODELS ============

print("\n=== Nested Models ===")


class Address(BaseModel):
    street: str
    city: str
    state: str
    pincode: str = Field(pattern=r"^\d{6}$")


class Employee(BaseModel):
    name: str
    department: str
    salary: float = Field(gt=0)
    address: Address  # Nested model
    skills: list[str] = []


employee = Employee(
    name="Shubham",
    department="Engineering",
    salary=75000,
    address={
        "street": "MG Road",
        "city": "Pune",
        "state": "Maharashtra",
        "pincode": "411001"
    },
    skills=["Python", "FastAPI", "PostgreSQL"]
)

print(f"Employee: {employee.name}")
print(f"City: {employee.address.city}")
print(f"Skills: {employee.skills}")
print(f"Full dump:\n{employee.model_dump_json(indent=2)}")


# ============ OPTIONAL FIELDS ============

print("\n=== Optional Fields ===")


class UserProfile(BaseModel):
    username: str
    bio: str | None = None
    website: str | None = None
    followers: int = 0
    joined: datetime = Field(default_factory=datetime.now)


profile = UserProfile(username="shubham_dev")
print(f"Profile: {profile}")
print(f"Bio (optional): {profile.bio}")
print(f"Joined: {profile.joined}")


# ============ MODEL FOR API REQUEST/RESPONSE ============

print("\n=== API-style Models ===")


# Request model (what client sends)
class CreateItemRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str | None = None
    price: float = Field(gt=0)
    tags: list[str] = []


# Response model (what API returns)
class ItemResponse(BaseModel):
    id: int
    title: str
    description: str | None
    price: float
    tags: list[str]
    created_at: datetime


# Simulating API flow
request_data = {
    "title": "FastAPI Course",
    "description": "Complete FastAPI masterclass",
    "price": 499.0,
    "tags": ["python", "backend", "api"]
}

# Validate request
item_request = CreateItemRequest.model_validate(request_data)
print(f"Valid request: {item_request.title} - ₹{item_request.price}")

# Create response (like what our API would return)
item_response = ItemResponse(
    id=1,
    **item_request.model_dump(),
    created_at=datetime.now()
)
print(f"Response: {item_response.model_dump_json(indent=2)}")


# ============ MODEL INHERITANCE ============

print("\n=== Model Inheritance ===")


class ItemBase(BaseModel):
    title: str
    description: str | None = None
    price: float = Field(gt=0)


class ItemCreate(ItemBase):
    """For creating items (no id needed)."""
    pass


class ItemUpdate(ItemBase):
    """For updating items (all fields optional)."""
    title: str | None = None
    price: float | None = None


class ItemInDB(ItemBase):
    """Full item as stored in database."""
    id: int
    created_at: datetime
    updated_at: datetime | None = None


# This pattern is used EVERYWHERE in FastAPI projects
create_data = ItemCreate(title="Keyboard", price=2500.0)
db_item = ItemInDB(id=1, title="Keyboard", price=2500.0, created_at=datetime.now())
print(f"Create: {create_data}")
print(f"In DB: {db_item}")
