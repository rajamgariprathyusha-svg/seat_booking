
from app import db
from datetime import datetime, timezone
from sqlalchemy import CheckConstraint


class Hold(db.Model):
    __tablename__ = "holds"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)
    seats = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default="active", nullable=False)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        CheckConstraint("seats > 0", name="check_hold_seats_positive"),
    )
