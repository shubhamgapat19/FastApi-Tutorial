# Docker Compose

One command to spin up your entire stack: API + PostgreSQL + Redis.

## Why Compose?

```bash
# Without compose: run 3 separate commands, manage networking manually
docker run -d postgres
docker run -d redis
docker run -d --link postgres --link redis my-app

# With compose: one command
docker compose up
```

## Basic docker-compose.yml

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/appdb
      - REDIS_URL=redis://cache:6379
    depends_on:
      db:
        condition: service_healthy
      cache:
        condition: service_started

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: appdb
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U user -d appdb"]
      interval: 5s
      timeout: 5s
      retries: 5

  cache:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

## Environment Variables

### Option 1: Inline

```yaml
environment:
  - DATABASE_URL=postgresql://user:pass@db:5432/appdb
```

### Option 2: .env file

```yaml
env_file:
  - .env
```

```bash
# .env
DATABASE_URL=postgresql://user:pass@db:5432/appdb
REDIS_URL=redis://cache:6379
SECRET_KEY=super-secret-change-me
```

### Option 3: Variable substitution

```yaml
environment:
  - DATABASE_URL=postgresql://${DB_USER}:${DB_PASS}@db:5432/${DB_NAME}
```

## Networking

- Services communicate by **service name** (not localhost)
- `db:5432` not `localhost:5432` from inside the API container
- Compose creates a default network for all services

## Volumes (Data Persistence)

```yaml
volumes:
  postgres_data:  # named volume — survives container restart
```

Without volumes: DB data is lost when container stops.

## Commands

```bash
# Start all services (foreground)
docker compose up

# Start in background
docker compose up -d

# Rebuild after code changes
docker compose up --build

# Stop everything
docker compose down

# Stop and DELETE volumes (fresh DB)
docker compose down -v

# View logs
docker compose logs api
docker compose logs -f  # follow

# Run one-off command in service
docker compose exec api python -c "print('hello')"

# Run migrations
docker compose exec api alembic upgrade head
```

## Health Checks

```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U user -d appdb"]
  interval: 5s
  timeout: 5s
  retries: 5
```

`depends_on.condition: service_healthy` = API waits until DB is truly ready.

## Key Points

- Service names = hostnames inside the network (`db`, `cache`, `api`)
- `depends_on` with `condition` ensures startup order
- Named volumes persist data across restarts
- `.env` file keeps secrets out of compose file
- `docker compose down -v` = nuclear reset (fresh DB)
- Always use healthchecks for databases
