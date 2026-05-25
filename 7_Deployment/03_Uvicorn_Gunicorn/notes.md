# Uvicorn + Gunicorn

In production, you don't run `uvicorn main:app --reload`. You use a process manager.

## The Problem

Single uvicorn process = 1 worker = can't use multiple CPU cores.

## The Solution

```
Gunicorn (process manager)
├── Worker 1 (uvicorn)
├── Worker 2 (uvicorn)
├── Worker 3 (uvicorn)
└── Worker 4 (uvicorn)
```

Gunicorn manages worker lifecycle (restart crashed workers, graceful shutdown).

## Install

```bash
pip install gunicorn uvicorn[standard]
```

## Run Command

```bash
gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000
```

## Worker Count Formula

```
workers = (2 × CPU_cores) + 1
```

- 2 cores → 5 workers
- 4 cores → 9 workers
- For I/O-bound (typical APIs): more workers = better
- For CPU-bound: don't exceed core count

## Configuration File (gunicorn.conf.py)

```python
import multiprocessing

# Binding
bind = "0.0.0.0:8000"

# Workers
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "uvicorn.workers.UvicornWorker"

# Timeouts
timeout = 120           # kill worker if no response in 120s
graceful_timeout = 30   # time to finish current requests on shutdown
keepalive = 5           # keep connection alive between requests

# Logging
accesslog = "-"         # stdout
errorlog = "-"          # stdout
loglevel = "info"

# Security
limit_request_line = 4094
limit_request_fields = 100
```

```bash
# Use config file
gunicorn app.main:app -c gunicorn.conf.py
```

## Uvicorn Standalone (Simpler, Good for Single-Container)

```bash
# Production mode (no reload, multiple workers)
uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers 4 \
    --no-access-log
```

Uvicorn has built-in multi-worker support now. But Gunicorn gives:
- Graceful restarts
- Worker health monitoring
- Pre-fork model (shared socket)

## Dockerfile with Gunicorn

```dockerfile
CMD ["gunicorn", "app.main:app", \
     "--workers", "4", \
     "--worker-class", "uvicorn.workers.UvicornWorker", \
     "--bind", "0.0.0.0:8000"]
```

## NGINX Reverse Proxy (Optional)

```
Internet → NGINX (443/HTTPS) → Gunicorn (8000) → FastAPI
```

NGINX handles: SSL termination, static files, request buffering, load balancing.

```nginx
upstream app {
    server api:8000;
}

server {
    listen 80;
    server_name myapi.com;

    location / {
        proxy_pass http://app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Dev vs Production

| Setting | Dev | Production |
|---------|-----|------------|
| `--reload` | Yes | NO |
| Workers | 1 | 4-9+ |
| Access log | Yes | Optional (JSON) |
| HTTPS | No | Yes (NGINX/cloud) |
| Process manager | None | Gunicorn |

## Key Points

- Never use `--reload` in production
- Gunicorn = process manager, Uvicorn = ASGI server
- Workers formula: `(2 × cores) + 1`
- Use `gunicorn.conf.py` for complex configs
- NGINX in front for SSL, static files, load balancing
- For simple deploys (Railway/Render), just `uvicorn --workers 4` is fine
