# Background Tasks

Background tasks run AFTER the response is sent. The client gets their response immediately, and the server does extra work in the background.

## Use Cases

- Send email after user registers (don't make them wait)
- Process uploaded file (respond "accepted", process later)
- Write audit logs
- Send notifications
- Generate reports

## Basic Usage

```python
from fastapi import BackgroundTasks

@app.post("/register")
def register(email: str, background_tasks: BackgroundTasks):
    # Create user immediately
    user = create_user(email)

    # Send welcome email in background (after response)
    background_tasks.add_task(send_welcome_email, email)

    return {"message": "User created"}  # Client gets this immediately
```

## How It Works

```
Client sends request
    → Endpoint runs (fast)
    → Response sent to client ← CLIENT DONE HERE
    → Background task runs (slow work)
```

## Multiple Background Tasks

```python
@app.post("/order")
def create_order(order: Order, background_tasks: BackgroundTasks):
    save_order(order)

    # Queue multiple tasks — run in order
    background_tasks.add_task(send_confirmation_email, order.email)
    background_tasks.add_task(notify_warehouse, order.id)
    background_tasks.add_task(update_analytics, order)

    return {"order_id": order.id, "status": "processing"}
```

## Background Tasks with Dependencies

```python
def get_logger(background_tasks: BackgroundTasks):
    """Dependency that adds logging as background task."""
    def log(message: str):
        background_tasks.add_task(write_to_log_file, message)
    return log

@app.get("/items/{item_id}")
def get_item(item_id: int, log = Depends(get_logger)):
    log(f"Item {item_id} accessed")
    return {"id": item_id}
```

## When NOT to Use BackgroundTasks

| Scenario | Use Instead |
|----------|-------------|
| Task takes > 30 seconds | Celery / ARQ |
| Task must survive server restart | Celery + Redis |
| Task needs retry on failure | Celery / task queue |
| Complex scheduling | APScheduler / Celery Beat |
| Distributed workers | Celery / RQ |

BackgroundTasks runs in the same process — if server restarts, task is lost.

## Key Takeaways

- `BackgroundTasks` parameter in endpoint = auto-injected by FastAPI
- `.add_task(function, *args, **kwargs)` — queues work for after response
- Client gets response immediately — doesn't wait for background work
- Tasks run in order, in the same process
- Good for: emails, logs, notifications (short tasks)
- Bad for: long-running jobs, must-complete tasks (use Celery)
- Can add multiple tasks — they execute sequentially
