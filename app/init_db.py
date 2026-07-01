from datetime import time

from sqlalchemy.orm import Session

from app.database import SessionLocal, engine
from app.models.base import Base
from app.models.room import Room, Slot
from app.models.user import User, UserRole
from app.services.auth import get_password_hash


def init_db():
    """Initialize database with tables and seed data."""
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()

    try:
        if db.query(Room).first() is not None:
            return

        room1 = Room(
            name="Conference Room A",
            description="Large room with projector",
        )

        room2 = Room(
            name="Conference Room B",
            description="Medium room",
        )

        room3 = Room(
            name="Meeting Room 1",
            description="Small room for 4 people",
        )

        db.add_all([room1, room2, room3])
        db.commit()

        slots_config = [
            (time(9, 0), time(11, 0)),
            (time(11, 0), time(13, 0)),
            (time(13, 0), time(15, 0)),
            (time(15, 0), time(17, 0)),
            (time(17, 0), time(19, 0)),
        ]

        for room in [room1, room2, room3]:
            for start, end in slots_config:
                slot = Slot(
                    room_id=room.id,
                    start_time=start,
                    end_time=end,
                )
                db.add(slot)

        db.commit()

        admin = User(
            username="admin",
            hashed_password=get_password_hash("admin123"),
            role=UserRole.ADMIN,
        )

        db.add(admin)
        db.commit()

        print("Database initialized with seed data")

    finally:
        db.close()
