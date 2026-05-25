"""
Gunicorn configuration for production FastAPI.
================================================
Usage: gunicorn app.main:app -c gunicorn.conf.py
"""

import multiprocessing

# ============ SERVER SOCKET ============

bind = "0.0.0.0:8000"
backlog = 2048

# ============ WORKERS ============

workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "uvicorn.workers.UvicornWorker"
worker_connections = 1000

# ============ TIMEOUTS ============

timeout = 120           # Kill worker if silent for 120s
graceful_timeout = 30   # Seconds to finish requests on SIGTERM
keepalive = 5           # Keep-alive for connections (seconds)

# ============ LOGGING ============

accesslog = "-"         # "-" = stdout
errorlog = "-"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# ============ SECURITY ============

limit_request_line = 4094
limit_request_fields = 100
limit_request_field_size = 8190

# ============ PROCESS NAMING ============

proc_name = "fastapi-app"

# ============ SERVER HOOKS ============


def on_starting(server):
    """Called before master process is initialized."""
    pass


def on_reload(server):
    """Called on SIGHUP (config reload)."""
    pass


def post_worker_init(worker):
    """Called after a worker has been initialized."""
    pass


def worker_exit(server, worker):
    """Called when a worker exits."""
    pass
