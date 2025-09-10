from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from ..models.state import state

router = APIRouter()


@router.websocket("/ws/live")
async def ws_live(ws: WebSocket):
    await ws.accept()
    state.ws_clients.add(ws)
    try:
        while True:
            # Keep-alive: we don't require incoming messages
            await ws.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        state.ws_clients.discard(ws)
