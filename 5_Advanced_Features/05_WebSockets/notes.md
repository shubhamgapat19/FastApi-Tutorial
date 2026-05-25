# WebSockets

WebSockets = persistent two-way connection between client and server. Unlike HTTP (request→response→done), WebSocket stays open for real-time communication.

## HTTP vs WebSocket

```
HTTP:    Client --request→ Server --response→ Client (connection closes)
WebSocket: Client ←——— persistent connection ———→ Server (stays open)
```

## When to Use WebSockets

- Chat applications
- Live notifications
- Real-time dashboards
- Collaborative editing
- Live sports scores
- Stock price tickers
- Multiplayer games

## Basic WebSocket Endpoint

```python
from fastapi import WebSocket

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()  # Accept the connection
    while True:
        data = await websocket.receive_text()  # Wait for message
        await websocket.send_text(f"Echo: {data}")  # Send back
```

## Connection Lifecycle

```
1. Client connects → websocket.accept()
2. Loop: receive message → process → send response
3. Client disconnects → WebSocketDisconnect exception
4. Clean up
```

## Handling Disconnection

```python
from fastapi import WebSocketDisconnect

@app.websocket("/ws")
async def ws(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"Got: {data}")
    except WebSocketDisconnect:
        print("Client disconnected")
```

## Connection Manager (for broadcasting)

```python
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)
```

## Message Types

```python
# Text
await websocket.send_text("hello")
data = await websocket.receive_text()

# JSON
await websocket.send_json({"type": "update", "data": [1, 2, 3]})
data = await websocket.receive_json()

# Binary
await websocket.send_bytes(b"\x00\x01\x02")
data = await websocket.receive_bytes()
```

## WebSocket with Path/Query Parameters

```python
@app.websocket("/ws/{room_id}")
async def ws_room(websocket: WebSocket, room_id: str, token: str | None = None):
    if not verify_token(token):
        await websocket.close(code=4001)
        return
    await websocket.accept()
    ...
```

## Key Takeaways

- WebSocket = persistent bidirectional connection
- `await websocket.accept()` to start
- Use `try/except WebSocketDisconnect` to handle client leaving
- ConnectionManager pattern for broadcasting to multiple clients
- Can send text, JSON, or bytes
- Path parameters work for rooms/channels
- Authentication via query params or first message (no headers after handshake)
