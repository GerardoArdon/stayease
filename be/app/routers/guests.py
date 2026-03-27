from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..schemas.guest import GuestCreate, GuestOut
from ..services import guest_service
from .deps import get_current_user
from ..models.user import User

router = APIRouter(prefix="/guests", tags=["guests"])

@router.get("/", response_model=list[GuestOut])
def get_guests(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return guest_service.get_guests(db)

@router.get("/{guest_id}", response_model=GuestOut)
def get_guest(guest_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    guest = guest_service.get_guest(db, guest_id)
    if not guest:
        raise HTTPException(status_code=404, detail="Guest not found")
    return guest

@router.post("/", response_model=GuestOut, status_code=status.HTTP_201_CREATED)
def add_guest(data: GuestCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    guest = guest_service.add_guest(db, data)
    if not guest:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="A guest with that email already exists")
    return guest