// Hotel Management System JavaScript
document.addEventListener('DOMContentLoaded', function() {
    console.log('Beach Hotel Management System loaded!');
    
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            if (alert && alert.parentNode) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        }, 5000);
    });
    
    // Room availability check
    const checkAvailabilityBtn = document.getElementById('checkAvailability');
    if (checkAvailabilityBtn) {
        checkAvailabilityBtn.addEventListener('click', function() {
            const checkIn = document.getElementById('checkIn').value;
            const checkOut = document.getElementById('checkOut').value;
            const guests = document.getElementById('guests').value;
            
            if (!checkIn || !checkOut) {
                alert('Please select both check-in and check-out dates');
                return;
            }
            
            // You can add AJAX call here to check availability
            console.log('Checking availability:', { checkIn, checkOut, guests });
        });
    }
    
    // Image preview for room photos
    const photoInput = document.getElementById('photo');
    if (photoInput) {
        photoInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    const preview = document.getElementById('photoPreview');
                    if (preview) {
                        preview.innerHTML = `<img src="${e.target.result}" class="img-fluid" style="max-height: 200px;">`;
                    }
                };
                reader.readAsDataURL(file);
            }
        });
    }
});

// Utility functions
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

function showLoading(button) {
    const originalText = button.innerHTML;
    button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
    button.disabled = true;
    return originalText;
}

function hideLoading(button, originalText) {
    button.innerHTML = originalText;
    button.disabled = false;
}

// Date validation
function validateDates(checkIn, checkOut) {
    const today = new Date().toISOString().split('T')[0];
    if (checkIn < today) {
        alert('Check-in date cannot be in the past');
        return false;
    }
    if (checkOut <= checkIn) {
        alert('Check-out date must be after check-in date');
        return false;
    }
    return true;
}
// FIX: Ensure dropdowns work properly and don't get hidden
document.addEventListener('DOMContentLoaded', function() {
    console.log('Beach Hotel Management System loaded!');
    
    // Initialize all Bootstrap components
    initializeBootstrapComponents();
    
    // Fix dropdown positioning
    fixDropdownZIndex();
    
    // Auto-dismiss alerts
    setupAutoDismissAlerts();
    
    // Room availability functionality
    setupRoomAvailability();
    
    // Photo upload preview
    setupPhotoUpload();
});

function initializeBootstrapComponents() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

function fixDropdownZIndex() {
    // Ensure dropdowns have proper z-index
    const dropdowns = document.querySelectorAll('.dropdown-menu');
    dropdowns.forEach(dropdown => {
        dropdown.style.zIndex = '1060';
    });
    
    // Fix navbar dropdown positioning
    const navbarDropdowns = document.querySelectorAll('.navbar .dropdown-menu');
    navbarDropdowns.forEach(dropdown => {
        dropdown.style.zIndex = '1070';
    });
}

function setupAutoDismissAlerts() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            if (alert && alert.parentNode) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        }, 5000);
    });
}

function setupRoomAvailability() {
    const checkAvailabilityBtn = document.getElementById('checkAvailability');
    if (checkAvailabilityBtn) {
        checkAvailabilityBtn.addEventListener('click', function() {
            const checkIn = document.getElementById('checkIn').value;
            const checkOut = document.getElementById('checkOut').value;
            const guests = document.getElementById('guests').value;
            
            if (!checkIn || !checkOut) {
                showAlert('Please select both check-in and check-out dates', 'warning');
                return;
            }
            
            if (!validateDates(checkIn, checkOut)) {
                return;
            }
            
            // Show loading state
            const originalText = showLoading(this);
            
            // Simulate API call
            setTimeout(() => {
                hideLoading(this, originalText);
                showAlert('Availability checked successfully!', 'success');
            }, 1500);
        });
    }
}

function setupPhotoUpload() {
    const photoInput = document.getElementById('photo');
    if (photoInput) {
        photoInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                // Validate file type
                const validTypes = ['image/jpeg', 'image/png', 'image/gif'];
                if (!validTypes.includes(file.type)) {
                    showAlert('Please select a valid image file (JPEG, PNG, GIF)', 'danger');
                    this.value = '';
                    return;
                }
                
                // Validate file size (max 5MB)
                if (file.size > 5 * 1024 * 1024) {
                    showAlert('File size must be less than 5MB', 'danger');
                    this.value = '';
                    return;
                }
                
                const reader = new FileReader();
                reader.onload = function(e) {
                    const preview = document.getElementById('photoPreview');
                    if (preview) {
                        preview.innerHTML = `
                            <div class="text-center">
                                <img src="${e.target.result}" class="img-fluid rounded" style="max-height: 200px;">
                                <div class="mt-2">
                                    <small class="text-muted">${file.name}</small>
                                </div>
                            </div>
                        `;
                    }
                };
                reader.readAsDataURL(file);
            }
        });
    }
}

// Utility functions
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

function showLoading(button) {
    const originalText = button.innerHTML;
    button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
    button.disabled = true;
    return originalText;
}

function hideLoading(button, originalText) {
    button.innerHTML = originalText;
    button.disabled = false;
}

function showAlert(message, type) {
    // Create alert element
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        <i class="fas fa-${getAlertIcon(type)} me-2"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Add to page
    const container = document.querySelector('.container.mt-4');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        
        // Auto remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                const bsAlert = new bootstrap.Alert(alertDiv);
                bsAlert.close();
            }
        }, 5000);
    }
}

function getAlertIcon(type) {
    const icons = {
        'success': 'check-circle',
        'danger': 'exclamation-triangle',
        'warning': 'exclamation-circle',
        'info': 'info-circle'
    };
    return icons[type] || 'info-circle';
}

// Date validation
function validateDates(checkIn, checkOut) {
    const today = new Date().toISOString().split('T')[0];
    if (checkIn < today) {
        showAlert('Check-in date cannot be in the past', 'warning');
        return false;
    }
    if (checkOut <= checkIn) {
        showAlert('Check-out date must be after check-in date', 'warning');
        return false;
    }
    return true;
}

// Dashboard specific functionality
function initializeDashboard() {
    // Update dashboard stats in real-time
    updateDashboardStats();
    
    // Setup chart animations if charts exist
    setupDashboardCharts();
}

function updateDashboardStats() {
    // This would typically make an API call to get real stats
    console.log('Updating dashboard statistics...');
}

function setupDashboardCharts() {
    // Initialize charts if Chart.js is available
    if (typeof Chart !== 'undefined') {
        // Your chart initialization code here
    }
}