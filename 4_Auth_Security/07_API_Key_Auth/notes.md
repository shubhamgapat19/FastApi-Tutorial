# API Key Authentication

API keys are the simplest auth method — a static secret string passed in headers or query params. Used for service-to-service communication, public APIs with rate limits, and webhooks.

## When to Use API Keys

| Scenario | Auth Method |
|----------|-------------|
| User login (browser/app) | OAuth2 + JWT |
| Service-to-service | API Key |
| Third-party integrations | API Key |
| Webhooks | API Key + signature |
| Public API with limits | API Key |

## FastAPI's APIKey Security

```python
from fastapi.security import APIKeyHeader, APIKeyQuery

# Key in header: X-API-Key: my-secret-key
api_key_header = APIKeyHeader(name="X-API-Key")

# Key in query: /endpoint?api_key=my-secret-key
api_key_query = APIKeyQuery(name="api_key")
```

## Simple API Key Check

```python
API_KEYS = {
    "sk-abc123": {"name": "Frontend App", "permissions": ["read"]},
    "sk-xyz789": {"name": "Admin Service", "permissions": ["read", "write", "delete"]},
}

def get_api_key(api_key: str = Depends(api_key_header)) -> dict:
    key_data = API_KEYS.get(api_key)
    if not key_data:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return key_data
```

## Multiple Key Sources (header OR query)

```python
def get_api_key(
    header_key: str | None = Depends(api_key_header_optional),
    query_key: str | None = Depends(api_key_query_optional),
) -> dict:
    api_key = header_key or query_key
    if not api_key:
        raise HTTPException(status_code=401, detail="API key required")
    ...
```

## Security Best Practices

- Prefix keys: `sk-live-xxx` (production), `sk-test-xxx` (testing)
- Store keys hashed in DB (like passwords)
- Allow multiple keys per client (rotation without downtime)
- Set expiration dates
- Log key usage for auditing
- Rate limit per key

## API Key vs JWT

| Feature | API Key | JWT |
|---------|---------|-----|
| Stateless | No (must lookup) | Yes |
| Expiration | Manual | Built-in (exp claim) |
| User identity | No (identifies app) | Yes |
| Revocation | Delete from DB | Wait for expiry or blacklist |
| Complexity | Simple | More complex |

## Key Takeaways

- API keys = simple static secrets for machine-to-machine auth
- `APIKeyHeader(name="X-API-Key")` extracts from header
- Store keys hashed in production, check against DB
- Use for service auth, not user auth
- Support both header and query param for flexibility
- Rate limit and log usage per key
- Allow multiple keys per client for safe rotation
