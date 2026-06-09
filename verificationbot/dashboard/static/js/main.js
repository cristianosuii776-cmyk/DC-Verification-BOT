// Main JavaScript file - shared functionality

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Setup event listeners
    setupGlobalEventListeners();
    
    // Check for any global notifications
    checkNotifications();
}

function setupGlobalEventListeners() {
    // Close alerts on click
    document.querySelectorAll('.alert').forEach(alert => {
        const closeBtn = alert.querySelector('.close-btn');
        if (closeBtn) {
            closeBtn.addEventListener('click', function() {
                anime({
                    targets: alert,
                    opacity: [1, 0],
                    translateY: [0, -10],
                    duration: 300,
                    easing: 'easeOutExpo',
                    complete: function() {
                        alert.style.display = 'none';
                    }
                });
            });
        }
    });

    // Add smooth scroll behavior
    document.querySelectorAll('a[href*="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            if (href !== '#' && document.querySelector(href)) {
                e.preventDefault();
                const target = document.querySelector(href);
                anime({
                    targets: window,
                    scrollTop: target.offsetTop,
                    duration: 800,
                    easing: 'easeInOutQuart'
                });
            }
        });
    });
}

function checkNotifications() {
    // Check for notification in URL params
    const params = new URLSearchParams(window.location.search);
    const notification = params.get('notification');
    
    if (notification) {
        showNotification(notification, 'info');
    }
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <span>${message}</span>
            <button class="close-btn">✕</button>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    anime({
        targets: notification,
        opacity: [0, 1],
        translateY: [-20, 0],
        duration: 400,
        easing: 'easeOutExpo'
    });

    // Auto remove after 5 seconds
    setTimeout(() => {
        anime({
            targets: notification,
            opacity: [1, 0],
            translateY: [0, -20],
            duration: 300,
            easing: 'easeInExpo',
            complete: function() {
                notification.remove();
            }
        });
    }, 5000);

    notification.querySelector('.close-btn').addEventListener('click', function() {
        anime({
            targets: notification,
            opacity: [1, 0],
            translateY: [0, -20],
            duration: 300,
            easing: 'easeInExpo',
            complete: function() {
                notification.remove();
            }
        });
    });
}

// Utility functions
const Utils = {
    // Check if element is in viewport
    isInViewport(element) {
        const rect = element.getBoundingClientRect();
        return (
            rect.top >= 0 &&
            rect.left >= 0 &&
            rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
            rect.right <= (window.innerWidth || document.documentElement.clientWidth)
        );
    },

    // Debounce function
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    // Format date
    formatDate(date) {
        return new Date(date).toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        });
    },

    // API request helper
    async apiRequest(endpoint, options = {}) {
        const defaultOptions = {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        };

        const finalOptions = { ...defaultOptions, ...options };
        
        try {
            const response = await fetch(endpoint, finalOptions);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('API request error:', error);
            throw error;
        }
    }
};

// Export for use in other scripts
window.Utils = Utils;
