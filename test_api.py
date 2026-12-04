
from app import create_app

app = create_app()

with app.test_client() as client:

    response = client.get("/")

    print("Home page status:", response.status_code)
    print("Home page response:", response.get_data(as_text=True))

    response = client.get("/events")

    print("Events API status:", response.status_code)
    print("Events API response:", response.get_json())

    response = client.get("/test-db")

    print("Database status:", response.status_code)
    print("Database response:", response.get_data(as_text=True))
