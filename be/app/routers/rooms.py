from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..database import get_db
from ..schemas.room import RoomCreate, RoomUpdate, RoomOut
from ..services import room_service
from .deps import get_current_user
from ..models.user import User

router = APIRouter(prefix="/rooms", tags=["rooms"])

class StatusUpdate(BaseModel):
    status: str

@router.get("/", response_model=list[RoomOut])
def get_rooms(db: Session = Depends(get_db)):
    return room_service.get_rooms(db)

@router.get("/available", response_model=list[RoomOut])
def get_available_rooms(db: Session = Depends(get_db)):
    return room_service.get_available_rooms(db)

@router.post("/", response_model=RoomOut, status_code=status.HTTP_201_CREATED)
def add_room(data: RoomCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return room_service.add_room(db, data)

@router.patch("/{room_id}", response_model=RoomOut)
def update_room(room_id: int, data: RoomUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    room = room_service.update_room(db, room_id, data)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room

@router.patch("/{room_id}/status", response_model=RoomOut)
def update_room_status(room_id: int, payload: StatusUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    room = room_service.update_room_status(db, room_id, payload.status)
    if not room:
        raise HTTPException(status_code=422, detail="Invalid status or room not found")
    return room