from app import db
from sqlalchemy import CheckConstraint


class Event(db.Model):

    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(200),
        nullable=False
    )

    capacity = db.Column(
        db.Integer,
        nullable=False
    )

    organizer_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "capacity > 0",
            name="check_event_capacity"
        ),
    )