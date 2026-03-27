import asyncio
import json
from fastapi import WebSocket
from sqlalchemy.orm import Session
from ..repositories import notification_repo

# Diccionario para mantener las conexiones activas: user_id -> WebSocket
_connections: dict[int, WebSocket] = {}

async def register_ws(user_id: int, websocket: WebSocket):
    await websocket.accept()
    _connections[user_id] = websocket

def unregister_ws(user_id: int):
    if user_id in _connections:
        del _connections[user_id]

async def push(user_id: int, payload_dict: dict):
    if user_id in _connections:
        ws = _connections[user_id]
        try:
            await ws.send_text(json.dumps(payload_dict))
        except Exception:
            unregister_ws(user_id)

async def broadcast(payload_dict: dict):
    # Enviar a todos los sockets conectados
    message = json.dumps(payload_dict)
    disconnected_users = []
    
    for user_id, ws in _connections.items():
        try:
            await ws.send_text(message)
        except Exception:
            disconnected_users.append(user_id)
            
    for user_id in disconnected_users:
        unregister_ws(user_id)

def send(db: Session, user_id: int, title: str, message: str, ntype: str, related_reservation_id: int | None = None):
    # 1. Persistir en base de datos siempre
    notif = notification_repo.create(db, user_id, title, message, ntype, related_reservation_id)
    
    # 2. Intentar empujar por WebSocket si el usuario está conectado
    payload = {
        "type": "notification",
        "id": notif.id,
        "title": notif.title,
        "message": notif.message
    }
    asyncio.ensure_future(push(user_id, payload))

def get_user_notifications(db: Session, user_id: int):
    return notification_repo.get_for_user(db, user_id)