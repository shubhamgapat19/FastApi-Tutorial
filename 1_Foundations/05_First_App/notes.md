# My First FastAPI App

FastAPI needs just 4 lines to create a working API. The simplicity is insane compared to Django or Flask.

## Minimal App Structure

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Hello World"}
```

That's it. A complete working API.

## Running the App

```bash
# Basic
uvicorn main:app --reload

# Breakdown:
# main     → file name (main.py)
# app      → FastAPI instance variable name
# --reload → auto-restart on code changes (dev only!)
```

Server runs at: `http://127.0.0.1:8000`

## HTTP Methods (Path Operations)

| Decorator | HTTP Method | Common Use |
|-----------|-------------|------------|
| `@app.get()` | GET | Read/fetch data |
| `@app.post()` | POST | Create new data |
| `@app.put()` | PUT | Full update |
| `@app.patch()` | PATCH | Partial update |
| `@app.delete()` | DELETE | Remove data |

## App Instance Options

```python
app = FastAPI(
    title="My API",
    description="Learning FastAPI step by step",
    version="1.0.0"
)
```

## How the Flow Works

```
Client Request → Uvicorn (ASGI Server) → FastAPI Router → My Function → Response
     GET /               receives              matches        executes      JSON
```

## What `--reload` Does

- Watches all `.py` files in the directory
- Restarts server when I save changes
- ONLY for development (never use in production)

## Response Format

FastAPI automatically converts Python dicts/lists to JSON:
```python
return {"key": "value"}          # → JSON: {"key": "value"}
return [1, 2, 3]                 # → JSON: [1, 2, 3]
return {"users": [{"id": 1}]}   # → nested JSON
```

## Key Takeaways

- `FastAPI()` creates the app instance
- Decorators (`@app.get`, `@app.post`) map URLs to functions
- Return a dict → FastAPI converts to JSON automatically
- `uvicorn main:app --reload` to run in development
- Swagger docs auto-generated at `/docs`
- ReDoc at `/redoc`
