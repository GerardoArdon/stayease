from pydantic import BaseModel, ConfigDict
from datetime import date, datetime
from typing import Literal

class ReservationCreate(BaseModel):
    room_id: int
    guest_id: int
    check_in_date: date
    check_out_date: date
    notes: str | None = None

class ReservationStatusUpdate(BaseModel):
    status: Literal["checked_in", "checked_out", "cancelled"]

class ReservationOut(BaseModel):
    id: int
    room_id: int
    guest_id: int
    staff_id: int
    check_in_date: date
    check_out_date: date
    nightly_rate: float
    total_amount: float
    status: str
    notes: str | None
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)