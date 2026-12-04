from app import db
from sqlalchemy import CheckConstraint


class Booking(db.Model):

    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    event_id = db.Column(
        db.Integer,
        db.ForeignKey("events.id"),
        nullable=False
    )

    hold_id = db.Column(
        db.Integer,
        db.ForeignKey("holds.id"),
        unique=True,
        nullable=False
    )

    seats = db.Column(
        db.Integer,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="confirmed"
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "seats > 0",
            name="check_booking_seats"
        ),
    )