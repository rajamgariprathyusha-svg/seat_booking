
from app import create_app

app = create_app()

with app.test_client() as client:

    # Login as organiser
    client.post("/login", json={
        "email": "testuser@gmail.com",
        "password": "Test@12345"
    })

    # Create a one-seat hold
    response = client.post("/events/1/hold", json={
        "seats": 1
    })

    print("Hold:", response.status_code)
    hold_id = response.get_json()["hold_id"]

    # First confirmation
    headers = {"Idempotency-Key": "duplicate-test-001"}

    first = client.post(
        f"/holds/{hold_id}/confirm",
        headers=headers
    )

    print("First confirmation:", first.status_code)
    print(first.get_json())

    # Second confirmation with the SAME key
    second = client.post(
        f"/holds/{hold_id}/confirm",
        headers=headers
    )

    print("Second confirmation:", second.status_code)
    print(second.get_json())

    print(
        "Same booking:",
        first.get_json()["booking_id"] == second.get_json()["booking_id"]
    )
