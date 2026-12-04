
from flask import Blueprint, jsonify
from flask_login import login_required, current_user

from app import db
from app.services.waitlist_service import cancel_booking_and_promote

booking_bp = Blueprint("booking", __name__)


@booking_bp.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel_my_booking(booking_id):

    try:
        result = cancel_booking_and_promote(
            booking_id,
            current_user.id
        )

        db.session.commit()

        return jsonify(result), 200

    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Unable to cancel booking."
        }), 500
