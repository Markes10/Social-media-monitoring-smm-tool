"""
Real-time WebSocket route for live updates.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from ..state import active_connections

router = APIRouter()


async def broadcast_message(message: str):
    """Broadcast a message to all connected WebSocket clients."""
    disconnected = []
    for connection in active_connections:
        try:
            await connection.send_text(message)
        except Exception:
            disconnected.append(connection)
    for conn in disconnected:
        if conn in active_connections:
            active_connections.remove(conn)


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)

    try:
        while True:
            data = await websocket.receive_text()
            await broadcast_message(data)
    except WebSocketDisconnect:
        if websocket in active_connections:
            active_connections.remove(websocket)
