
document.getElementById("registerForm").addEventListener("submit", function(event) {

    // Prevent page refresh
    event.preventDefault();

    // Collect citizen registration details
    let citizen = {
        name: document.getElementById("fullName").value,
        email: document.getElementById("email").value,
        mobile: document.getElementById("mobile").value,
        village: document.getElementById("village").value,
        password: document.getElementById("password").value,
        confirmPassword: document.getElementById("confirmPassword").value
    };

    // Check password
    if (citizen.password !== citizen.confirmPassword) {
        alert("Passwords do not match!");
        return;
    }

    // Check mobile number
    if (citizen.mobile.length !== 10) {
        alert("Enter a valid mobile number!");
        return;
    }

    // Send data to Python Flask
    fetch("http://127.0.0.1:5000/register", {
        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify(citizen)
    })

    .then(response => response.json())

    .then(result => {
        alert(result.message);
    })

    .catch(error => {
        console.log(error);
        alert("Unable to connect to the server!");
    });

});
