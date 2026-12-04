
import os

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from sqlalchemy import text
from authlib.integrations.flask_client import OAuth
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_mail import Mail


db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()

oauth = OAuth()
limiter = Limiter(key_func=get_remote_address, default_limits=[])
mail = Mail()

login_manager.login_view = "auth.login"


def create_app():

    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static"
    )

    # Load configuration
    app.config.from_object("config.Config")

    # Secure session settings
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["SESSION_COOKIE_SECURE"] = (
        os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true"
    )

    app.config["REMEMBER_COOKIE_HTTPONLY"] = True
    app.config["REMEMBER_COOKIE_SAMESITE"] = "Lax"
    app.config["REMEMBER_COOKIE_SECURE"] = app.config["SESSION_COOKIE_SECURE"]

    # Google OAuth configuration
    app.config["GOOGLE_CLIENT_ID"] = os.getenv("GOOGLE_CLIENT_ID")
    app.config["GOOGLE_CLIENT_SECRET"] = os.getenv("GOOGLE_CLIENT_SECRET")

    # Initialize extensions
    
    db.init_app(app)
    login_manager.init_app(app)

    # Redirect unauthenticated users to the login page
    login_manager.login_view = "pages.login_page"

    migrate.init_app(app, db)
    oauth.init_app(app)
    limiter.init_app(app)
    mail.init_app(app)
    # Register Google OAuth only when credentials are configured
    if (
        app.config["GOOGLE_CLIENT_ID"]
        and app.config["GOOGLE_CLIENT_SECRET"]
    ):
        oauth.register(
            name="google",
            client_id=app.config["GOOGLE_CLIENT_ID"],
            client_secret=app.config["GOOGLE_CLIENT_SECRET"],
            server_metadata_url=(
                "https://accounts.google.com/.well-known/openid-configuration"
            ),
            client_kwargs={
                "scope": "openid email profile"
            }
        )

    # Import database models
    from app.models.user import User
    from app.models.event import Event
    from app.models.hold import Hold
    from app.models.booking import Booking
    from app.models.idempotency import IdempotencyRecord
    from app.models.waitlist import Waitlist

    # User login session loader
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))
    

    # Register authentication routes
    from app.routes.auth_routes import auth_bp
    app.register_blueprint(auth_bp)

    # Register waitlist routes
    from app.routes.waitlist_routes import waitlist_bp
    app.register_blueprint(waitlist_bp)

    # Register offer routes
    from app.routes.offer_routes import offer_bp
    app.register_blueprint(offer_bp)

    # Register booking routes
    from app.routes.booking_routes import booking_bp
    app.register_blueprint(booking_bp)

    # Register event routes
    from app.routes.event_routes import event_bp
    app.register_blueprint(event_bp)

    # Register booking API routes
    from app.routes.booking_api_routes import booking_api_bp
    app.register_blueprint(booking_api_bp)

    # Register frontend page routes
    from app.routes.page_routes import page_bp
    app.register_blueprint(page_bp)

    # Command to expire seat holds
    @app.cli.command("expire-seat-holds")
    def expire_seat_holds_command():

        from app.services.booking_service import expire_expired_holds

        try:
            count = expire_expired_holds()
            db.session.commit()
            print(f"Expired {count} seat holds successfully.")

        except Exception as error:
            db.session.rollback()
            print("Seat hold expiry failed:", error)
            raise

    # Command to process expired FairQueue offers
    @app.cli.command("process-expired-offers")
    def process_expired_offers_command():

        from app.services.waitlist_service import (
            expire_all_waitlist_offers
        )

        try:
            results = expire_all_waitlist_offers()
            db.session.commit()
            print("FairQueue expiry processing completed.")
            print(results)

        except Exception as error:
            db.session.rollback()
            print("Expiry processing failed:", error)
            raise

    # Database connection test
    @app.route("/test-db")
    def test_database():

        try:
            db.session.execute(text("SELECT 1"))
            return "PostgreSQL Database Connected Successfully!"

        except Exception as error:
            db.session.rollback()
            return f"Database Connection Failed: {error}", 500

    return app
