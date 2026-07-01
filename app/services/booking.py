from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.booking import Booking, BookingStatus
from app.models.room import Slot
from app.models.user import User, UserRole
from app.schemas.booking import BookingCreate


def create_booking(
    db: Session,
    user: User,
    booking_in: BookingCreate,
) -> Booking:
    if booking_in.date < date.today():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot book in the past",
        )

    slot: Slot | None = db.get(
        Slot,
        booking_in.slot_id,
    )

    if slot is None or slot.room_id != booking_in.room_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Slot not found for this room",
        )

    existing: Booking | None = (
        db.query(Booking)
        .filter(
            Booking.room_id == booking_in.room_id,
            Booking.slot_id == booking_in.slot_id,
            Booking.date == booking_in.date,
            Booking.status == BookingStatus.ACTIVE,
        )
        .first()
    )

    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This slot is already booked",
        )

    booking = Booking(
        user_id=user.id,
        room_id=booking_in.room_id,
        slot_id=booking_in.slot_id,
        date=booking_in.date,
    )

    db.add(booking)

    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This slot is already booked",
        ) from error

    db.refresh(booking)

    return booking


def cancel_booking(
    db: Session,
    user: User,
    booking_id: int,
) -> Booking:
    booking: Booking | None = db.get(
        Booking,
        booking_id,
    )

    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found",
        )

    if user.role != UserRole.ADMIN and booking.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not allowed to cancel this booking",
        )

    if booking.status == BookingStatus.CANCELLED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking already cancelled",
        )

    booking.status = BookingStatus.CANCELLED

    db.commit()
    db.refresh(booking)

    return booking
