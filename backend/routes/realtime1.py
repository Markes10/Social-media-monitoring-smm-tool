from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List
from ..state import active_connections

router = APIRouter()

async def broadcast_message(message: str):
    for connection in active_connections:
        await connection.send_text(message)

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)

    try:
        while True:
            data = await websocket.receive_text()
            await broadcast_message(data)
    except WebSocketDisconnect:
        active_connections.remove(websocket)
