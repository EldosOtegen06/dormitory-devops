import os

import psycopg
from flask import Flask, jsonify, request, render_template
from psycopg.rows import dict_row

app = Flask(__name__)


def db():
    return psycopg.connect(
        os.environ["DATABASE_URL"], row_factory=dict_row
    )


def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS rooms (
                id SERIAL PRIMARY KEY,
                number TEXT UNIQUE NOT NULL,
                capacity INTEGER NOT NULL CHECK (capacity > 0)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                room_id INTEGER REFERENCES rooms(id),
                conditions TEXT NOT NULL,
                debt INTEGER DEFAULT 0 CHECK (debt >= 0)
            )
        """)


@app.get("/health")
def health():
    try:
        with db() as conn:
            conn.execute("SELECT 1")
        return jsonify(status="healthy")
    except psycopg.Error:
        return jsonify(status="unhealthy"), 503


@app.get("/rooms")
def rooms():
    with db() as conn:
        result = conn.execute("""
            SELECT r.id, r.number, r.capacity,
                   COUNT(s.id) AS occupied,
                   r.capacity - COUNT(s.id) AS free_beds
            FROM rooms r
            LEFT JOIN students s ON r.id = s.room_id
            GROUP BY r.id ORDER BY r.id
        """).fetchall()
    return jsonify(result)


@app.post("/rooms")
def add_room():
    data = request.get_json()
    number = str(data.get("number", "")).strip()
    capacity = data.get("capacity")

    if not number or type(capacity) is not int or capacity < 1:
        return jsonify(error="Invalid room data"), 400

    with db() as conn:
        room = conn.execute("""
            INSERT INTO rooms (number, capacity)
            VALUES (%s, %s)
            ON CONFLICT (number) DO NOTHING
            RETURNING id
        """, (number, capacity)).fetchone()

    if not room:
        return jsonify(error="Room already exists"), 409
    return jsonify(room), 201


@app.get("/students")
def students():
    with db() as conn:
        result = conn.execute("""
            SELECT s.*, r.number AS room_number
            FROM students s JOIN rooms r ON r.id = s.room_id
            ORDER BY s.id
        """).fetchall()
    return jsonify(result)


@app.post("/students")
def add_student():
    data = request.get_json()
    name = str(data.get("name", "")).strip()
    room_id = data.get("room_id")
    debt = data.get("debt", 0)
    conditions = str(data.get("conditions", "Standard"))

    if not name or type(room_id) is not int:
        return jsonify(error="Invalid student data"), 400
    if type(debt) is not int or debt < 0:
        return jsonify(error="Invalid debt"), 400

    with db() as conn:
        room = conn.execute(
            "SELECT * FROM rooms WHERE id=%s FOR UPDATE",
            (room_id,)
        ).fetchone()

        if not room:
            return jsonify(error="Room not found"), 404

        count = conn.execute(
            "SELECT COUNT(*) AS n FROM students WHERE room_id=%s",
            (room_id,)
        ).fetchone()["n"]

        if count >= room["capacity"]:
            return jsonify(error="Room is full"), 409

        student = conn.execute("""
            INSERT INTO students (name, room_id, conditions, debt)
            VALUES (%s, %s, %s, %s) RETURNING id
        """, (name, room_id, conditions, debt)).fetchone()

    return jsonify(student), 201


@app.get("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
