
from app import create_app

app = create_app()

with app.test_client() as client:

    # Login as organiser
    response = client.post("/login", json={
        "email": "testuser@gmail.com",
        "password": "Test@12345"
    })
    print("Login:", response.status_code)

    # Hold all 10 available seats
    response = client.post("/events/1/hold", json={
        "seats": 10
    })

    print("Hold:", response.status_code)
    print(response.get_json())

    if response.status_code == 201:
        hold_id = response.get_json()["hold_id"]

        # Confirm all 10 seats
        response = client.post(
            f"/holds/{hold_id}/confirm",
            headers={"Idempotency-Key": "fill-event-001"}
        )

        print("Confirmation:", response.status_code)
        print(response.get_json())

    # Check availability
    response = client.get("/events/1/availability")
    print("Availability:", response.get_json())
