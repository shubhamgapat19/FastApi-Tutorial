# Phase 5 — Advanced Features

Going beyond basic CRUD — middleware, background jobs, async performance, WebSockets, and production project structure.

## Structure

```
Phase_5_Advanced_Features/
├── 01_Middleware/              → CORS, timing, logging, custom middleware
├── 02_Lifespan_Events/        → Startup/shutdown, resource management
├── 03_Background_Tasks/       → BackgroundTasks, fire-and-forget jobs
├── 04_Async_Performance/      → async vs sync, when to use which, concurrency
├── 05_WebSockets/             → Real-time, connection management, broadcasting
├── 06_Project_Structure/      → APIRouter, multi-file, settings, logging
```

## Timeline

- Week 9: Lessons 01–03 (middleware, events, background tasks)
- Week 10: Lessons 04–06 (async, WebSockets, project structure)

## Key Concepts

| Topic | Why It Matters |
|-------|---------------|
| Middleware | Runs on EVERY request (auth, logging, CORS) |
| Lifespan | Setup DB pools, close connections cleanly |
| Background Tasks | Send emails, process files without blocking response |
| Async | Handle 1000s of concurrent connections |
| WebSockets | Real-time chat, notifications, live updates |
| Project Structure | Scale from 1 file to production codebase |
