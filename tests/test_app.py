from uuid import uuid4

import pytest

from app import app, db


@pytest.fixture
def client():
    return app.test_client()


@pytest.fixture
def room(client):
    number = "TEST-" + uuid4().hex[:8]
    response = client.post("/rooms", json={
        "number": number,
        "capacity": 1
    })
    assert response.status_code == 201
    room_id = response.json["id"]
    yield room_id

    with db() as conn:
        conn.execute(
            "DELETE FROM students WHERE room_id=%s",
            (room_id,)
        )
        conn.execute(
            "DELETE FROM rooms WHERE id=%s",
            (room_id,)
        )


def test_health(client):
    assert client.get("/health").status_code == 200


def test_homepage(client):
    assert client.get("/").status_code == 200


def test_invalid_capacity(client):
    response = client.post("/rooms", json={
        "number": "INVALID",
        "capacity": 0
    })
    assert response.status_code == 400


def test_room_created(client, room):
    rooms = client.get("/rooms").json
    assert any(r["id"] == room for r in rooms)


def test_room_capacity(client, room):
    data = {
        "name": "Test Student",
        "room_id": room,
        "conditions": "2026-2027",
        "debt": 5000
    }
    assert client.post("/students", json=data).status_code == 201
    assert client.post("/students", json=data).status_code == 409

    rooms = client.get("/rooms").json
    selected = next(r for r in rooms if r["id"] == room)
    assert selected["free_beds"] == 0


def test_negative_debt(client, room):
    response = client.post("/students", json={
        "name": "Test Student",
        "room_id": room,
        "debt": -5000
    })
    assert response.status_code == 400
