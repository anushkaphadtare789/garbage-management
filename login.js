
document.getElementById("loginForm").addEventListener("submit", async function(event) {

    event.preventDefault();

    // Get login details
    let citizen = {
        email: document.getElementById("email").value,
        password: document.getElementById("password").value
    };

    try {

        // Send data to Flask
        let response = await fetch("http://127.0.0.1:5000/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(citizen)
        });

        let result = await response.json();

        if (response.ok) {

            alert(result.message);
            console.log(result);

            // Store citizen information
            localStorage.setItem("citizenName", result.name);
            localStorage.setItem("citizen_id", result.id);

            // Redirect to dashboard
            window.location.href = "dashboard.html";

        } 
        else {

            alert(result.message);

        }

    } catch (error) {

        console.log(error);
        alert("Unable to connect to server!");

    }

});
