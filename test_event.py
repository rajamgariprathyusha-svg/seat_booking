
from app import create_app

app = create_app()

with app.test_client() as client:

    # Login as organiser
    client.post("/login", json={
        "email": "testuser@gmail.com",
        "password": "Test@12345"
    })

    # Create event
    response = client.post("/events", json={
        "name": "Python Tech Conference",
        "capacity": 10
    })

    print("Event creation:", response.status_code)
    print(response.get_json())

    # Get all events
    response = client.get("/events")

    print("All events:", response.status_code)
    print(response.get_json())
