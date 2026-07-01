from __future__ import annotations

import datetime
import enum

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Index, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class BookingStatus(str, enum.Enum):
    ACTIVE = "active"
    CANCELLED = "cancelled"


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (
        Index(
            "uq_active_booking_slot_per_day",
            "room_id",
            "slot_id",
            "date",
            unique=True,
            sqlite_where=text("status = 'ACTIVE'"),
            postgresql_where=text("status = 'ACTIVE'"),
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        comment="Booking identifier",
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        comment="Booking owner id",
    )

    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.id"),
        nullable=False,
        comment="Booked room id",
    )

    slot_id: Mapped[int] = mapped_column(
        ForeignKey("slots.id"),
        nullable=False,
        comment="Booked slot id",
    )

    date: Mapped[datetime.date] = mapped_column(
        Date,
        nullable=False,
        comment="Booking date",
    )

    status: Mapped[BookingStatus] = mapped_column(
        Enum(BookingStatus),
        nullable=False,
        default=BookingStatus.ACTIVE,
        comment="Booking status",
    )

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        insert_default=lambda: datetime.datetime.now(
            datetime.timezone.utc,
        ),
        comment="Creation timestamp",
    )

    user: Mapped["User"] = relationship(
        back_populates="bookings",
    )

    room: Mapped["Room"] = relationship(
        back_populates="bookings",
    )

    slot: Mapped["Slot"] = relationship(
        back_populates="bookings",
    )
