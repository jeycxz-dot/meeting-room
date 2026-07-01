from datetime import date, time

from app.models.room import Room, Slot
from app.models.user import User, UserRole
from app.services.auth import get_password_hash


def _register_user(client, username: str, role: str = "employee") -> str:
    client.post(
        "/auth/register",
        json={
            "username": username,
            "password": "secret123",
            "role": role,
        },
    )
    response = client.post(
        "/auth/token",
        data={
            "username": username,
            "password": "secret123",
        },
    )
    return response.json()["access_token"]


def _create_room_with_slot(db_session, room_name: str) -> tuple[Room, Slot]:
    room = Room(name=room_name)
    db_session.add(room)
    db_session.commit()

    slot = Slot(
        room_id=room.id,
        start_time=time(9, 0),
        end_time=time(11, 0),
    )
    db_session.add(slot)
    db_session.commit()

    return room, slot


def test_booking_lifecycle_and_permissions(client, db_session):
    employee_token = _register_user(client, "integration-employee")
    other_employee_token = _register_user(client, "integration-other")
    admin_token = _register_user(client, "integration-admin", UserRole.ADMIN.value)
    room, slot = _create_room_with_slot(db_session, "Integration Room")

    create_response = client.post(
        "/bookings/",
        json={
            "room_id": room.id,
            "slot_id": slot.id,
            "date": str(date.today()),
        },
        headers={"Authorization": f"Bearer {employee_token}"},
    )

    assert create_response.status_code == 201
    booking_id = create_response.json()["id"]

    duplicate_response = client.post(
        "/bookings/",
        json={
            "room_id": room.id,
            "slot_id": slot.id,
            "date": str(date.today()),
        },
        headers={"Authorization": f"Bearer {other_employee_token}"},
    )

    assert duplicate_response.status_code == 409

    forbidden_cancel_response = client.delete(
        f"/bookings/{booking_id}",
        headers={"Authorization": f"Bearer {other_employee_token}"},
    )

    assert forbidden_cancel_response.status_code == 403

    admin_cancel_response = client.delete(
        f"/bookings/{booking_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert admin_cancel_response.status_code == 200
    assert admin_cancel_response.json()["status"] == "cancelled"


def test_all_rooms_availability_integration(client, db_session):
    user = User(
        username="integration-availability-user",
        hashed_password=get_password_hash("secret123"),
        role=UserRole.EMPLOYEE,
    )
    db_session.add(user)
    db_session.commit()

    room_1, slot_1 = _create_room_with_slot(db_session, "Integration All Room 1")
    room_2, _ = _create_room_with_slot(db_session, "Integration All Room 2")

    token = _register_user(client, "integration-availability-auth")
    client.post(
        "/bookings/",
        json={
            "room_id": room_1.id,
            "slot_id": slot_1.id,
            "date": str(date.today()),
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    response = client.get(
        "/rooms/availability",
        params={"date": str(date.today())},
    )

    assert response.status_code == 200
    payload = response.json()
    room_1_payload = next(item for item in payload if item["room_id"] == room_1.id)
    room_2_payload = next(item for item in payload if item["room_id"] == room_2.id)

    assert room_1_payload["slots"][0]["is_booked"] is True
    assert room_2_payload["slots"][0]["is_booked"] is False
