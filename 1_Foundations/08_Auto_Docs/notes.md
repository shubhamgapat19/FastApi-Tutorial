# Automatic API Documentation

FastAPI automatically generates interactive API documentation from my code. I don't need to write separate API docs — they come FREE from type hints and Pydantic models.

## Two Built-in Doc UIs

### 1. Swagger UI (Interactive)
- URL: `http://127.0.0.1:8000/docs`
- I can **try endpoints directly** from the browser
- Shows request/response schemas
- Has "Try it out" button to send real requests

### 2. ReDoc (Clean & Readable)
- URL: `http://127.0.0.1:8000/redoc`
- Better for reading/sharing documentation
- Three-panel layout
- Good for stakeholders/frontend devs to read

### 3. OpenAPI JSON Schema
- URL: `http://127.0.0.1:8000/openapi.json`
- Raw JSON schema
- Can be imported into Postman, Insomnia, or any API tool
- Industry standard (OpenAPI 3.1)

## What Generates the Docs

| My Code | What Shows in Docs |
|---------|-------------------|
| Function name | Operation ID |
| Docstring | Endpoint description |
| Type hints (`item_id: int`) | Parameter types + validation |
| Pydantic models | Request/Response schemas |
| `Field(description="...")` | Field descriptions |
| `response_model=` | Response schema |
| `status_code=` | Expected status code |
| `tags=["items"]` | Groups endpoints |
| `summary="..."` | Short description |
| `deprecated=True` | Marks as deprecated |

## Making Docs Better

### Tags (Group Endpoints)

```python
@app.get("/users", tags=["Users"])
def get_users():
    ...

@app.get("/items", tags=["Items"])
def get_items():
    ...
```

### Docstrings (Markdown Supported!)

```python
@app.post("/items")
def create_item(item: Item):
    """
    Create a new item in the store.
    
    - **name**: required, unique name
    - **price**: must be greater than 0
    - **category**: defaults to "general"
    """
    ...
```

### Response Description

```python
from fastapi import status

@app.post("/items", status_code=status.HTTP_201_CREATED)
def create_item(item: ItemCreate) -> ItemResponse:
    ...
```

### Examples in Schema

```python
class Item(BaseModel):
    name: str = Field(examples=["Wireless Mouse"])
    price: float = Field(examples=[599.0])

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"name": "Laptop", "price": 55000, "category": "electronics"}
            ]
        }
    }
```

## Customizing the Docs Page

```python
app = FastAPI(
    title="My Store API",
    description="API for managing products and orders",
    version="2.0.0",
    contact={"name": "Shubham", "email": "shubham@example.com"},
    docs_url="/docs",        # Change Swagger URL (or None to disable)
    redoc_url="/redoc",      # Change ReDoc URL (or None to disable)
)
```

## Disabling Docs in Production

```python
app = FastAPI(
    docs_url=None if PRODUCTION else "/docs",
    redoc_url=None if PRODUCTION else "/redoc",
)
```

## Exporting for Postman

1. Visit `http://127.0.0.1:8000/openapi.json`
2. Save the JSON file
3. Import in Postman → "Import" → paste the JSON
4. All endpoints ready to test!

## Key Takeaways

- Docs are generated 100% from code — no extra work
- `/docs` = Swagger (interactive testing), `/redoc` = clean reading
- Better type hints + docstrings = better documentation
- `tags` group related endpoints together
- `Field(description=..., examples=[...])` makes docs rich
- `/openapi.json` can be imported into Postman/Insomnia
- I can disable docs in production for security
- This is the OpenAPI 3.1 standard — works everywhere
