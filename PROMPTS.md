# AI Usage and Prompt Log – SeatSecure

## Project
SeatSecure – Smart Event Seat Booking System with FairQueue

## AI Tools Used
- ChatGPT

## Development Log

### 1. Flask Backend
**Task:** Build registration, login, event, booking and waitlist functionality.

**AI assistance:** Used AI to understand Flask routes, SQLAlchemy models and service-layer logic.

**My verification:** Ran the application and tested the features using multiple user accounts.

### 2. Seat Booking
**Task:** Implement temporary seat holds and booking confirmation.

**AI assistance:** Used AI to understand seat availability, hold expiry and confirmation logic.

**My verification:** Tested holding seats and confirming bookings.

### 3. Idempotency
**Task:** Prevent duplicate bookings when confirmation requests are retried.

**AI assistance:** Used AI to review the confirmation workflow.

**My verification:** [Add the actual retry test result.]

### 4. FairQueue
**Task:** Automatically promote waiting users when a booking is cancelled.

**AI assistance:** Used AI to develop and debug waitlist promotion, acceptance and decline logic.

**My verification:** Tested cancellation, automatic promotion, accepting offers and declining offers.

### 5. Debugging and Corrections
**Issues encountered:** Registration issues, route errors, database errors and waitlist offer expiry issues.

**Corrections:** Reviewed the code, corrected errors and retested the affected features.

## Final Verification
Document the results of concurrency testing, ownership checks, hold expiry and idempotency testing here.

## My Contribution
I worked on the project implementation, reviewed AI-generated suggestions, corrected errors, and tested the application workflows.
