# Password Hashing with bcrypt

Never store passwords as plain text. Use bcrypt — a slow, salted hash designed specifically for passwords.

## Why bcrypt?

- **Slow on purpose** — brute-force attacks take forever
- **Automatic salt** — same password → different hash every time
- **Configurable rounds** — increase work factor as hardware gets faster

## Installation

```bash
pip install passlib[bcrypt]
```

## Basic Usage

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Hash a password (store this in DB)
hashed = pwd_context.hash("mypassword123")
# → "$2b$12$LJ3m4sFQ1JO0Gg5JYxv.aeK..."  (different each time!)

# Verify password against hash
pwd_context.verify("mypassword123", hashed)  # True
pwd_context.verify("wrongpassword", hashed)  # False
```

## In FastAPI

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)
```

## Registration Flow

```python
@app.post("/register")
def register(username: str, password: str):
    hashed = hash_password(password)
    # Store in DB: user.hashed_password = hashed
    save_user(username, hashed)
    return {"message": "User created"}
```

## Login Flow

```python
@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = get_user(form_data.username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(data={"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}
```

## How bcrypt Works Internally

```
Input:  "secret123"
Salt:   randomly generated (e.g., "$2b$12$LJ3m4sFQ1JO0Gg5JYxv.ae")
Rounds: 12 (2^12 = 4096 iterations)
Output: "$2b$12$LJ3m4sFQ1JO0Gg5JYxv.aeKzGh/SomeLongHashString"
         |  |  |                    |
         |  |  salt (22 chars)      hash (31 chars)
         |  rounds
         bcrypt version
```

## CryptContext Options

```python
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12,  # default is 12, increase for more security
)
```

## Security Rules

- **Never** store plain passwords
- **Never** use MD5 or SHA for passwords (too fast to crack)
- **Never** implement your own hashing — use passlib
- **Always** use bcrypt or argon2 for passwords
- **Always** return same error for "user not found" AND "wrong password" (prevent enumeration)

## Key Takeaways

- `CryptContext(schemes=["bcrypt"])` — set up once
- `pwd_context.hash(password)` — hash for storage
- `pwd_context.verify(plain, hashed)` — check login
- Same password → different hash (because of random salt)
- bcrypt is intentionally slow (protects against brute force)
- Never tell the user whether the username OR password was wrong — same error for both
