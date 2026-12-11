
// Get image input and preview element
let imageInput = document.getElementById("garbageImage");
let previewImage = document.getElementById("previewImage");

// Display selected image
imageInput.addEventListener("change", function() {

    let file = imageInput.files[0];

    if (file) {
        previewImage.src = URL.createObjectURL(file);
        previewImage.style.display = "block";
    }

});


// Handle report form submission
document.getElementById("reportForm").addEventListener("submit", async function(event) {

    event.preventDefault();

    // Get form data
    let image = document.getElementById("garbageImage").files[0];
    let location = document.getElementById("location").value;
    let description = document.getElementById("description").value;

    // Get citizen ID
    let citizenId = localStorage.getItem("citizen_id");

    // Create FormData
    let formData = new FormData();

    formData.append("image", image);
    formData.append("location", location);
    formData.append("description", description);
    formData.append("citizen_id", citizenId);

    try {

        let response = await fetch("http://127.0.0.1:5000/reports", {
            method: "POST",
            body: formData
        });

        let result = await response.json();

        alert(result.message);

        if (response.ok) {
            document.getElementById("reportForm").reset();
            previewImage.style.display = "none";
        }

    } catch (error) {

        console.log("Error:", error);
        alert("Unable to submit report!");

    }

});
