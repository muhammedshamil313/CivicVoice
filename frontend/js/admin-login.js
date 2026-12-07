(function () {

    const form = document.getElementById("admin-login-form");

    if (!form) return;

    form.addEventListener("submit", async function (event) {

        event.preventDefault();

        const email = document.getElementById("admin-email").value.trim();
        const password = document.getElementById("admin-password").value;
        const error = document.getElementById("admin-error");
        const button = form.querySelector('button[type="submit"]');

        error.textContent = "";
        button.disabled = true;
        button.textContent = "Signing in...";

        try {

            const response = await fetch("/api/admin/login", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    email,
                    password
                })

            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || "Unable to sign in"
                );
            }

            window.location.href = "/admin.html";

        } catch (err) {

            error.textContent = err.message;

        } finally {

            button.disabled = false;
            button.textContent = "Sign in";

        }

    });

})();