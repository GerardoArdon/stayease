from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from jose import JWTError
from ..services import auth_service, notification_service

router = APIRouter(prefix="/ws", tags=["websockets"])

@router.websocket("/notifications")
async def websocket_endpoint(websocket: WebSocket, token: str = Query(...)):
    try:
        # Extraemos el user_id del token que viene en la URL
        token_data = auth_service.decode_token(token)
        user_id = token_data.user_id
    except JWTError:
        await websocket.close(code=1008)
        return

    # Si todo está bien, registramos la conexión
    await notification_service.register_ws(user_id, websocket)
    try:
        while True:
            # Mantenemos vivo el socket recibiendo texto, aunque lo descartemos
            _ = await websocket.receive_text()
    except WebSocketDisconnect:
        notification_service.unregister_ws(user_id)