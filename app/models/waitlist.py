
from app import db
from datetime import datetime, timezone
from sqlalchemy import CheckConstraint, UniqueConstraint


class Waitlist(db.Model):
    __tablename__ = "waitlist"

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

    queue_position = db.Column(db.Integer, nullable=False)

    status = db.Column(
        db.String(20),
        default="waiting",
        nullable=False
    )

    promoted_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )
    offer_hold_id = db.Column(
        db.Integer,
        db.ForeignKey("holds.id"),
        unique=True,
        nullable=True
    )

    response_deadline = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "queue_position > 0",
            name="check_queue_position_positive"
        ),
        UniqueConstraint(
            "event_id",
            "user_id",
            name="unique_user_event_waitlist"
        ),
        UniqueConstraint(
            "event_id",
            "queue_position",
            name="unique_event_queue_position"
        ),
    )
