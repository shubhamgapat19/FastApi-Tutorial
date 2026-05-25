"""
Tests with real database (in-memory SQLite + rollback)
=======================================================
Run: pytest test_notes.py -v

Each test is isolated — data from one test doesn't leak into another.
"""


def test_create_note(client):
    response = client.post(
        "/notes/", json={"title": "First Note", "content": "Hello world"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "First Note"
    assert data["id"] == 1


def test_list_notes_empty(client):
    """Fresh DB per test — no notes exist."""
    response = client.get("/notes/")
    assert response.status_code == 200
    assert response.json() == []


def test_list_notes_after_create(client):
    client.post("/notes/", json={"title": "Note A", "content": "aaa"})
    client.post("/notes/", json={"title": "Note B", "content": "bbb"})

    response = client.get("/notes/")
    assert len(response.json()) == 2


def test_get_note(client):
    create_resp = client.post("/notes/", json={"title": "Get Me", "content": "x"})
    note_id = create_resp.json()["id"]

    response = client.get(f"/notes/{note_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Get Me"


def test_get_note_not_found(client):
    response = client.get("/notes/999")
    assert response.status_code == 404


def test_delete_note(client):
    create_resp = client.post(
        "/notes/", json={"title": "Delete Me", "content": "bye"}
    )
    note_id = create_resp.json()["id"]

    response = client.delete(f"/notes/{note_id}")
    assert response.status_code == 204

    # Verify gone
    response = client.get(f"/notes/{note_id}")
    assert response.status_code == 404


def test_delete_note_not_found(client):
    response = client.delete("/notes/999")
    assert response.status_code == 404


def test_isolation_proof(client):
    """
    This test proves isolation: even though other tests created notes,
    this test sees an empty database because of transaction rollback.
    """
    response = client.get("/notes/")
    assert response.json() == []
