"""
Async App — endpoints that do real async work
===============================================
"""

import asyncio

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Async TestClient Demo")

# ============ FAKE ASYNC DB ============

_notes_store: dict[int, dict] = {}
_next_id = 1


async def async_get_all_notes() -> list[dict]:
    """Simulate async DB query."""
    await asyncio.sleep(0.01)  # simulate I/O
    return list(_notes_store.values())


async def async_create_note(title: str, content: str) -> dict:
    """Simulate async DB insert."""
    global _next_id
    await asyncio.sleep(0.01)
    note = {"id": _next_id, "title": title, "content": content}
    _notes_store[_next_id] = note
    _next_id += 1
    return note


async def async_get_note(note_id: int) -> dict | None:
    await asyncio.sleep(0.01)
    return _notes_store.get(note_id)


# ============ SCHEMAS ============


class NoteCreate(BaseModel):
    title: str
    content: str = ""


class NoteResponse(BaseModel):
    id: int
    title: str
    content: str


# ============ ASYNC ENDPOINTS ============


@app.get("/")
async def root():
    return {"message": "async app"}


@app.get("/notes/", response_model=list[NoteResponse])
async def list_notes():
    notes = await async_get_all_notes()
    return notes


@app.post("/notes/", response_model=NoteResponse, status_code=201)
async def create_note(note: NoteCreate):
    created = await async_create_note(title=note.title, content=note.content)
    return created


@app.get("/notes/{note_id}", response_model=NoteResponse)
async def get_note(note_id: int):
    note = await async_get_note(note_id)
    if not note:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="Note not found")
    return note


def reset_store():
    """Helper for tests to reset state."""
    global _next_id
    _notes_store.clear()
    _next_id = 1
