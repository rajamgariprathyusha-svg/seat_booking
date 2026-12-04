from app import db
from sqlalchemy import UniqueConstraint


class IdempotencyRecord(db.Model):

    __tablename__ = "idempotency_records"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    idempotency_key = db.Column(
        db.String(255),
        nullable=False
    )

    booking_id = db.Column(
        db.Integer,
        db.ForeignKey("bookings.id"),
        nullable=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "idempotency_key",
            name="unique_user_idempotency_key"
        ),
    )