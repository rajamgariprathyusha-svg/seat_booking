
from app import create_app, mail
from flask_mail import Message

app = create_app()

with app.app_context():

    print("SMTP server:", app.config["MAIL_SERVER"])
    print("SMTP port:", app.config["MAIL_PORT"])
    print("Gmail username configured:", bool(app.config["MAIL_USERNAME"]))
    print("App password configured:", bool(app.config["MAIL_PASSWORD"]))

    message = Message(
        subject="SeatSecure Email Test",
        recipients=[app.config["MAIL_USERNAME"]],
        body="Your SeatSecure email configuration is being tested."
    )

    try:
        mail.send(message)
        print("SUCCESS: Email sent!")

    except Exception as error:
        print("FAILED:", type(error).__name__)
        print("Error:", str(error))
