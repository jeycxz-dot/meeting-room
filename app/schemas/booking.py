from __future__ import annotations
import datetime

from pydantic import BaseModel

from app.models.booking import BookingStatus


class BookingCreate(BaseModel):
    room_id: int
    slot_id: int
    date: datetime.date


class BookingResponse(BaseModel):
    id: int
    user_id: int
    room_id: int
    slot_id: int
    date: datetime.date
    status: BookingStatus
    created_at: datetime.datetime
