# Phase 7 — Deployment & Production

Taking FastAPI from laptop to live — Docker, process managers, security hardening, and cloud deploy.

## Structure

```
Phase_7_Deployment/
├── 01_Dockerfile/         → Multi-stage builds, optimized images
├── 02_Docker_Compose/     → App + PostgreSQL + Redis, env vars
├── 03_Uvicorn_Gunicorn/   → Worker config, process management
├── 04_Rate_Limiting/      → slowapi, CORS, abuse prevention
├── 05_Health_Logging/     → Health checks, structured JSON logging, Prometheus
├── 06_Cloud_Deploy/       → Railway/Render/Azure, HTTPS, domains
```

## Timeline

- Week 12: Lessons 01–03 (containerization, process management)
- Week 13: Lessons 04–06 (hardening, monitoring, cloud deploy)

## Key Concepts

| Topic | Why It Matters |
|-------|---------------|
| Dockerfile | Reproducible builds, same env everywhere |
| Docker Compose | One command to run app + DB + cache |
| Gunicorn + Uvicorn | Multi-worker = handle real traffic |
| Rate Limiting | Prevent abuse, protect resources |
| Health Checks | Load balancers and K8s need these |
| Structured Logging | Search/filter logs in production (JSON) |
| Cloud Deploy | Get your API live with HTTPS |

## Prerequisites

- Phase 6 complete (testing)
- Docker Desktop installed
- A free cloud account (Railway, Render, or Azure)
