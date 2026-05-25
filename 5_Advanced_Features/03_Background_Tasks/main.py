"""
Background Tasks Demo
=======================
Run: uvicorn main:app --reload

Watch the terminal — background tasks run AFTER response is sent.
"""

import time
from pathlib import Path
from fastapi import FastAPI, BackgroundTasks, Depends

app = FastAPI(title="Background Tasks Demo")

LOG_FILE = Path("background_tasks.log")


# ============ BACKGROUND TASK FUNCTIONS ============

def send_email(to: str, subject: str):
    """Simulates sending an email (takes 3 seconds)."""
    print(f"  📧 Sending email to {to}...")
    time.sleep(3)  # Simulate slow SMTP
    print(f"  ✅ Email sent to {to}: '{subject}'")


def write_log(message: str):
    """Write to log file."""
    with open(LOG_FILE, "a") as f:
        f.write(f"[{time.strftime('%H:%M:%S')}] {message}\n")
    print(f"  📝 Logged: {message}")


def process_file(filename: str, data: str):
    """Simulates processing an uploaded file."""
    print(f"  ⚙️  Processing {filename}...")
    time.sleep(5)  # Simulate heavy processing
    print(f"  ✅ {filename} processed ({len(data)} bytes)")


def send_notification(user: str, message: str):
    """Simulates push notification."""
    time.sleep(1)
    print(f"  🔔 Notification to {user}: {message}")


# ============ ENDPOINTS ============

@app.get("/")
def root():
    return {"message": "Background Tasks Demo", "docs": "/docs"}


# --- Basic background task ---
@app.post("/register")
def register(email: str, username: str, background_tasks: BackgroundTasks):
    """
    Register user → respond immediately → send email in background.
    Client gets response in ~0ms, email takes 3s in background.
    """
    # Fast work (respond immediately)
    user = {"username": username, "email": email}

    # Slow work (after response)
    background_tasks.add_task(send_email, email, f"Welcome {username}!")
    background_tasks.add_task(write_log, f"New user registered: {username}")

    return {"message": "User registered!", "user": user}


# --- Multiple background tasks ---
@app.post("/order")
def create_order(
    item: str,
    email: str,
    background_tasks: BackgroundTasks,
):
    """
    Place order → respond → send email + notification + log in background.
    All three tasks run sequentially after response.
    """
    order_id = int(time.time())

    # Queue multiple tasks (run in order after response)
    background_tasks.add_task(send_email, email, f"Order #{order_id} confirmed!")
    background_tasks.add_task(send_notification, "warehouse", f"New order #{order_id}")
    background_tasks.add_task(write_log, f"Order #{order_id}: {item}")

    return {"order_id": order_id, "item": item, "status": "confirmed"}


# --- File processing in background ---
@app.post("/upload")
def upload_file(filename: str, content: str, background_tasks: BackgroundTasks):
    """
    Accept file → respond 'processing' → process in background.
    Client doesn't wait for processing to finish.
    """
    background_tasks.add_task(process_file, filename, content)
    background_tasks.add_task(write_log, f"File uploaded: {filename}")

    return {"filename": filename, "status": "accepted", "message": "Processing in background"}


# --- Background task in dependency ---
def audit_logger(background_tasks: BackgroundTasks):
    """
    Dependency that provides a log function.
    Logging happens in background — doesn't slow down response.
    """
    def log(action: str):
        background_tasks.add_task(write_log, f"AUDIT: {action}")
    return log


@app.get("/items/{item_id}")
def get_item(item_id: int, audit = Depends(audit_logger)):
    """Background logging via dependency."""
    audit(f"Item {item_id} viewed")
    return {"id": item_id, "name": f"Item {item_id}", "price": item_id * 100}


@app.delete("/items/{item_id}")
def delete_item(item_id: int, audit = Depends(audit_logger)):
    """Audit trail for deletion."""
    audit(f"Item {item_id} DELETED")
    return {"message": f"Item {item_id} deleted"}


# --- View logs ---
@app.get("/logs")
def view_logs():
    """View background task log file."""
    if not LOG_FILE.exists():
        return {"logs": []}
    return {"logs": LOG_FILE.read_text().strip().split("\n")}
