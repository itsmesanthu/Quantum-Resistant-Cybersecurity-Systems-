// Handle form submissions with AJAX
document.addEventListener('DOMContentLoaded', function() {
    // Image Steganography Forms
    const embedForm = document.getElementById('embedForm');
    const extractForm = document.getElementById('extractForm');
    const textEmbedForm = document.getElementById('textEmbedForm');
    const textExtractForm = document.getElementById('textExtractForm');

    if (embedForm) {
        embedForm.addEventListener('submit', handleEmbedSubmit);
    }

    if (extractForm) {
        extractForm.addEventListener('submit', handleExtractSubmit);
    }

    if (textEmbedForm) {
        textEmbedForm.addEventListener('submit', handleTextEmbedSubmit);
    }

    if (textExtractForm) {
        textExtractForm.addEventListener('submit', handleTextExtractSubmit);
    }

    // Add loading states to buttons
    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('submit', function(e) {
            const button = this.querySelector('button[type="submit"]');
            if (button) {
                const originalText = button.innerHTML;
                button.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
                button.disabled = true;
                
                // Revert button after 10 seconds if something goes wrong
                setTimeout(() => {
                    button.innerHTML = originalText;
                    button.disabled = false;
                }, 10000);
            }
        });
    });
});

function handleEmbedSubmit(e) {
    e.preventDefault();
    const formData = new FormData(this);
    
    fetch('/image_steganography', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        const resultDiv = document.getElementById('embedResult');
        const button = this.querySelector('button[type="submit"]');
        
        if (button) {
            button.innerHTML = '<i class="fas fa-lock me-2"></i>Embed Image';
            button.disabled = false;
        }
        
        if (data.success) {
            resultDiv.innerHTML = `
                <div class="alert alert-success">
                    <h5><i class="fas fa-check-circle me-2"></i>Success!</h5>
                    <p>${data.message}</p>
                    <div class="key-display mt-3">
                        <strong>Your Decryption Key (Save this!):</strong><br>
                        <code>${data.key}</code>
                    </div>
                    ${data.output_image ? `
                    <div class="mt-3">
                        <strong>Output Image:</strong><br>
                        <img src="/static/uploads/${data.output_image}" class="img-fluid mt-2" style="max-height: 300px;">
                        <div class="mt-2">
                            <a href="/static/uploads/${data.output_image}" download class="btn btn-sm btn-outline-light">
                                <i class="fas fa-download me-1"></i>Download
                            </a>
                        </div>
                    </div>
                    ` : ''}
                </div>
            `;
        } else {
            resultDiv.innerHTML = `
                <div class="alert alert-danger">
                    <h5><i class="fas fa-exclamation-triangle me-2"></i>Error</h5>
                    <p>${data.message}</p>
                </div>
            `;
        }
    })
    .catch(error => {
        console.error('Error:', error);
        const button = this.querySelector('button[type="submit"]');
        if (button) {
            button.innerHTML = '<i class="fas fa-lock me-2"></i>Embed Image';
            button.disabled = false;
        }
    });
}

function handleExtractSubmit(e) {
    e.preventDefault();
    const formData = new FormData(this);
    
    fetch('/image_steganography', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        const resultDiv = document.getElementById('extractResult');
        const button = this.querySelector('button[type="submit"]');
        
        if (button) {
            button.innerHTML = '<i class="fas fa-unlock me-2"></i>Extract Image';
            button.disabled = false;
        }
        
        if (data.success) {
            resultDiv.innerHTML = `
                <div class="alert alert-success">
                    <h5><i class="fas fa-check-circle me-2"></i>Success!</h5>
                    <p>${data.message}</p>
                    ${data.extracted_image ? `
                    <div class="mt-3">
                        <strong>Extracted Image:</strong><br>
                        <img src="/static/uploads/${data.extracted_image}" class="img-fluid mt-2" style="max-height: 300px;">
                        <div class="mt-2">
                            <a href="/static/uploads/${data.extracted_image}" download class="btn btn-sm btn-outline-light">
                                <i class="fas fa-download me-1"></i>Download
                            </a>
                        </div>
                    </div>
                    ` : ''}
                </div>
            `;
        } else {
            resultDiv.innerHTML = `
                <div class="alert alert-danger">
                    <h5><i class="fas fa-exclamation-triangle me-2"></i>Error</h5>
                    <p>${data.message}</p>
                </div>
            `;
        }
    })
    .catch(error => {
        console.error('Error:', error);
        const button = this.querySelector('button[type="submit"]');
        if (button) {
            button.innerHTML = '<i class="fas fa-unlock me-2"></i>Extract Image';
            button.disabled = false;
        }
    });
}

function handleTextEmbedSubmit(e) {
    e.preventDefault();
    const formData = new FormData(this);
    
    fetch('/text_steganography', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        const resultDiv = document.getElementById('textEmbedResult');
        const button = this.querySelector('button[type="submit"]');
        
        if (button) {
            button.innerHTML = '<i class="fas fa-lock me-2"></i>Embed Text';
            button.disabled = false;
        }
        
        if (data.success) {
            resultDiv.innerHTML = `
                <div class="alert alert-success">
                    <h5><i class="fas fa-check-circle me-2"></i>Success!</h5>
                    <p>${data.message}</p>
                    <div class="key-display mt-3">
                        <strong>Your Decryption Key (Save this!):</strong><br>
                        <code>${data.key}</code>
                    </div>
                    ${data.output_image ? `
                    <div class="mt-3">
                        <strong>Output Image:</strong><br>
                        <img src="/static/uploads/${data.output_image}" class="img-fluid mt-2" style="max-height: 300px;">
                        <div class="mt-2">
                            <a href="/static/uploads/${data.output_image}" download class="btn btn-sm btn-outline-light">
                                <i class="fas fa-download me-1"></i>Download
                            </a>
                        </div>
                    </div>
                    ` : ''}
                </div>
            `;
        } else {
            resultDiv.innerHTML = `
                <div class="alert alert-danger">
                    <h5><i class="fas fa-exclamation-triangle me-2"></i>Error</h5>
                    <p>${data.message}</p>
                </div>
            `;
        }
    })
    .catch(error => {
        console.error('Error:', error);
        const button = this.querySelector('button[type="submit"]');
        if (button) {
            button.innerHTML = '<i class="fas fa-lock me-2"></i>Embed Text';
            button.disabled = false;
        }
    });
}

function handleTextExtractSubmit(e) {
    e.preventDefault();
    const formData = new FormData(this);
    
    fetch('/text_steganography', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        const resultDiv = document.getElementById('textExtractResult');
        const button = this.querySelector('button[type="submit"]');
        
        if (button) {
            button.innerHTML = '<i class="fas fa-unlock me-2"></i>Extract Text';
            button.disabled = false;
        }
        
        if (data.success) {
            resultDiv.innerHTML = `
                <div class="alert alert-success">
                    <h5><i class="fas fa-check-circle me-2"></i>Success!</h5>
                    <p>${data.message}</p>
                    <div class="key-display mt-3">
                        <strong>Extracted Text:</strong><br>
                        <p class="mt-2 p-3 bg-dark rounded">${data.text}</p>
                    </div>
                </div>
            `;
        } else {
            resultDiv.innerHTML = `
                <div class="alert alert-danger">
                    <h5><i class="fas fa-exclamation-triangle me-2"></i>Error</h5>
                    <p>${data.message}</p>
                </div>
            `;
        }
    })
    .catch(error => {
        console.error('Error:', error);
        const button = this.querySelector('button[type="submit"]');
        if (button) {
            button.innerHTML = '<i class="fas fa-unlock me-2"></i>Extract Text';
            button.disabled = false;
        }
    });
}

// Copy to clipboard functionality
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        showToast('Key copied to clipboard!');
    }, function(err) {
        console.error('Could not copy text: ', err);
    });
}

function showToast(message) {
    // Create toast element
    const toast = document.createElement('div');
    toast.className = 'alert alert-success position-fixed';
    toast.style.top = '20px';
    toast.style.right = '20px';
    toast.style.zIndex = '9999';
    toast.innerHTML = message;
    
    document.body.appendChild(toast);
    
    // Remove toast after 3 seconds
    setTimeout(() => {
        toast.remove();
    }, 3000);
}