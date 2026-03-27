from pydantic import BaseModel, ConfigDict

class RoomCreate(BaseModel):
    room_number: str
    room_type: str
    floor: int
    price_per_night: float
    capacity: int
    description: str | None = None
    status: str = "available"

class RoomUpdate(BaseModel):
    room_number: str | None = None
    room_type: str | None = None
    floor: int | None = None
    price_per_night: float | None = None
    capacity: int | None = None
    description: str | None = None
    status: str | None = None

class RoomOut(BaseModel):
    id: int
    room_number: str
    room_type: str
    floor: int
    price_per_night: float
    capacity: int
    description: str | None
    status: str
    
    model_config = ConfigDict(from_attributes=True)