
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
