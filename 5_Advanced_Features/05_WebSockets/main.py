"""
WebSocket Demo — Chat Room with Broadcasting
===============================================
Run: uvicorn main:app --reload

Test in browser: open http://localhost:8000 (has a simple chat UI)
Or use multiple browser tabs to see broadcasting in action.
"""

from datetime import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

app = FastAPI(title="WebSocket Demo")


# ============ CONNECTION MANAGER ============

class ConnectionManager:
    """Manages WebSocket connections and broadcasting."""

    def __init__(self):
        # room_id → list of (websocket, username) tuples
        self.rooms: dict[str, list[tuple[WebSocket, str]]] = {}

    async def connect(self, websocket: WebSocket, room: str, username: str):
        """Accept connection and add to room."""
        await websocket.accept()
        if room not in self.rooms:
            self.rooms[room] = []
        self.rooms[room].append((websocket, username))

    def disconnect(self, websocket: WebSocket, room: str):
        """Remove from room."""
        if room in self.rooms:
            self.rooms[room] = [(ws, name) for ws, name in self.rooms[room] if ws != websocket]
            if not self.rooms[room]:
                del self.rooms[room]

    async def broadcast(self, room: str, message: str, sender: str = "System"):
        """Send message to all connections in a room."""
        if room in self.rooms:
            timestamp = datetime.now().strftime("%H:%M:%S")
            payload = f"[{timestamp}] {sender}: {message}"
            for ws, _ in self.rooms[room]:
                await ws.send_text(payload)

    async def send_personal(self, websocket: WebSocket, message: str):
        """Send message to specific connection."""
        await websocket.send_text(message)

    def get_users(self, room: str) -> list[str]:
        """Get list of users in a room."""
        if room in self.rooms:
            return [name for _, name in self.rooms[room]]
        return []


manager = ConnectionManager()


# ============ WEBSOCKET ENDPOINTS ============

@app.websocket("/ws/{room}/{username}")
async def websocket_chat(websocket: WebSocket, room: str, username: str):
    """
    Chat room WebSocket endpoint.
    Connect: ws://localhost:8000/ws/general/shubham
    """
    await manager.connect(websocket, room, username)
    await manager.broadcast(room, f"{username} joined the room!", "System")

    try:
        while True:
            # Wait for message from this client
            data = await websocket.receive_text()

            # Handle commands
            if data.startswith("/"):
                await handle_command(websocket, room, username, data)
            else:
                # Broadcast to everyone in room
                await manager.broadcast(room, data, username)

    except WebSocketDisconnect:
        manager.disconnect(websocket, room)
        await manager.broadcast(room, f"{username} left the room.", "System")


async def handle_command(websocket: WebSocket, room: str, username: str, command: str):
    """Handle chat commands."""
    if command == "/users":
        users = manager.get_users(room)
        await manager.send_personal(websocket, f"[System] Users in {room}: {', '.join(users)}")
    elif command == "/rooms":
        rooms = list(manager.rooms.keys())
        await manager.send_personal(websocket, f"[System] Active rooms: {', '.join(rooms)}")
    elif command.startswith("/whisper "):
        parts = command.split(" ", 2)
        if len(parts) == 3:
            target_user = parts[1]
            msg = parts[2]
            # Find target in room
            for ws, name in manager.rooms.get(room, []):
                if name == target_user:
                    await manager.send_personal(ws, f"[Whisper from {username}] {msg}")
                    await manager.send_personal(websocket, f"[Whisper to {target_user}] {msg}")
                    return
            await manager.send_personal(websocket, f"[System] User '{target_user}' not found")
    else:
        await manager.send_personal(websocket, "[System] Unknown command. Try /users, /rooms, /whisper <user> <msg>")


# ============ SIMPLE ECHO WEBSOCKET ============

@app.websocket("/ws-echo")
async def websocket_echo(websocket: WebSocket):
    """Simple echo WebSocket — sends back what you send."""
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"Echo: {data}")
    except WebSocketDisconnect:
        pass


# ============ JSON WEBSOCKET ============

@app.websocket("/ws-json")
async def websocket_json(websocket: WebSocket):
    """JSON WebSocket — receives and sends JSON objects."""
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            response = {
                "received": data,
                "timestamp": datetime.now().isoformat(),
                "type": type(data).__name__,
            }
            await websocket.send_json(response)
    except WebSocketDisconnect:
        pass


# ============ HTML CHAT CLIENT ============

HTML = """
<!DOCTYPE html>
<html>
<head><title>WebSocket Chat</title></head>
<body>
    <h2>WebSocket Chat Room</h2>
    <div>
        <input id="room" value="general" placeholder="Room"> 
        <input id="username" placeholder="Your name">
        <button onclick="connect()">Connect</button>
        <button onclick="disconnect()">Disconnect</button>
    </div>
    <br>
    <div id="messages" style="border:1px solid #ccc; padding:10px; height:300px; overflow-y:scroll; font-family:monospace;"></div>
    <br>
    <input id="msg" placeholder="Type message..." onkeypress="if(event.key==='Enter')sendMsg()" style="width:300px">
    <button onclick="sendMsg()">Send</button>
    <p style="color:gray; font-size:12px">Commands: /users, /rooms, /whisper &lt;user&gt; &lt;message&gt;</p>
    <script>
        let ws = null;
        function connect() {
            const room = document.getElementById('room').value || 'general';
            const username = document.getElementById('username').value || 'anonymous';
            ws = new WebSocket(`ws://localhost:8000/ws/${room}/${username}`);
            ws.onmessage = (e) => {
                const div = document.getElementById('messages');
                div.innerHTML += e.data + '<br>';
                div.scrollTop = div.scrollHeight;
            };
            ws.onclose = () => addMsg('[Disconnected]');
            addMsg('[Connecting...]');
        }
        function disconnect() { if(ws) ws.close(); }
        function sendMsg() {
            const input = document.getElementById('msg');
            if(ws && input.value) { ws.send(input.value); input.value = ''; }
        }
        function addMsg(msg) {
            document.getElementById('messages').innerHTML += msg + '<br>';
        }
    </script>
</body>
</html>
"""


@app.get("/")
def get_chat_page():
    """Serve simple chat HTML page."""
    return HTMLResponse(HTML)
