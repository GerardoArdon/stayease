from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from jose import JWTError
from ..services import auth_service, notification_service

router = APIRouter(prefix="/ws", tags=["websockets"])

@router.websocket("/notifications")
async def websocket_endpoint(websocket: WebSocket, token: str = Query(...)):
    try:
        token_data = auth_service.decode_token(token)
        user_id = token_data.user_id
    except JWTError:
        await websocket.close(code=1008)
        return

    await notification_service.register_ws(user_id, websocket)
    try:
        while True:
            _ = await websocket.receive_text()
    except WebSocketDisconnect:
        notification_service.unregister_ws(user_id)