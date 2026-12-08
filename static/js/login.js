// login.js
// Used only on the login page (registration/login.html).
// Shows or hides the password. The toggle button is hidden in the HTML,
// so without JavaScript the page still works as a normal password field.

// Page elements we use.
const passwordInput = document.getElementById("id_password");
const passwordToggle = document.getElementById("password-toggle");


// Switches the password between hidden (dots) and visible (plain text).
function togglePassword() {
    const show = passwordInput.type === "password";
    passwordInput.type = show ? "text" : "password";

    // Tell screen readers the new state and what the button will do next.
    passwordToggle.setAttribute("aria-pressed", show ? "true" : "false");
    passwordToggle.setAttribute("aria-label", show ? "Hide password" : "Show password");
    passwordToggle.querySelector("i").className = show ? "bi bi-eye-slash" : "bi bi-eye";
}


if (passwordInput && passwordToggle) {
    passwordToggle.hidden = false;
    passwordToggle.addEventListener("click", togglePassword);
}
