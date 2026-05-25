# Dependency Overrides in Tests

`app.dependency_overrides` = the killer feature for testing. Swap any `Depends()` with a fake.

## The Problem

Real dependencies talk to:
- Databases
- Redis
- External APIs (Stripe, SendGrid)
- Auth services

Tests shouldn't need real infrastructure.

## The Solution: dependency_overrides

```python
app.dependency_overrides[real_dependency] = fake_dependency
```

FastAPI calls the fake instead of the real one during tests.

## Example: Override Auth

```python
# In the app
def get_current_user(token: str = Depends(oauth2_scheme)):
    # validates JWT, hits DB, etc.
    ...

# In tests
def override_get_current_user():
    return {"id": 1, "username": "testuser", "role": "admin"}

app.dependency_overrides[get_current_user] = override_get_current_user
```

Now all protected routes see a fake user — no JWT needed in tests.

## Example: Override External Service

```python
# Real dependency
def get_email_service():
    return SendGridClient(api_key=settings.SENDGRID_KEY)

# Test override
def override_email_service():
    return FakeEmailService()  # doesn't send real emails

app.dependency_overrides[get_email_service] = override_email_service
```

## Cleanup

Always clear overrides after tests:

```python
@pytest.fixture
def client():
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()  # ← IMPORTANT
```

## Override with Different Values Per Test

```python
@pytest.fixture
def admin_client():
    def override():
        return {"id": 1, "role": "admin"}
    app.dependency_overrides[get_current_user] = override
    yield TestClient(app)
    app.dependency_overrides.clear()

@pytest.fixture
def normal_client():
    def override():
        return {"id": 2, "role": "user"}
    app.dependency_overrides[get_current_user] = override
    yield TestClient(app)
    app.dependency_overrides.clear()
```

## Key Points

- `dependency_overrides` is a dict: `{real_func: fake_func}`
- Works with any `Depends()` — DB, auth, services, config
- Always `.clear()` after tests to avoid cross-test contamination
- Create different fixtures for different user roles/scenarios
- This is why FastAPI's DI system is so powerful for testing
