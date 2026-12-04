
// Mobile navigation
const menuToggle = document.getElementById("menuToggle");
const navLinks = document.getElementById("navLinks");

if (menuToggle && navLinks) {
    menuToggle.addEventListener("click", () => {
        navLinks.classList.toggle("open");
    });

    navLinks.querySelectorAll("a").forEach(link => {
        link.addEventListener("click", () => {
            navLinks.classList.remove("open");
        });
    });
}

// Automatically update copyright year
const yearElement = document.getElementById("year");

if (yearElement) {
    yearElement.textContent = new Date().getFullYear();
}

// ===============================
// SEATSECURE REGISTRATION
// ===============================

const registerForm = document.getElementById("registerForm");

if (registerForm) {
    const fullNameInput = document.getElementById("full_name");
    const usernameInput = document.getElementById("username");
    const emailInput = document.getElementById("email");
    const passwordInput = document.getElementById("password");
    const message = document.getElementById("message");
    const registerButton = document.getElementById("registerButton");
    const togglePassword = document.getElementById("togglePassword");

    // Show / hide password
    if (togglePassword) {
        togglePassword.addEventListener("click", () => {
            passwordInput.type =
                passwordInput.type === "password" ? "text" : "password";

            togglePassword.textContent =
                passwordInput.type === "password" ? "Show" : "Hide";
        });
    }

    registerForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const full_name = fullNameInput.value.trim();
        const username = usernameInput.value.trim();
        const email = emailInput.value.trim().toLowerCase();
        const password = passwordInput.value;

        message.textContent = "";
        message.style.color = "";

        if (!full_name || !username || !email || !password) {
            message.textContent = "Please fill in all fields.";
            return;
        }

        if (password.length < 8) {
            message.textContent = "Password must contain at least 8 characters.";
            return;
        }

        registerButton.disabled = true;
        const originalButtonText = registerButton.innerHTML;
        registerButton.innerHTML = "<span>Creating account...</span>";

        try {
            const response = await fetch("/register", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Accept": "application/json"
                },
                credentials: "same-origin",
                body: JSON.stringify({
                    full_name: full_name,
                    username: username,
                    email: email,
                    password: password
                })
            });

            const contentType = response.headers.get("content-type") || "";

            if (!contentType.includes("application/json")) {
                throw new Error(
                    "The server returned an unexpected response. Check the Flask terminal."
                );
            }

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "Registration failed.");
            }

            message.textContent =
                "Account created successfully! Redirecting to login...";
            message.style.color = "#4ade80";

            registerForm.reset();

            setTimeout(() => {
                window.location.href = "/login-page";
            }, 1500);

            } catch (error) {
            message.textContent = error.message;
            message.style.color = "#ff6b6b";

            alert("Registration Error: " + error.message);

        } finally {
            registerButton.disabled = false;
            registerButton.innerHTML = originalButtonText;
        }
    });
}

// ======================================
// SEATSECURE DASHBOARD
// ======================================

const bookingList = document.getElementById("bookingList");
const waitlistList = document.getElementById("waitlistList");
const welcomeMessage = document.getElementById("welcomeMessage");

if (bookingList && waitlistList && welcomeMessage) {

    async function fetchDashboardData(url) {
        const response = await fetch(url, {
            method: "GET",
            credentials: "same-origin",
            headers: {
                "Accept": "application/json"
            }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to load information.");
        }

        return data;
    }

    // Load account details
    async function loadAccount() {
        try {
            const user = await fetchDashboardData("/me");

            welcomeMessage.textContent =
                "Welcome, " + (user.full_name || user.username || "User") + "!";

        } catch (error) {
            welcomeMessage.textContent = error.message;
        }
    }

    // Load bookings
    async function loadBookings() {
        try {
            const bookings = await fetchDashboardData("/my-bookings");

            bookingList.innerHTML = "";

            if (!bookings.length) {
                bookingList.textContent = "You have no bookings yet.";
                return;
            }

            bookings.forEach(booking => {
                const card = document.createElement("div");
                card.className = "dashboard-card";

                const heading = document.createElement("h3");
                heading.textContent = "Booking #" + booking.booking_id;

                const event = document.createElement("p");
                event.textContent = "Event: " + booking.event_id;

                const seats = document.createElement("p");
                seats.textContent = "Seats: " + booking.seats;

                const status = document.createElement("p");
                status.textContent = "Status: " + booking.status;

                const date = document.createElement("p");
                date.textContent = "Booked on: " +
                    new Date(booking.created_at).toLocaleString();

                card.append(heading, event, seats, status, date);

                if (booking.status.toLowerCase() !== "cancelled") {
                    const cancelButton = document.createElement("button");
                    cancelButton.textContent = "Cancel Booking";
                    cancelButton.className = "cancel-booking-button";

                    cancelButton.addEventListener("click", async () => {
                        if (!confirm("Are you sure you want to cancel this booking?")) {
                            return;
                        }

                        try {
                            const response = await fetch(
                                `/bookings/${booking.booking_id}/cancel`,
                                {
                                    method: "POST",
                                    credentials: "same-origin",
                                    headers: {
                                        "Accept": "application/json"
                                    }
                                }
                            );

                            const result = await response.json();

                            if (!response.ok) {
                                throw new Error(result.error || "Cancellation failed.");
                            }

                            alert("Booking cancelled successfully!");
                            await loadBookings();
                            await loadWaitlist();

                        } catch (error) {
                            alert(error.message);
                        }
                    });

                    card.appendChild(cancelButton);
                }

                bookingList.appendChild(card);
            });

        } catch (error) {
            bookingList.textContent = "Error loading bookings: " + error.message;
        }
    }

    
async function loadWaitlist() {
    try {
        const entries = await fetchDashboardData("/my-waitlist");

        waitlistList.innerHTML = "";

        if (!entries.length) {
            waitlistList.textContent =
                "You have not joined any waiting lists.";
            return;
        }

        entries.forEach(entry => {
            const card = document.createElement("div");
            card.className = "dashboard-card";

            const heading = document.createElement("h3");
            heading.textContent = "FairQueue - Event #" + entry.event_id;

            const position = document.createElement("p");
            position.textContent = "Queue position: " + entry.queue_position;

            const status = document.createElement("p");
            status.textContent = "Status: " + entry.status;

            const deadline = document.createElement("p");
            deadline.textContent = "Response deadline: " +
                (entry.response_deadline
                    ? new Date(entry.response_deadline).toLocaleString()
                    : "Not available");

            card.append(heading, position, status, deadline);

            if (entry.status === "offered") {

                const acceptButton = document.createElement("button");
                acceptButton.textContent = "Accept Offer";
                acceptButton.className = "cancel-booking-button";

                acceptButton.addEventListener("click", async () => {
                    try {
                        const response = await fetch(
                            `/events/${entry.event_id}/waitlist/accept`,
                            {
                                method: "POST",
                                credentials: "same-origin",
                                headers: {
                                    "Accept": "application/json"
                                }
                            }
                        );

                        const result = await response.json();

                        if (!response.ok) {
                            throw new Error(result.error || "Unable to accept offer.");
                        }

                        alert("Offer accepted! Booking #" + result.booking_id);

                        await loadBookings();
                        await loadWaitlist();

                    } catch (error) {
                        alert(error.message);
                        await loadWaitlist();
                    }
                });

                const declineButton = document.createElement("button");
                declineButton.textContent = "Decline Offer";
                declineButton.className = "cancel-booking-button";

                declineButton.addEventListener("click", async () => {
                    if (!confirm("Are you sure you want to decline this offer?")) {
                        return;
                    }

                    try {
                        const response = await fetch(
                            `/events/${entry.event_id}/waitlist/decline`,
                            {
                                method: "POST",
                                credentials: "same-origin",
                                headers: {
                                    "Accept": "application/json"
                                }
                            }
                        );

                        const result = await response.json();

                        if (!response.ok) {
                            throw new Error(result.error || "Unable to decline offer.");
                        }

                        alert("FairQueue offer declined.");

                        await loadWaitlist();

                    } catch (error) {
                        alert(error.message);
                    }
                });

                card.append(acceptButton, declineButton);
            }

            waitlistList.appendChild(card);
        });

    } catch (error) {
        waitlistList.textContent =
            "Error loading FairQueue: " + error.message;
    }
}


    // Load everything
    loadAccount();
    loadBookings();
    loadWaitlist();
}

