from datetime import date, time

from app.models.booking import Booking
from app.models.room import Room, Slot
from app.models.user import User
from app.services.auth import get_password_hash


def test_list_rooms(client, db_session):
    room = Room(name="Room A")

    db_session.add(room)
    db_session.commit()

    response = client.get("/rooms/")

    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_room_availability(client, db_session):
    room = Room(name="Room B")

    db_session.add(room)
    db_session.commit()

    slot = Slot(
        room_id=room.id,
        start_time=time(9, 0),
        end_time=time(11, 0),
    )

    db_session.add(slot)
    db_session.commit()

    response = client.get(
        f"/rooms/{room.id}/availability",
        params={"date": str(date.today())},
    )

    assert response.status_code == 200

    slots = response.json()

    assert len(slots) == 1
    assert slots[0]["is_booked"] is False


def test_rooms_availability_for_all_rooms(client, db_session):
    room_1 = Room(name="Room All 1")
    room_2 = Room(name="Room All 2")
    user = User(
        username="availability-user",
        hashed_password=get_password_hash("secret123"),
        role="employee",
    )

    db_session.add_all([room_1, room_2, user])
    db_session.commit()

    slot_1 = Slot(
        room_id=room_1.id,
        start_time=time(9, 0),
        end_time=time(11, 0),
    )
    slot_2 = Slot(
        room_id=room_2.id,
        start_time=time(13, 0),
        end_time=time(15, 0),
    )

    db_session.add_all([slot_1, slot_2])
    db_session.commit()

    booking = Booking(
        user_id=user.id,
        room_id=room_1.id,
        slot_id=slot_1.id,
        date=date.today(),
    )
    db_session.add(booking)
    db_session.commit()

    response = client.get(
        "/rooms/availability",
        params={"date": str(date.today())},
    )

    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 2

    room_1_payload = next(item for item in payload if item["room_id"] == room_1.id)
    room_2_payload = next(item for item in payload if item["room_id"] == room_2.id)

    assert room_1_payload["slots"][0]["is_booked"] is True
    assert room_2_payload["slots"][0]["is_booked"] is False


def test_room_not_found(client):
    response = client.get(
        "/rooms/999999/availability",
        params={"date": str(date.today())},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Room not found"
