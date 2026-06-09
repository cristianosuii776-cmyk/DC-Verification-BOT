// Verification page script

document.addEventListener('DOMContentLoaded', function() {
    loadUserInfo();
    setupFormSubmission();
    animateVerifyPage();
    renderRecaptchaWidget();
});

function getQueryParam(name) {
    const params = new URLSearchParams(window.location.search);
    return params.get(name);
}

// Load user information from query string
function loadUserInfo() {
    const userId = getQueryParam('user');
    const usernameEl = document.getElementById('userUsername');
    const avatarEl = document.getElementById('userAvatar');

    if (!userId) {
        showError('Verification link is missing a user ID.');
        if (usernameEl) usernameEl.textContent = 'Unknown user';
        return;
    }

    usernameEl.textContent = `Discord user ${userId}`;
    if (avatarEl) {
        avatarEl.textContent = userId.charAt(0).toUpperCase();
    }
}

function renderRecaptchaWidget() {
    const siteKey = window.RECAPTCHA_SITE_KEY;
    if (!siteKey) {
        showError('Missing reCAPTCHA site key. Please set window.RECAPTCHA_SITE_KEY.');
        return;
    }

    const renderWidget = () => {
        if (typeof grecaptcha === 'undefined' || !grecaptcha.render) {
            showError('reCAPTCHA failed to load. Refresh the page.');
            return;
        }

        grecaptcha.render('recaptchaContainer', {
            sitekey: siteKey,
            theme: 'dark'
        });
    };

    if (window.grecaptcha && window.grecaptcha.render) {
        renderWidget();
    } else {
        window.__verifyRenderCallback = renderWidget;
    }
}

// Setup form submission
function setupFormSubmission() {
    const form = document.getElementById('verifyForm');
    if (!form) return;

    form.addEventListener('submit', function(e) {
        e.preventDefault();

        const userId = getQueryParam('user');
        if (!userId) {
            showError('User ID not found in verification link.');
            return;
        }

        const recaptchaToken = grecaptcha.getResponse();
        if (!recaptchaToken) {
            showError('Please complete the reCAPTCHA');
            return;
        }

        const submitBtn = form.querySelector('button[type="submit"]');
        const btnText = submitBtn.querySelector('span:first-child');
        const btnLoader = submitBtn.querySelector('.btn-loader');
        
        submitBtn.disabled = true;
        btnText.style.display = 'none';
        btnLoader.style.display = 'inline-block';

        fetch('/api/verify', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                token: recaptchaToken,
                userId: userId
            })
        })
        .then(response => response.json())
        .then(data => {
            submitBtn.disabled = false;
            btnText.style.display = 'inline';
            btnLoader.style.display = 'none';

            if (data.success) {
                showSuccess(data.message || 'Verification completed successfully!');
                animateSuccess();
                setTimeout(() => {
                    window.location.href = '/dashboard';
                }, 1500);
            } else {
                showError(data.message || 'Verification failed');
                if (typeof grecaptcha !== 'undefined') grecaptcha.reset();
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showError('An error occurred. Please try again.');
            submitBtn.disabled = false;
            btnText.style.display = 'inline';
            btnLoader.style.display = 'none';
            if (typeof grecaptcha !== 'undefined') grecaptcha.reset();
        });
    });
}

// Show error alert
function showError(message) {
    hideAllAlerts();
    const alert = document.getElementById('errorAlert');
    document.getElementById('errorMessage').textContent = message;
    alert.style.display = 'block';
    
    anime({
        targets: alert,
        opacity: [0, 1],
        translateY: [-10, 0],
        duration: 300,
        easing: 'easeOutExpo'
    });
}

// Show success alert
function showSuccess(message) {
    hideAllAlerts();
    const alert = document.getElementById('successAlert');
    document.getElementById('successMessage').textContent = message;
    alert.style.display = 'block';
    
    anime({
        targets: alert,
        opacity: [0, 1],
        translateY: [-10, 0],
        duration: 300,
        easing: 'easeOutExpo'
    });
}

// Show info alert
function showInfo(message) {
    hideAllAlerts();
    const alert = document.getElementById('infoAlert');
    document.getElementById('infoMessage').textContent = message;
    alert.style.display = 'block';
    
    anime({
        targets: alert,
        opacity: [0, 1],
        translateY: [-10, 0],
        duration: 300,
        easing: 'easeOutExpo'
    });
}

// Hide all alerts
function hideAllAlerts() {
    document.getElementById('errorAlert').style.display = 'none';
    document.getElementById('successAlert').style.display = 'none';
    document.getElementById('infoAlert').style.display = 'none';
}

// Animate verify page on load
function animateVerifyPage() {
    anime.timeline()
        .add({
            targets: '.verify-card',
            opacity: [0, 1],
            translateX: [-30, 0],
            duration: 600,
            easing: 'easeOutExpo'
        })
        .add({
            targets: '.verify-animation',
            opacity: [0, 1],
            translateX: [30, 0],
            duration: 600,
            easing: 'easeOutExpo'
        }, 0)
        .add({
            targets: '.verify-header',
            opacity: [0, 1],
            translateY: [-10, 0],
            duration: 500,
            easing: 'easeOutExpo'
        }, 100)
        .add({
            targets: '.user-info',
            opacity: [0, 1],
            scale: [0.9, 1],
            duration: 500,
            easing: 'easeOutExpo'
        }, 200);
}

// Animate success
function animateSuccess() {
    const checkmark = document.querySelector('.animated-checkmark');
    if (checkmark) {
        anime.timeline()
            .add({
                targets: checkmark,
                scale: [0.5, 1.2, 1],
                duration: 600,
                easing: 'easeOutExpo'
            })
            .add({
                targets: checkmark,
                opacity: [1, 0],
                scale: 1.5,
                duration: 300,
                easing: 'easeOutExpo',
                offset: 800
            });
    }
}

// Logout function
function logout(e) {
    if (e) e.preventDefault();
    
    fetch('/api/logout', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                window.location.href = '/';
            }
        })
        .catch(error => console.error('Error:', error));
}
