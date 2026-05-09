"""
database.py — SQLAlchemy models for OCS IITH Room Booking System
"""

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id         = db.Column(db.Integer, primary_key=True)
    username   = db.Column(db.String(50), unique=True, nullable=False)
    full_name  = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role       = db.Column(db.String(20), default="core_member")  # admin | core_member | viewer
    is_active  = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    bookings   = db.relationship("Booking", backref="user", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"


class Block(db.Model):
    __tablename__ = "blocks"

    id    = db.Column(db.Integer, primary_key=True)
    name  = db.Column(db.String(50), unique=True, nullable=False)
    rooms = db.relationship("Room", backref="block", lazy=True)

    def __repr__(self):
        return f"<Block {self.name}>"


class Room(db.Model):
    __tablename__ = "rooms"

    id           = db.Column(db.Integer, primary_key=True)
    block_id     = db.Column(db.Integer, db.ForeignKey("blocks.id"), nullable=False)
    room_number  = db.Column(db.String(50), nullable=False)
    capacity     = db.Column(db.Integer, nullable=False)
    is_available = db.Column(db.Boolean, default=True)
    notes        = db.Column(db.Text, default="")

    bookings     = db.relationship("Booking", backref="room", lazy=True)

    def __repr__(self):
        return f"<Room {self.room_number} (cap: {self.capacity})>"


class Booking(db.Model):
    __tablename__ = "bookings"

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    room_id      = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)
    booking_date = db.Column(db.Date, nullable=False)
    start_time   = db.Column(db.Time, nullable=False)
    end_time     = db.Column(db.Time, nullable=False)
    purpose      = db.Column(db.String(100), nullable=False)
    participants = db.Column(db.Integer, nullable=False)
    status       = db.Column(db.String(20), default="confirmed")  # confirmed | cancelled
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Booking {self.room_id} on {self.booking_date} {self.start_time}-{self.end_time}>"
