import asyncio
from sqlalchemy.orm import Session
from ..schemas.reservation import ReservationCreate
from ..repositories import reservation_repo, room_repo, guest_repo
from . import notification_service

def create_reservation(db: Session, staff_id: int, data: ReservationCreate):
    room = room_repo.get_by_id(db, data.room_id)
    if not room or room.status != "available":
        return None
        
    guest = guest_repo.get_by_id(db, data.guest_id)
    if not guest:
        return None
        
    reservation = reservation_repo.create(
        db, 
        room_id=room.id, 
        guest_id=guest.id, 
        staff_id=staff_id, 
        check_in_date=data.check_in_date, 
        check_out_date=data.check_out_date,
        nightly_rate=room.price_per_night,
        notes=data.notes
    )
    
    room_repo.update_status(db, room, "occupied")
    notification_service.send(db, staff_id, "Reserva Creada", f"Reserva {reservation.id} creada para {guest.full_name}", "reservation_created", reservation.id)
    
    return reservation

def get_my_reservations(db: Session, staff_id: int):
    return reservation_repo.get_by_staff(db, staff_id)

def get_all_reservations(db: Session):
    return reservation_repo.get_all(db)

def update_reservation_status(db: Session, reservation_id: int, requesting_user_id: int, new_status: str):
    reservation = reservation_repo.get_by_id(db, reservation_id)
    if not reservation:
        return None
        
    # Validar transiciones
    current = reservation.status
    valid = False
    if current == "confirmed" and new_status in ["checked_in", "cancelled"]:
        valid = True
    elif current == "checked_in" and new_status == "checked_out":
        valid = True
        
    if not valid:
        return None
        
    reservation = reservation_repo.update_status(db, reservation, new_status)
    room = room_repo.get_by_id(db, reservation.room_id)
    
    if new_status == "checked_in":
        room_repo.update_status(db, room, "occupied")
        notification_service.send(db, requesting_user_id, "Check-In Exitoso", f"Huésped ingresó a la habitación {room.room_number}", "guest_checked_in", reservation.id)
        
    elif new_status == "checked_out":
        room_repo.update_status(db, room, "cleaning")
        
        # Broadcast a todos los dashboards para actualizar la tarjeta de la habitación
        payload = {
            "type": "room_status_update",
            "room_id": room.id,
            "room_number": room.room_number,
            "new_status": "cleaning"
        }
        asyncio.ensure_future(notification_service.broadcast(payload))
        
        notification_service.send(db, requesting_user_id, "Check-Out Exitoso", f"Habitación {room.room_number} requiere limpieza", "guest_checked_out", reservation.id)
        
    elif new_status == "cancelled":
        room_repo.update_status(db, room, "available")
        notification_service.send(db, requesting_user_id, "Reserva Cancelada", f"La reserva {reservation.id} ha sido cancelada", "reservation_cancelled", reservation.id)
        
    return reservation