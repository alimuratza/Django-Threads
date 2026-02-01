// Main JavaScript for Threads Application

document.addEventListener('DOMContentLoaded', function() {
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

    // Auto-hide alerts after 5 seconds
    var alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            if (alert && alert.parentNode) {
                var bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        }, 5000);
    });

    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Add fade-in animation to cards
    var cards = document.querySelectorAll('.card');
    cards.forEach(function(card, index) {
        card.style.animation = `fadeInUp 0.6s ease ${index * 0.1}s both`;
    });

    // Handle form submissions with loading states
    var forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
        form.addEventListener('submit', function() {
            var submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Loading...';
            }
        });
    });

    // Handle like button interactions
    var likeButtons = document.querySelectorAll('.like-btn');
    likeButtons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            var icon = this.querySelector('i');
            if (icon) {
                icon.classList.toggle('text-danger');
                icon.classList.toggle('bi-heart');
                icon.classList.toggle('bi-heart-fill');
            }
        });
    });

    // Handle follow button interactions
    var followButtons = document.querySelectorAll('.follow-btn');
    followButtons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            var isFollowing = this.classList.contains('btn-primary');
            if (isFollowing) {
                this.classList.remove('btn-primary');
                this.classList.add('btn-outline-primary');
                this.textContent = 'Follow';
            } else {
                this.classList.remove('btn-outline-primary');
                this.classList.add('btn-primary');
                this.textContent = 'Following';
            }
        });
    });

    // Handle image preview modals
    var imageLinks = document.querySelectorAll('a[data-bs-toggle="modal"]');
    imageLinks.forEach(function(link) {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            var modalId = this.getAttribute('data-bs-target');
            var modal = document.querySelector(modalId);
            if (modal) {
                var modalInstance = new bootstrap.Modal(modal);
                modalInstance.show();
            }
        });
    });

    // Handle search functionality
    var searchInput = document.querySelector('input[name="q"]');
    if (searchInput) {
        var searchTimeout;
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(function() {
                // Add search logic here if needed
                console.log('Searching for:', searchInput.value);
            }, 300);
        });
    }

    // Handle infinite scroll (if implemented)
    var lastScrollTop = 0;
    window.addEventListener('scroll', function() {
        var scrollTop = window.pageYOffset || document.documentElement.scrollTop;
        if (scrollTop > lastScrollTop) {
            // Scrolling down
            if ((window.innerHeight + scrollTop) >= document.body.offsetHeight - 1000) {
                // Near bottom of page
                console.log('Near bottom of page - could load more content');
            }
        }
        lastScrollTop = scrollTop;
    });

    // Handle keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + K for search
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            var searchInput = document.querySelector('input[name="q"]');
            if (searchInput) {
                searchInput.focus();
            }
        }
        
        // Escape key to close modals
        if (e.key === 'Escape') {
            var openModals = document.querySelectorAll('.modal.show');
            openModals.forEach(function(modal) {
                var modalInstance = bootstrap.Modal.getInstance(modal);
                if (modalInstance) {
                    modalInstance.hide();
                }
            });
        }
    });

    // Handle mobile menu toggle
    var navbarToggler = document.querySelector('.navbar-toggler');
    if (navbarToggler) {
        navbarToggler.addEventListener('click', function() {
            var navbarCollapse = document.querySelector('.navbar-collapse');
            if (navbarCollapse) {
                navbarCollapse.classList.toggle('show');
            }
        });
    }

    // Handle profile image upload preview
    var profileImageInput = document.querySelector('input[type="file"][accept*="image"]');
    if (profileImageInput) {
        profileImageInput.addEventListener('change', function() {
            var file = this.files[0];
            if (file) {
                var reader = new FileReader();
                reader.onload = function(e) {
                    var preview = document.querySelector('.profile-image-preview');
                    if (preview) {
                        preview.src = e.target.result;
                    }
                };
                reader.readAsDataURL(file);
            }
        });
    }

    // Handle thread content preview
    var threadContentInput = document.querySelector('textarea[name="content"]');
    if (threadContentInput) {
        var previewArea = document.querySelector('.thread-preview');
        if (previewArea) {
            threadContentInput.addEventListener('input', function() {
                previewArea.innerHTML = this.value.replace(/\n/g, '<br>');
            });
        }
    }

    // Handle hashtag highlighting
    var threadContent = document.querySelectorAll('.thread-content');
    threadContent.forEach(function(content) {
        var text = content.innerHTML;
        var hashtagRegex = /#(\w+)/g;
        content.innerHTML = text.replace(hashtagRegex, '<a href="/hashtag/$1" class="text-primary">#$1</a>');
    });

    // Handle mention highlighting
    var mentionRegex = /@(\w+)/g;
    threadContent.forEach(function(content) {
        var text = content.innerHTML;
        content.innerHTML = text.replace(mentionRegex, '<a href="/user/$1" class="text-primary">@$1</a>');
    });

    // Handle URL detection and linking
    var urlRegex = /(https?:\/\/[^\s]+)/g;
    threadContent.forEach(function(content) {
        var text = content.innerHTML;
        content.innerHTML = text.replace(urlRegex, '<a href="$1" target="_blank" class="text-primary">$1</a>');
    });

    console.log('Threads application initialized successfully!');
});

// Utility functions
function showNotification(message, type = 'info') {
    var alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    var container = document.querySelector('.container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        
        // Auto-hide after 5 seconds
        setTimeout(function() {
            if (alertDiv.parentNode) {
                var bsAlert = new bootstrap.Alert(alertDiv);
                bsAlert.close();
            }
        }, 5000);
    }
}

function formatDate(dateString) {
    var date = new Date(dateString);
    var now = new Date();
    var diff = now - date;
    var seconds = Math.floor(diff / 1000);
    var minutes = Math.floor(seconds / 60);
    var hours = Math.floor(minutes / 60);
    var days = Math.floor(hours / 24);

    if (seconds < 60) {
        return 'Just now';
    } else if (minutes < 60) {
        return minutes + 'm ago';
    } else if (hours < 24) {
        return hours + 'h ago';
    } else if (days < 7) {
        return days + 'd ago';
    } else {
        return date.toLocaleDateString();
    }
}

// Apply date formatting to all time elements
document.addEventListener('DOMContentLoaded', function() {
    var timeElements = document.querySelectorAll('time[datetime]');
    timeElements.forEach(function(element) {
        var dateString = element.getAttribute('datetime');
        element.textContent = formatDate(dateString);
    });
}); 