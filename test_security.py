
from app import create_app

app = create_app()

with app.test_client() as client:

    # Login as normal user
    response = client.post("/login", json={
        "email": "waituser@gmail.com",
        "password": "Wait@12345"
    })

    print("Normal user login:", response.status_code)

    # Try creating an event
    response = client.post("/events", json={
        "name": "Unauthorized Event",
        "capacity": 20
    })

    print("Event creation by normal user:", response.status_code)
    print(response.get_json())

    # Try viewing own bookings
    response = client.get("/my-bookings")

    print("My bookings:", response.status_code)
    print(response.get_json())
