from sqlalchemy.orm import Session
from ..schemas.room import RoomCreate, RoomUpdate
from ..repositories import room_repo

def get_rooms(db: Session):
    return room_repo.get_all(db)

def get_available_rooms(db: Session):
    return room_repo.get_available(db)

def add_room(db: Session, data: RoomCreate):
    return room_repo.create(db, data.model_dump())

def update_room(db: Session, room_id: int, data: RoomUpdate):
    room = room_repo.get_by_id(db, room_id)
    if not room:
        return None
    return room_repo.update(db, room, data.model_dump(exclude_unset=True))

def update_room_status(db: Session, room_id: int, new_status: str):
    valid_statuses = ["available", "occupied", "cleaning", "maintenance"]
    if new_status not in valid_statuses:
        return None
        
    room = room_repo.get_by_id(db, room_id)
    if not room:
        return None
    return room_repo.update_status(db, room, new_status)