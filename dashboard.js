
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


//dashboard logic
async function loadReportStats() {

    try {
        const response = await fetch("http://127.0.0.1:5000/report-stats");

        const result = await response.json();

        document.getElementById("totalReports").innerText = result.total;

        document.getElementById("pendingReports").innerText = result.pending;

        document.getElementById("resolvedReports").innerText = result.resolved;

    }
    catch (error) {
        console.log("Error loading report statistics:", error);
    }
}

loadReportStats();
