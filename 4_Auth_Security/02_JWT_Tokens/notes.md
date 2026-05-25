# JWT Tokens — Creation & Validation

JWT (JSON Web Token) is the industry standard for API auth. Instead of storing tokens in a database, the token itself contains the user info — signed cryptographically so it can't be tampered with.

## Structure of a JWT

```
eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJzaHViaGFtIiwiZXhwIjoxNzE2...}.signature
|--- Header ---|.|----- Payload (claims) -----|.|- Signature -|
```

- **Header**: algorithm + type (`{"alg": "HS256", "typ": "JWT"}`)
- **Payload**: data (claims) — username, expiry, roles, etc.
- **Signature**: HMAC of header+payload with a SECRET key

Anyone can READ the payload (base64). But only the server can VERIFY it (needs the secret).

## Installation

```bash
pip install python-jose[cryptography]
```

## Creating a Token

```python
from jose import jwt
from datetime import datetime, timedelta

SECRET_KEY = "my-super-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
```

## Validating a Token

```python
from jose import jwt, JWTError

def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

## Common Claims

| Claim | Meaning | Example |
|-------|---------|---------|
| `sub` | Subject (user ID or username) | `"shubham"` |
| `exp` | Expiration time (unix timestamp) | `1716000000` |
| `iat` | Issued at | `1715900000` |
| `role` | User role (custom) | `"admin"` |
| `scopes` | Permissions (custom) | `["read", "write"]` |

## Token Expiry

- Access token: short-lived (15-60 min)
- Refresh token: longer (7-30 days), used to get new access tokens
- Expired token → `JWTError` on decode → return 401

## Security Rules

- **SECRET_KEY**: long, random, stored in env variable — NEVER in code
- **Algorithm**: HS256 (symmetric) for simple apps, RS256 (asymmetric) for microservices
- **Never** store sensitive data in payload (it's only base64, not encrypted)
- **Always** set expiration (`exp` claim)

## Key Takeaways

- JWT = self-contained token (no DB lookup needed to verify)
- `jwt.encode(payload, secret, algorithm)` → creates token
- `jwt.decode(token, secret, algorithms)` → validates + returns payload
- Always include `exp` claim (expiry)
- `sub` claim holds the user identifier
- Secret key must be kept secret — use environment variables
- Token is signed, not encrypted — don't put passwords in it
