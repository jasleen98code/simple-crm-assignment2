document.getElementById("registerForm").addEventListener("submit", function (event) {

    const password = documnet.getElementById("password").value;
    const confirmPassword = documnet.getElementById("confirmPassword").value;

    if (password !== confirmPassword) {
        alert("Password do not match!");
        Event.preventDefault();
    }

    if (password.length <6) {
        alert("Password must br at least 6 characters long.");
        Event.preventDefault();
    }
});

