from __future__ import annotations

from datetime import time

from pydantic import BaseModel


class SlotResponse(BaseModel):
    id: int
    start_time: time
    end_time: time
    is_booked: bool

    model_config = {"from_attributes": True}


class RoomResponse(BaseModel):
    id: int
    name: str
    description: str | None

    model_config = {"from_attributes": True}


class RoomAvailabilityResponse(BaseModel):
    room_id: int
    room_name: str
    slots: list[SlotResponse]



class RoomAvailabilityResponse(BaseModel):
    room_id: int
    room_name: str
    slots: list[SlotResponse]
