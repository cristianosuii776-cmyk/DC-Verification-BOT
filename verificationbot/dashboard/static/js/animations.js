// Main animations file using anime.js

document.addEventListener('DOMContentLoaded', function() {
    // Animate hero title on page load
    if (document.querySelector('.hero-title')) {
        animateHeroTitle();
    }

    // Animate feature cards on scroll
    if (document.querySelector('.feature-card')) {
        animateOnScroll();
    }

    // Animate step cards
    if (document.querySelector('.step')) {
        animateSteps();
    }
});

// Hero Title Animation
function animateHeroTitle() {
    const title = document.querySelector('.hero-title');
    if (!title) return;

    anime.timeline()
        .add({
            targets: '.hero-title',
            opacity: [0, 1],
            translateY: [20, 0],
            duration: 800,
            easing: 'easeOutExpo'
        }, 0)
        .add({
            targets: '.hero-subtitle',
            opacity: [0, 1],
            translateY: [20, 0],
            duration: 800,
            easing: 'easeOutExpo'
        }, 200)
        .add({
            targets: '.btn-primary',
            opacity: [0, 1],
            translateY: [20, 0],
            duration: 800,
            easing: 'easeOutExpo'
        }, 400);
}

// Animate on scroll
function animateOnScroll() {
    const cards = document.querySelectorAll('.feature-card');
    const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry, index) => {
            if (entry.isIntersecting && !entry.target.classList.contains('animated')) {
                entry.target.classList.add('animated');
                anime({
                    targets: entry.target,
                    opacity: [0, 1],
                    translateY: [30, 0],
                    duration: 600,
                    delay: index * 100,
                    easing: 'easeOutExpo'
                });
            }
        });
    }, { threshold: 0.1 });

    cards.forEach(card => observer.observe(card));
}

// Animate steps
function animateSteps() {
    const steps = document.querySelectorAll('.step');
    const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry, index) => {
            if (entry.isIntersecting && !entry.target.classList.contains('animated')) {
                entry.target.classList.add('animated');
                anime({
                    targets: entry.target,
                    opacity: [0, 1],
                    scale: [0.9, 1],
                    duration: 600,
                    delay: index * 150,
                    easing: 'easeOutExpo'
                });
            }
        });
    }, { threshold: 0.1 });

    steps.forEach(step => observer.observe(step));
}

// Smooth scroll for navigation links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            anime({
                targets: 'html, body',
                scrollTop: target.offsetTop,
                duration: 1000,
                easing: 'easeInOutQuart'
            });
        }
    });
});

// Animate buttons on hover
document.querySelectorAll('.btn').forEach(btn => {
    btn.addEventListener('mouseenter', function() {
        anime({
            targets: this,
            scale: 1.05,
            duration: 300,
            easing: 'easeOutExpo'
        });
    });

    btn.addEventListener('mouseleave', function() {
        anime({
            targets: this,
            scale: 1,
            duration: 300,
            easing: 'easeOutExpo'
        });
    });
});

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
