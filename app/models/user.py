
from app import db
from flask_login import UserMixin


class User(UserMixin, db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    full_name = db.Column(
        db.String(150),
        nullable=True
    )

    username = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(150),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=True
    )

    google_sub = db.Column(
        db.String(255),
        unique=True,
        nullable=True
    )

    email_verified = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    role = db.Column(
        db.String(20),
        nullable=False,
        default="user"
    )
