from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..schemas.reservation import ReservationCreate, ReservationOut, ReservationStatusUpdate
from ..services import reservation_service
from .deps import get_current_user
from ..models.user import User

router = APIRouter(prefix="/reservations", tags=["reservations"])

@router.post("/", response_model=ReservationOut, status_code=status.HTTP_201_CREATED)
async def create_reservation(data: ReservationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reservation = reservation_service.create_reservation(db, current_user.id, data)
    if not reservation:
        raise HTTPException(status_code=422, detail="Room unavailable or guest not found")
    return reservation

@router.get("/mine", response_model=list[ReservationOut])
def get_my_reservations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return reservation_service.get_my_reservations(db, current_user.id)

@router.get("/", response_model=list[ReservationOut])
def get_all_reservations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return reservation_service.get_all_reservations(db)

@router.patch("/{reservation_id}/status", response_model=ReservationOut)
async def update_reservation_status(reservation_id: int, payload: ReservationStatusUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reservation = reservation_service.update_reservation_status(db, reservation_id, current_user.id, payload.status)
    if not reservation:
        raise HTTPException(status_code=422, detail="Invalid status transition")
    return reservation