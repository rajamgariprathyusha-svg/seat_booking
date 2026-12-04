
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from flask import current_app, url_for
from flask_mail import Message

from app import mail


def generate_email_token(email, purpose):
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])

    return serializer.dumps(
        {"email": email, "purpose": purpose},
        salt="seatsecure-auth"
    )


def verify_email_token(token, purpose, max_age=1800):
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])

    try:
        data = serializer.loads(
            token,
            salt="seatsecure-auth",
            max_age=max_age
        )

        if data.get("purpose") != purpose:
            return None

        return data.get("email")

    except (BadSignature, SignatureExpired):
        return None


def send_auth_email(email, subject, body):
    message = Message(
        subject=subject,
        recipients=[email],
        body=body
    )

    mail.send(message)


def send_verification_email(user):
    token = generate_email_token(user.email, "verify")

    verification_url = url_for(
        "auth.verify_email",
        token=token,
        _external=True
    )

    body = f"""
Hello {user.full_name or user.username},

Welcome to SeatSecure!

Please verify your email address using this link:

{verification_url}

This link expires in 30 minutes.

If you did not create this account, please ignore this email.

Thank you,
SeatSecure Team
"""

    send_auth_email(
        user.email,
        "Verify your SeatSecure email",
        body
    )


def send_password_reset_email(user):
    token = generate_email_token(user.email, "reset")

    reset_url = url_for(
        "auth.reset_password_page",
        token=token,
        _external=True
    )

    body = f"""
Hello {user.full_name or user.username},

We received a request to reset your SeatSecure password.

Use this link to reset your password:

{reset_url}

This link expires in 30 minutes.

If you did not request this change, ignore this email.

Thank you,
SeatSecure Team
"""

    send_auth_email(
        user.email,
        "SeatSecure password reset",
        body
    )
