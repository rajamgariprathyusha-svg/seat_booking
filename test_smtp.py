
import smtplib
import ssl

from app import create_app

app = create_app()

with app.app_context():

    username = app.config["MAIL_USERNAME"]
    password = "".join(app.config["MAIL_PASSWORD"].split())

    try:
        print("Connecting to Gmail port 465...")

        context = ssl.create_default_context()

        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465,
            context=context,
            timeout=30
        ) as server:

            print("Secure connection established.")

            print("Checking Gmail authentication...")

            server.login(username, password)

            print("SUCCESS: Gmail authentication completed!")

    except Exception as error:
        print("FAILED:", type(error).__name__)
        print("DETAIL:", str(error))
