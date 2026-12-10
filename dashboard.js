
document.addEventListener("DOMContentLoaded", function() {

    // Get citizen name from localStorage
    let name = localStorage.getItem("citizenName");

    console.log("Stored citizen name:", name);

    // Display citizen name
    if (name) {
        document.getElementById("citizenName").innerText =
            "Welcome, " + name + "!";
    }
    else {
        document.getElementById("citizenName").innerText =
            "Welcome, Citizen!";
    }

});


// Logout functionality

document.getElementById("logoutBtn").addEventListener("click", function() {

    // Remove citizen information
    localStorage.removeItem("citizenName");

    // Redirect to login page
    window.location.href = "login.html";

});
