# Health Checks & Structured Logging

Production APIs need observability — know when they're healthy and what's happening inside.

## Health Check Endpoints

Load balancers (AWS ALB, K8s, Railway) ping health endpoints to know if your app is alive.

### Basic Health Check

```python
@app.get("/health")
def health():
    return {"status": "healthy"}
```

### Detailed Health Check (checks dependencies)

```python
@app.get("/health")
async def health():
    checks = {
        "api": "healthy",
        "database": await check_db(),
        "redis": await check_redis(),
    }
    all_healthy = all(v == "healthy" for v in checks.values())
    status_code = 200 if all_healthy else 503
    return JSONResponse(content=checks, status_code=status_code)
```

### Readiness vs Liveness (Kubernetes pattern)

```python
@app.get("/health/live")
def liveness():
    """Am I running? (restart if not)"""
    return {"status": "alive"}

@app.get("/health/ready")
def readiness():
    """Can I serve traffic? (remove from LB if not)"""
    # Check DB, Redis, etc.
    return {"status": "ready"}
```

## Structured Logging (JSON)

Plain text logs: `INFO: 127.0.0.1 - GET /items/ 200`
JSON logs: `{"timestamp": "...", "level": "info", "method": "GET", "path": "/items/", "status": 200, "duration_ms": 12}`

JSON logs are searchable, filterable, and parseable by log aggregators (Datadog, CloudWatch, ELK).

### Setup with structlog

```bash
pip install structlog
```

```python
import structlog

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer(),
    ]
)

logger = structlog.get_logger()

# Usage
logger.info("user_created", user_id=123, email="x@x.com")
# Output: {"timestamp":"2024-01-15T10:30:00Z","level":"info","event":"user_created","user_id":123,"email":"x@x.com"}
```

### Logging Middleware (log every request)

```python
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start

    logger.info(
        "request_handled",
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        duration_ms=round(duration * 1000, 2),
    )
    return response
```

## Prometheus Metrics

Industry standard for monitoring. Grafana dashboards pull from Prometheus.

```bash
pip install prometheus-fastapi-instrumentator
```

```python
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
# → /metrics endpoint auto-created
```

Metrics exposed:
- Request count by method/path/status
- Request duration histogram
- Requests in progress

## Key Points

- `/health` = basic "am I alive" (load balancers use this)
- Return 503 if any dependency is down
- JSON logs = searchable in production (not plain text)
- Log request method, path, status, duration on every request
- Prometheus = standard for metrics → Grafana dashboards
- Don't log sensitive data (passwords, tokens, PII)
