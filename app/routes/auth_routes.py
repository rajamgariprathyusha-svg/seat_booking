
import re
import secrets

from flask import (
    Blueprint, request, jsonify, redirect, url_for, current_app
)
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import (
    login_user, logout_user, login_required, current_user
)

from app import db, oauth
from app.models.user import User

from app.services.email_service import (
    generate_email_token,
    verify_email_token,
    send_verification_email,
    send_password_reset_email
)


auth_bp = Blueprint("auth", __name__)


def valid_email(email):
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email))


def generate_username(email):
    """Create a unique username for Google registrations."""
    base = email.split("@")[0].lower()
    base = re.sub(r"[^a-z0-9_]", "", base) or "user"

    username = base

    while User.query.filter_by(username=username).first():
        username = f"{base}_{secrets.token_hex(3)}"

    return username


# -----------------------------------------
# USER REGISTRATION
# -----------------------------------------

@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    full_name = data.get("full_name", "").strip()
    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not full_name or not username or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    if len(full_name) > 150:
        return jsonify({"error": "Full name is too long"}), 400

    if len(username) < 3 or len(username) > 100:
        return jsonify({"error": "Username must be 3 to 100 characters"}), 400

    if not re.fullmatch(r"[A-Za-z0-9_]+", username):
        return jsonify({
            "error": "Username can contain only letters, numbers and underscores"
        }), 400

    if not valid_email(email) or len(email) > 150:
        return jsonify({"error": "Enter a valid email address"}), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters"
        }), 400

    existing_user = User.query.filter(
        (User.email == email) | (User.username == username)
    ).first()

    if existing_user:
        return jsonify({
            "error": "Username or email already exists"
        }), 409

    user = User(
        full_name=full_name,
        username=username,
        email=email,
        password_hash=generate_password_hash(password),
        email_verified=False,
        role="user"
    )
    try:
        db.session.add(user)
        db.session.commit()

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Registration failed")
        return jsonify({"error": "Registration could not be completed"}), 500

# Send email verification link
    try:
        send_verification_email(user)

    except Exception:
        current_app.logger.exception(
            "Verification email could not be sent"
        )
    

        return jsonify({
        "message": "Registration successful",
        "user_id": user.id,
        "username": user.username,
        "email": user.email
    }), 201



# -----------------------------------------
# USER LOGIN
# -----------------------------------------

@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "error": "Email and password are required"
        }), 400

    user = User.query.filter_by(email=email).first()

    if (
        not user
        or not user.password_hash
        or not check_password_hash(user.password_hash, password)
    ):
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    login_user(user, remember=bool(data.get("remember_me", False)))

    return jsonify({
        "message": "Login successful",
        "user_id": user.id,
        "full_name": user.full_name,
        "username": user.username,
        "email": user.email,
        "role": user.role
    }), 200


# -----------------------------------------
# GOOGLE LOGIN
# -----------------------------------------

@auth_bp.route("/google/login")
def google_login():

    if not current_app.config.get("GOOGLE_CLIENT_ID"):
        return jsonify({
            "error": "Google login is not configured yet"
        }), 503

    redirect_uri = url_for(
        "auth.google_callback",
        _external=True
    )

    return oauth.google.authorize_redirect(redirect_uri)


@auth_bp.route("/google/callback")
def google_callback():

    try:
        token = oauth.google.authorize_access_token()
        google_user = token.get("userinfo")

        if not google_user:
            google_user = oauth.google.userinfo()

        email = (google_user.get("email") or "").strip().lower()
        google_sub = google_user.get("sub")
        full_name = google_user.get("name") or "SeatSecure User"

        if (
            not email
            or not google_sub
            or not google_user.get("email_verified")
        ):
            return jsonify({
                "error": "Google account email could not be verified"
            }), 400

        user = User.query.filter_by(google_sub=google_sub).first()

        if not user:
            user = User.query.filter_by(email=email).first()
            print("LOGIN EMAIL:", email)
            print("USER FOUND:", user is not None)
            print("PASSWORD HASH EXISTS:", bool(user and user.password_hash))

            if user:
                # Link an existing account only to Google's verified email.
                if user.google_sub and user.google_sub != google_sub:
                    return jsonify({
                        "error": "This email is linked to another Google account"
                    }), 409

                user.google_sub = google_sub
                user.email_verified = True

                if not user.full_name:
                    user.full_name = full_name

            else:
                user = User(
                    full_name=full_name,
                    username=generate_username(email),
                    email=email,
                    google_sub=google_sub,
                    password_hash=None,
                    email_verified=True,
                    role="user"
                )

                db.session.add(user)

        db.session.commit()
        login_user(user)

        return jsonify({
            "message": "Google login successful",
            "user_id": user.id,
            "full_name": user.full_name,
            "username": user.username,
            "email": user.email,
            "role": user.role
        }), 200

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Google login failed")

        return jsonify({
            "error": "Google login could not be completed"
        }), 500


# -----------------------------------------
# USER LOGOUT
# -----------------------------------------

@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    return jsonify({
        "message": "Logged out successfully"
    }), 200


# -----------------------------------------
# CURRENT USER DETAILS
# -----------------------------------------

@auth_bp.route("/me", methods=["GET"])
@login_required
def current_user_details():

    return jsonify({
        "user_id": current_user.id,
        "full_name": current_user.full_name,
        "username": current_user.username,
        "email": current_user.email,
        "email_verified": current_user.email_verified,
        "role": current_user.role
    }), 200
