"""
OCS IITH Room Booking System
Author: Deepika V
Tech Stack: Python + Flask + SQLite
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from database import db, User, Block, Room, Booking
from auth import login_required, admin_required
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "ocs_iith_secret_2024_deepika"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///ocs_booking.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# ─────────────────────────────────────────────
# AUTH ROUTES
# ─────────────────────────────────────────────

@app.route("/", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        user = User.query.filter_by(username=username, is_active=True).first()
        if user and user.check_password(password):
            session["user_id"] = user.id
            session["role"] = user.role
            session["name"] = user.full_name
            flash(f"Welcome back, {user.full_name}!", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid credentials or account disabled.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


# ─────────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────────

@app.route("/dashboard")
@login_required
def dashboard():
    user_id = session["user_id"]
    role = session["role"]
    upcoming = (
        Booking.query.filter(
            Booking.booking_date >= datetime.today().date(),
            Booking.status == "confirmed",
            *([Booking.user_id == user_id] if role != "admin" else [])
        )
        .order_by(Booking.booking_date, Booking.start_time)
        .limit(5)
        .all()
    )
    total_rooms = Room.query.filter_by(is_available=True).count()
    total_bookings = Booking.query.filter_by(status="confirmed").count()
    return render_template(
        "dashboard.html",
        upcoming=upcoming,
        total_rooms=total_rooms,
        total_bookings=total_bookings,
    )


# ─────────────────────────────────────────────
# BOOKING ROUTES
# ─────────────────────────────────────────────

@app.route("/book", methods=["GET", "POST"])
@login_required
def book_room():
    blocks = Block.query.order_by(Block.name).all()
    purposes = ["Online Assessment (OA)", "Interview", "Pre-Placement Talk (PPT)"]

    if request.method == "POST":
        date_str     = request.form.get("date")
        start_str    = request.form.get("start_time")
        end_str      = request.form.get("end_time")
        purpose      = request.form.get("purpose")
        participants = int(request.form.get("participants", 0))
        room_id      = request.form.get("room_id")

        # ── Basic validation ──
        if not all([date_str, start_str, end_str, purpose, participants, room_id]):
            flash("All fields are required.", "error")
            return redirect(url_for("book_room"))

        booking_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        start_time   = datetime.strptime(start_str, "%H:%M").time()
        end_time     = datetime.strptime(end_str, "%H:%M").time()

        if end_time <= start_time:
            flash("End time must be after start time.", "error")
            return redirect(url_for("book_room"))

        if booking_date < datetime.today().date():
            flash("Cannot book a room in the past.", "error")
            return redirect(url_for("book_room"))

        room = Room.query.get(room_id)
        if not room or not room.is_available:
            flash("Selected room is not available.", "error")
            return redirect(url_for("book_room"))

        if participants > room.capacity:
            flash(f"Room capacity ({room.capacity}) is less than expected participants ({participants}).", "error")
            return redirect(url_for("book_room"))

        # ── Conflict check ──
        conflict = Booking.query.filter(
            Booking.room_id == room_id,
            Booking.booking_date == booking_date,
            Booking.status == "confirmed",
            Booking.start_time < end_time,
            Booking.end_time > start_time,
        ).first()

        if conflict:
            flash(f"Room already booked from {conflict.start_time.strftime('%H:%M')} to {conflict.end_time.strftime('%H:%M')} on that date.", "error")
            return redirect(url_for("book_room"))

        # ── Save booking ──
        new_booking = Booking(
            user_id=session["user_id"],
            room_id=room_id,
            booking_date=booking_date,
            start_time=start_time,
            end_time=end_time,
            purpose=purpose,
            participants=participants,
            status="confirmed",
        )
        db.session.add(new_booking)
        db.session.commit()
        flash(f"Booking confirmed for {room.room_number} on {date_str}!", "success")
        return redirect(url_for("my_bookings"))

    return render_template("book_room.html", blocks=blocks, purposes=purposes)


@app.route("/api/rooms")
@login_required
def get_rooms():
    """AJAX: return rooms filtered by block, date, time, capacity."""
    block_id     = request.args.get("block_id")
    date_str     = request.args.get("date")
    start_str    = request.args.get("start_time")
    end_str      = request.args.get("end_time")
    participants = int(request.args.get("participants", 0))

    rooms = Room.query.filter_by(block_id=block_id, is_available=True).filter(
        Room.capacity >= participants
    ).all()

    available = []
    for room in rooms:
        if date_str and start_str and end_str:
            start_time = datetime.strptime(start_str, "%H:%M").time()
            end_time   = datetime.strptime(end_str, "%H:%M").time()
            booking_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            conflict = Booking.query.filter(
                Booking.room_id == room.id,
                Booking.booking_date == booking_date,
                Booking.status == "confirmed",
                Booking.start_time < end_time,
                Booking.end_time > start_time,
            ).first()
            if conflict:
                continue
        available.append({"id": room.id, "name": room.room_number, "capacity": room.capacity})

    return jsonify(available)


@app.route("/my-bookings")
@login_required
def my_bookings():
    role = session["role"]
    if role == "admin":
        bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    else:
        bookings = Booking.query.filter_by(user_id=session["user_id"]).order_by(
            Booking.booking_date.desc()
        ).all()
    return render_template("my_bookings.html", bookings=bookings)


@app.route("/cancel-booking/<int:booking_id>")
@login_required
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if session["role"] != "admin" and booking.user_id != session["user_id"]:
        flash("You cannot cancel someone else's booking.", "error")
        return redirect(url_for("my_bookings"))
    booking.status = "cancelled"
    db.session.commit()
    flash("Booking cancelled successfully.", "info")
    return redirect(url_for("my_bookings"))


# ─────────────────────────────────────────────
# ADMIN ROUTES
# ─────────────────────────────────────────────

@app.route("/admin/users", methods=["GET", "POST"])
@admin_required
def admin_users():
    if request.method == "POST":
        action = request.form.get("action")

        if action == "create":
            username  = request.form.get("username", "").strip()
            full_name = request.form.get("full_name", "").strip()
            password  = request.form.get("password", "").strip()
            role      = request.form.get("role", "core_member")

            if User.query.filter_by(username=username).first():
                flash("Username already exists.", "error")
            else:
                user = User(username=username, full_name=full_name, role=role)
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                flash(f"User '{full_name}' created successfully.", "success")

        elif action == "toggle":
            uid  = request.form.get("user_id")
            user = User.query.get(uid)
            if user and user.role != "admin":
                user.is_active = not user.is_active
                db.session.commit()
                status = "activated" if user.is_active else "deactivated"
                flash(f"User '{user.full_name}' {status}.", "info")

        elif action == "delete":
            uid  = request.form.get("user_id")
            user = User.query.get(uid)
            if user and user.role != "admin":
                db.session.delete(user)
                db.session.commit()
                flash("User deleted.", "info")

    users = User.query.order_by(User.full_name).all()
    return render_template("admin_users.html", users=users)


@app.route("/admin/rooms", methods=["GET", "POST"])
@admin_required
def admin_rooms():
    blocks = Block.query.order_by(Block.name).all()

    if request.method == "POST":
        action = request.form.get("action")

        if action == "add_block":
            name = request.form.get("block_name", "").strip()
            if not Block.query.filter_by(name=name).first():
                db.session.add(Block(name=name))
                db.session.commit()
                flash(f"Block '{name}' added.", "success")

        elif action == "add_room":
            block_id    = request.form.get("block_id")
            room_number = request.form.get("room_number", "").strip()
            capacity    = int(request.form.get("capacity", 0))
            notes       = request.form.get("notes", "").strip()
            db.session.add(Room(block_id=block_id, room_number=room_number,
                                capacity=capacity, notes=notes))
            db.session.commit()
            flash(f"Room '{room_number}' added.", "success")

        elif action == "toggle_room":
            room = Room.query.get(request.form.get("room_id"))
            if room:
                room.is_available = not room.is_available
                db.session.commit()
                flash(f"Room '{room.room_number}' status updated.", "info")

        return redirect(url_for("admin_rooms"))

    rooms = Room.query.order_by(Room.block_id, Room.room_number).all()
    return render_template("admin_rooms.html", blocks=blocks, rooms=rooms)


# ─────────────────────────────────────────────
# APP INIT
# ─────────────────────────────────────────────

def init_db():
    """Create tables and seed admin + room data."""
    from seed_data import seed_all
    db.create_all()
    seed_all()


if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(debug=True, port=5000)
