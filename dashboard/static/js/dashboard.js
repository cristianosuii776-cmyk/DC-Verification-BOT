// Dashboard page script

document.addEventListener('DOMContentLoaded', function() {
    loadUserData();
    animateDashboard();
    setupInteractions();
});

// Load user data
function loadUserData() {
    fetch('/api/user')
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                console.error('Error loading user:', data.error);
                return;
            }

            // Update user info
            document.getElementById('displayName').textContent = data.username || 'User';
            document.getElementById('infoUsername').textContent = data.username || 'N/A';
            document.getElementById('infoDiscordId').textContent = data.discord_id || 'N/A';
            document.getElementById('infoEmail').textContent = data.email || 'Not provided';
            document.getElementById('infoVerifiedAt').textContent = formatDate(data.verified_at) || 'Just now';
            document.getElementById('infoCreatedAt').textContent = formatDate(data.created_at) || 'Today';
        })
        .catch(error => console.error('Error:', error));
}

// Format date string
function formatDate(dateString) {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Animate dashboard on load
function animateDashboard() {
    anime.timeline()
        .add({
            targets: '.welcome-section',
            opacity: [0, 1],
            translateY: [20, 0],
            duration: 600,
            easing: 'easeOutExpo'
        })
        .add({
            targets: '.account-section',
            opacity: [0, 1],
            translateY: [20, 0],
            duration: 600,
            easing: 'easeOutExpo'
        }, 100)
        .add({
            targets: '.stats-section',
            opacity: [0, 1],
            translateY: [20, 0],
            duration: 600,
            easing: 'easeOutExpo'
        }, 200)
        .add({
            targets: '.status-section',
            opacity: [0, 1],
            translateY: [20, 0],
            duration: 600,
            easing: 'easeOutExpo'
        }, 300);

    // Animate info items
    const infoItems = document.querySelectorAll('.info-item');
    anime({
        targets: infoItems,
        opacity: [0, 1],
        scale: [0.9, 1],
        duration: 500,
        delay: anime.stagger(80),
        easing: 'easeOutExpo'
    });

    // Animate stat items
    const statItems = document.querySelectorAll('.stat-item');
    anime({
        targets: statItems,
        opacity: [0, 1],
        scale: [0.9, 1],
        duration: 500,
        delay: anime.stagger(100),
        easing: 'easeOutExpo'
    });

    // Animate status items
    const statusItems = document.querySelectorAll('.status-item');
    statusItems.forEach((item, index) => {
        anime({
            targets: item,
            opacity: [0, 1],
            translateX: [-20, 0],
            duration: 500,
            delay: index * 100,
            easing: 'easeOutExpo'
        });
    });

    // Animate verification badge
    anime({
        targets: '.verification-badge',
        opacity: [0, 1],
        scale: [0.5, 1],
        duration: 800,
        delay: 200,
        easing: 'easeOutExpo'
    });
}

// Setup interactions
function setupInteractions() {
    // Card hover effects
    document.querySelectorAll('.dashboard-section').forEach(section => {
        section.addEventListener('mouseenter', function() {
            anime({
                targets: this,
                borderColor: 'rgba(114, 137, 218, 0.5)',
                backgroundColor: 'rgba(44, 47, 51, 0.8)',
                duration: 300,
                easing: 'easeOutExpo'
            });
        });

        section.addEventListener('mouseleave', function() {
            anime({
                targets: this,
                borderColor: 'rgba(114, 137, 218, 0.2)',
                backgroundColor: 'rgba(44, 47, 51, 0.6)',
                duration: 300,
                easing: 'easeOutExpo'
            });
        });
    });

    // Info item interactions
    document.querySelectorAll('.info-item').forEach(item => {
        item.addEventListener('mouseenter', function() {
            anime({
                targets: this,
                backgroundColor: 'rgba(114, 137, 218, 0.2)',
                duration: 300,
                easing: 'easeOutExpo'
            });
        });

        item.addEventListener('mouseleave', function() {
            anime({
                targets: this,
                backgroundColor: 'rgba(114, 137, 218, 0.1)',
                duration: 300,
                easing: 'easeOutExpo'
            });
        });
    });

    // Status icon animations
    document.querySelectorAll('.status-icon').forEach(icon => {
        icon.addEventListener('mouseenter', function() {
            anime({
                targets: this,
                scale: 1.3,
                duration: 300,
                easing: 'easeOutExpo'
            });
        });

        icon.addEventListener('mouseleave', function() {
            anime({
                targets: this,
                scale: 1,
                duration: 300,
                easing: 'easeOutExpo'
            });
        });
    });
}

// Logout function
function logout() {
    const confirmed = confirm('Are you sure you want to logout?');
    if (confirmed) {
        fetch('/api/logout', { method: 'POST' })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Animate logout
                    anime({
                        targets: '.dashboard-container',
                        opacity: [1, 0],
                        duration: 400,
                        easing: 'easeInExpo',
                        complete: function() {
                            window.location.href = '/';
                        }
                    });
                }
            })
            .catch(error => console.error('Error:', error));
    }
}

// Copy to clipboard function (for IDs/emails)
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        // Show brief notification
        anime({
            targets: '.dashboard-main',
            duration: 0
        });
    }).catch(err => console.error('Error copying:', err));
}

// Make info values copyable
document.querySelectorAll('.info-value').forEach(value => {
    value.style.cursor = 'pointer';
    value.addEventListener('click', function() {
        copyToClipboard(this.textContent);
        
        // Show feedback
        const original = this.textContent;
        this.textContent = 'Copied!';
        this.style.color = '#43b581';
        
        setTimeout(() => {
            this.textContent = original;
            this.style.color = '';
        }, 1500);
    });
});
