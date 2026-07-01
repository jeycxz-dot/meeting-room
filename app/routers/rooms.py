from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.booking import Booking, BookingStatus
from app.models.room import Room, Slot
from app.schemas.room import (
    RoomAvailabilityResponse,
    RoomResponse,
    SlotResponse,
)

router = APIRouter(
    prefix="/rooms",
    tags=["rooms"],
)


def _build_slot_responses(
    slots: list[Slot],
    booked_slot_ids: set[int],
) -> list[SlotResponse]:
    return [
        SlotResponse(
            id=slot.id,
            start_time=slot.start_time,
            end_time=slot.end_time,
            is_booked=slot.id in booked_slot_ids,
        )
        for slot in slots
    ]


@router.get(
    "/",
    response_model=list[RoomResponse],
)
def list_rooms(
    db: Session = Depends(get_db),
) -> list[RoomResponse]:
    return db.query(Room).all()


@router.get(
    "/availability",
    response_model=list[RoomAvailabilityResponse],
)
def rooms_availability(
    date: date = Query(...),
    db: Session = Depends(get_db),
) -> list[RoomAvailabilityResponse]:
    rooms: list[Room] = db.query(Room).all()
    slots: list[Slot] = db.query(Slot).all()
    active_bookings = (
        db.query(Booking)
        .filter(
            Booking.date == date,
            Booking.status == BookingStatus.ACTIVE,
        )
        .all()
    )

    booked_slot_ids = {booking.slot_id for booking in active_bookings}
    slots_by_room_id: dict[int, list[Slot]] = {}

    for slot in slots:
        slots_by_room_id.setdefault(slot.room_id, []).append(slot)

    return [
        RoomAvailabilityResponse(
            room_id=room.id,
            room_name=room.name,
            slots=_build_slot_responses(
                slots_by_room_id.get(room.id, []),
                booked_slot_ids,
            ),
        )
        for room in rooms
    ]


@router.get(
    "/{room_id}/availability",
    response_model=list[SlotResponse],
)
def room_availability(
    room_id: int,
    date: date = Query(...),
    db: Session = Depends(get_db),
) -> list[SlotResponse]:
    room: Room | None = db.get(
        Room,
        room_id,
    )

    if room is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found",
        )

    slots: list[Slot] = db.query(Slot).filter(Slot.room_id == room_id).all()
    active_bookings = (
        db.query(Booking)
        .filter(
            Booking.room_id == room_id,
            Booking.date == date,
            Booking.status == BookingStatus.ACTIVE,
        )
        .all()
    )

    booked_slot_ids = {booking.slot_id for booking in active_bookings}
    return _build_slot_responses(slots, booked_slot_ids)
