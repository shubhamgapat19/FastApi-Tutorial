"""
API Key Authentication
========================
Run: uvicorn main:app --reload

Test keys:
  Header: X-API-Key: sk-frontend-abc123  (read only)
  Header: X-API-Key: sk-admin-xyz789     (read + write + delete)
  Query:  /items?api_key=sk-frontend-abc123
"""

from fastapi import FastAPI, Depends, HTTPException, status, Security
from fastapi.security import APIKeyHeader, APIKeyQuery
from pydantic import BaseModel

# ============ API KEY STORE ============

# In production: store hashed in DB, not in code!
API_KEYS = {
    "sk-frontend-abc123": {
        "name": "Frontend App",
        "owner": "web-team",
        "permissions": ["read"],
    },
    "sk-admin-xyz789": {
        "name": "Admin Service",
        "owner": "backend-team",
        "permissions": ["read", "write", "delete"],
    },
    "sk-webhook-def456": {
        "name": "Payment Webhook",
        "owner": "payment-service",
        "permissions": ["write"],
    },
}

# ============ SECURITY SCHEMES ============

# Extract API key from header
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# Extract API key from query param (fallback)
api_key_query = APIKeyQuery(name="api_key", auto_error=False)

# ============ MODELS ============

class APIKeyInfo(BaseModel):
    name: str
    owner: str
    permissions: list[str]


class Item(BaseModel):
    id: int
    name: str
    price: float


# ============ FAKE DATA ============

items_db = [
    Item(id=1, name="Laptop", price=55000),
    Item(id=2, name="Phone", price=25000),
    Item(id=3, name="Keyboard", price=2500),
]

# ============ AUTH DEPENDENCIES ============

def get_api_key(
    header_key: str | None = Security(api_key_header),
    query_key: str | None = Security(api_key_query),
) -> APIKeyInfo:
    """
    Check API key from header OR query param.
    Header takes priority over query.
    """
    api_key = header_key or query_key

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required. Pass via X-API-Key header or api_key query param.",
        )

    key_data = API_KEYS.get(api_key)
    if not key_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )

    return APIKeyInfo(**key_data)


class PermissionRequired:
    """Check that the API key has a specific permission."""

    def __init__(self, permission: str):
        self.permission = permission

    def __call__(self, key_info: APIKeyInfo = Depends(get_api_key)) -> APIKeyInfo:
        if self.permission not in key_info.permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"API key '{key_info.name}' lacks permission: {self.permission}",
            )
        return key_info


require_read = PermissionRequired("read")
require_write = PermissionRequired("write")
require_delete = PermissionRequired("delete")

# ============ APP ============

app = FastAPI(title="API Key Auth Demo")


@app.get("/")
def root():
    """Public — no key needed."""
    return {"message": "API Key Auth Demo", "docs": "/docs"}


# --- Read permission ---
@app.get("/items", response_model=list[Item])
def list_items(key: APIKeyInfo = Depends(require_read)):
    """Requires 'read' permission."""
    return items_db


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int, key: APIKeyInfo = Depends(require_read)):
    """Requires 'read' permission."""
    item = next((i for i in items_db if i.id == item_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


# --- Write permission ---
@app.post("/items", response_model=Item, status_code=status.HTTP_201_CREATED)
def create_item(name: str, price: float, key: APIKeyInfo = Depends(require_write)):
    """Requires 'write' permission."""
    new_item = Item(id=len(items_db) + 1, name=name, price=price)
    items_db.append(new_item)
    return new_item


# --- Delete permission ---
@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, key: APIKeyInfo = Depends(require_delete)):
    """Requires 'delete' permission (only admin key has this)."""
    item = next((i for i in items_db if i.id == item_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    items_db.remove(item)


# --- Key info endpoint ---
@app.get("/key-info")
def key_info(key: APIKeyInfo = Depends(get_api_key)):
    """Show info about the current API key."""
    return {
        "key_name": key.name,
        "owner": key.owner,
        "permissions": key.permissions,
    }
