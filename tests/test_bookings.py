from datetime import date, time

from app.models.booking import BookingStatus
from app.models.room import Room, Slot
from app.models.user import User
from app.services.auth import get_password_hash


def test_create_booking(client, db_session):
    user = User(
        username="emp",
        hashed_password=get_password_hash("pass"),
        role="employee",
    )
    db_session.add(user)

    room = Room(name="Room A")
    db_session.add(room)
    db_session.commit()

    slot = Slot(
        room_id=room.id,
        start_time=time(9, 0),
        end_time=time(11, 0),
    )
    db_session.add(slot)
    db_session.commit()

    token_resp = client.post(
        "/auth/token",
        data={
            "username": "emp",
            "password": "pass",
        },
    )

    token = token_resp.json()["access_token"]

    response = client.post(
        "/bookings/",
        json={
            "room_id": room.id,
            "slot_id": slot.id,
            "date": str(date.today()),
        },
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 201
    assert response.json()["status"] == "active"

    response = client.post(
        "/bookings/",
        json={
            "room_id": room.id,
            "slot_id": slot.id,
            "date": str(date.today()),
        },
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 409


def test_user_cannot_cancel_foreign_booking(
    client,
    db_session,
):
    employee_1 = User(
        username="employee1",
        hashed_password=get_password_hash("pass123"),
        role="employee",
    )

    employee_2 = User(
        username="employee2",
        hashed_password=get_password_hash("pass123"),
        role="employee",
    )

    db_session.add(employee_1)
    db_session.add(employee_2)
    db_session.commit()

    room = Room(name="Room Foreign")
    db_session.add(room)
    db_session.commit()

    slot = Slot(
        room_id=room.id,
        start_time=time(9, 0),
        end_time=time(11, 0),
    )

    db_session.add(slot)
    db_session.commit()

    token_1 = client.post(
        "/auth/token",
        data={
            "username": "employee1",
            "password": "pass123",
        },
    ).json()["access_token"]

    token_2 = client.post(
        "/auth/token",
        data={
            "username": "employee2",
            "password": "pass123",
        },
    ).json()["access_token"]

    booking_response = client.post(
        "/bookings/",
        json={
            "room_id": room.id,
            "slot_id": slot.id,
            "date": str(date.today()),
        },
        headers={
            "Authorization": f"Bearer {token_1}",
        },
    )

    booking_id = booking_response.json()["id"]

    response = client.delete(
        f"/bookings/{booking_id}",
        headers={
            "Authorization": f"Bearer {token_2}",
        },
    )

    assert response.status_code == 403


def test_admin_can_cancel_foreign_booking(
    client,
    db_session,
):
    employee = User(
        username="employee_admin_test",
        hashed_password=get_password_hash("pass123"),
        role="employee",
    )

    admin = User(
        username="admin_admin_test",
        hashed_password=get_password_hash("pass123"),
        role="admin",
    )

    db_session.add(employee)
    db_session.add(admin)
    db_session.commit()

    room = Room(name="Room Admin")
    db_session.add(room)
    db_session.commit()

    slot = Slot(
        room_id=room.id,
        start_time=time(13, 0),
        end_time=time(15, 0),
    )

    db_session.add(slot)
    db_session.commit()

    employee_token = client.post(
        "/auth/token",
        data={
            "username": "employee_admin_test",
            "password": "pass123",
        },
    ).json()["access_token"]

    admin_token = client.post(
        "/auth/token",
        data={
            "username": "admin_admin_test",
            "password": "pass123",
        },
    ).json()["access_token"]

    booking_response = client.post(
        "/bookings/",
        json={
            "room_id": room.id,
            "slot_id": slot.id,
            "date": str(date.today()),
        },
        headers={
            "Authorization": f"Bearer {employee_token}",
        },
    )

    booking_id = booking_response.json()["id"]

    response = client.delete(
        f"/bookings/{booking_id}",
        headers={
            "Authorization": f"Bearer {admin_token}",
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == BookingStatus.CANCELLED.value
