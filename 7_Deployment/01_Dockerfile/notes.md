# Dockerfile for FastAPI

Containers = your app runs the same on your laptop, CI, and production. No "works on my machine" ever again.

## Basic Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Multi-Stage Build (Production)

Smaller image — build deps separated from runtime.

```dockerfile
# Stage 1: Build
FROM python:3.12-slim AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Stage 2: Runtime
FROM python:3.12-slim

WORKDIR /app

# Copy only installed packages (no pip, no build tools)
COPY --from=builder /install /usr/local
COPY . .

# Non-root user (security)
RUN adduser --disabled-password --no-create-home appuser
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## .dockerignore

```
__pycache__
*.pyc
.env
.git
.venv
venv
*.db
.pytest_cache
.mypy_cache
```

## Why Each Line Matters

| Instruction | Purpose |
|------------|---------|
| `python:3.12-slim` | Minimal base image (~150MB vs ~1GB full) |
| `WORKDIR /app` | All commands run from /app |
| `COPY requirements.txt .` first | Docker caches this layer (deps don't change often) |
| `--no-cache-dir` | Smaller image (no pip cache stored) |
| `--host 0.0.0.0` | Listen on all interfaces (required in Docker) |
| `USER appuser` | Don't run as root (security) |
| `EXPOSE 8000` | Documentation (doesn't actually open port) |

## Build & Run

```bash
# Build image
docker build -t my-fastapi-app .

# Run container
docker run -d -p 8000:8000 --name api my-fastapi-app

# Check logs
docker logs api

# Stop
docker stop api && docker rm api
```

## Layer Caching Strategy

Docker caches layers from top to bottom. Order matters:

```dockerfile
# ✅ Good: requirements.txt changes rarely → cached
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .

# ❌ Bad: COPY . . first invalidates pip install cache on every code change
COPY . .
RUN pip install -r requirements.txt
```

## Environment Variables in Docker

```bash
# Pass at runtime
docker run -e DATABASE_URL="postgresql://..." -p 8000:8000 my-fastapi-app

# Or use --env-file
docker run --env-file .env -p 8000:8000 my-fastapi-app
```

## Key Points

- Always use `slim` base images (not `full` or `alpine` for Python)
- Multi-stage = smaller production images
- Non-root user = security best practice
- `.dockerignore` = faster builds, smaller context
- Layer ordering = faster rebuilds (deps first, code last)
