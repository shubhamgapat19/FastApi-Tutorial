"""
Sample app for Gunicorn demo.
Run: gunicorn app.main:app -c gunicorn.conf.py
"""

import os

from fastapi import FastAPI

app = FastAPI(title="Gunicorn Demo")


@app.get("/")
def root():
    return {
        "message": "served by gunicorn + uvicorn",
        "pid": os.getpid(),  # shows which worker handled request
    }


@app.get("/health")
def health():
    return {"status": "healthy", "worker_pid": os.getpid()}
