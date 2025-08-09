// Image Upload Functionality
function previewImage(input) {
    const preview = document.getElementById('preview');
    const placeholder = document.querySelector('.upload-placeholder');
    
    if (input.files && input.files[0]) {
        const file = input.files[0];
        
        if (!validateImageFile(file)) {
            return;
        }

        const reader = new FileReader();
        reader.onload = function(e) {
            preview.src = e.target.result;
            preview.style.display = 'block';
            placeholder.style.display = 'none';
        }
        reader.readAsDataURL(file);
    }
}

function validateImageFile(file) {
    // Check file size (5MB limit)
    if (file.size > 5 * 1024 * 1024) {
        alert('File size must be less than 5MB');
        return false;
    }

    // Check file type
    if (!file.type.startsWith('image/')) {
        alert('Please upload an image file');
        return false;
    }

    return true;
}

// Drag and Drop Functionality
function initializeImageUpload() {
    const imagePreview = document.getElementById('imagePreview');
    const fileInput = document.getElementById('areaImage');

    // Prevent default drag behaviors
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        imagePreview.addEventListener(eventName, preventDefaults, false);
    });

    // Handle drag states
    ['dragenter', 'dragover'].forEach(eventName => {
        imagePreview.addEventListener(eventName, highlight, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        imagePreview.addEventListener(eventName, unhighlight, false);
    });

    // Handle dropped files
    imagePreview.addEventListener('drop', handleDrop, false);

    // Handle click to upload
    imagePreview.addEventListener('click', () => {
        fileInput.click();
    });
}

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

function highlight(e) {
    document.getElementById('imagePreview').classList.add('dragover');
}

function unhighlight(e) {
    document.getElementById('imagePreview').classList.remove('dragover');
}

function handleDrop(e) {
    const dt = e.dataTransfer;
    const files = dt.files;
    const fileInput = document.getElementById('areaImage');

    fileInput.files = files;
    previewImage(fileInput);
} 