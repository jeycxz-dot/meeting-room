from __future__ import annotations
from datetime import time

from sqlalchemy import ForeignKey, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        comment="Room identifier",
    )

    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        comment="Room name",
    )

    description: Mapped[str | None] = mapped_column(
        String(255),
        default=None,
        comment="Room description",
    )

    slots: Mapped[list["Slot"]] = relationship(
        back_populates="room",
    )

    bookings: Mapped[list["Booking"]] = relationship(
        back_populates="room",
    )


class Slot(Base):
    __tablename__ = "slots"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        comment="Slot identifier",
    )

    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.id"),
        nullable=False,
        comment="Room id",
    )

    start_time: Mapped[time] = mapped_column(
        Time,
        nullable=False,
        comment="Slot start time",
    )

    end_time: Mapped[time] = mapped_column(
        Time,
        nullable=False,
        comment="Slot end time",
    )

    room: Mapped["Room"] = relationship(
        back_populates="slots",
    )

    bookings: Mapped[list["Booking"]] = relationship(
        back_populates="slot",
    )
