const form = document.getElementById("loginForm");
const emailInput = document.getElementById("email");
const passwordInput = document.getElementById("password");

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const email = emailInput.value.trim();
    const password = passwordInput.value.trim();

    if (!email || !password) {
        alert("Please enter email and password");
        return;
    }

    try {
        const res = await fetch("http://127.0.0.1:8000/auth/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password }),
        });

        const data = await res.json();

        if (!res.ok) {
            alert("Login failed: " + (data.detail || data.error || "Unknown error"));
            return;
        }

        // Store JWT
        localStorage.setItem("token", data.access_token);

        // Go to dashboard
        window.location.href = "dashboard.html";
    } catch (err) {
        alert("Server error: " + err);
    }
});
