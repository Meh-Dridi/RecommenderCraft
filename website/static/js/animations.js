// RecommenderCraft Animations and Interactions

document.addEventListener('DOMContentLoaded', function() {
    // Add fade-in class to main content
    const mainContent = document.querySelector('main');
    if (mainContent) {
        mainContent.classList.add('fade-in');
    }
    
    // Add slide-in animation to cards
    const cards = document.querySelectorAll('.card');
    if (cards.length > 0) {
        cards.forEach((card, index) => {
            // Stagger the animations
            setTimeout(() => {
                card.classList.add('slide-in');
            }, 100 * index);
        });
    }
    
    // Add pulse animation to the submit button
    const submitBtn = document.querySelector('button[type="submit"]');
    if (submitBtn) {
        submitBtn.classList.add('pulse');
    }
    
    // Animate recommendation headers
    const recommendationHeader = document.querySelector('.recommendation-header');
    if (recommendationHeader) {
        recommendationHeader.classList.add('fade-in');
    }
    
    // Add hover effects to navbar items
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-3px)';
        });
        
        item.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
    
    // Typing effect for the recommendation form placeholder
    const queryTextarea = document.getElementById('query');
    if (queryTextarea) {
        const placeholders = [
            "I want a quick vegetarian dinner recipe...",
            "Looking for a chocolate dessert for a party...",
            "Need a healthy breakfast idea...",
            "Craving something spicy with chicken...",
            "Want to make an Italian pasta dish..."
        ];
        
        let currentPlaceholder = 0;
        let charIndex = 0;
        let isDeleting = false;
        let typingSpeed = 70;
        
        function typeEffect() {
            const currentText = placeholders[currentPlaceholder];
            
            if (isDeleting) {
                // Deleting text
                queryTextarea.setAttribute('placeholder', currentText.substring(0, charIndex));
                charIndex--;
                typingSpeed = 30;
                
                if (charIndex === 0) {
                    isDeleting = false;
                    currentPlaceholder = (currentPlaceholder + 1) % placeholders.length;
                    typingSpeed = 500; // Pause before typing next placeholder
                }
            } else {
                // Typing text
                queryTextarea.setAttribute('placeholder', currentText.substring(0, charIndex));
                charIndex++;
                typingSpeed = 70;
                
                if (charIndex > currentText.length) {
                    isDeleting = true;
                    typingSpeed = 1500; // Pause before deleting
                }
            }
            
            setTimeout(typeEffect, typingSpeed);
        }
        
        // Start the typing effect
        setTimeout(typeEffect, 1000);
    }
    
    // Add parallax effect to carousel images
    const carouselImages = document.querySelectorAll('.carousel-image');
    if (carouselImages.length > 0) {
        window.addEventListener('scroll', function() {
            const scrollPosition = window.scrollY;
            
            carouselImages.forEach(image => {
                // Apply a subtle parallax effect
                image.style.transform = `translateY(${scrollPosition * 0.1}px)`;
            });
        });
    }
    
    // Add smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            
            const targetId = this.getAttribute('href');
            if (targetId !== '#') {
                document.querySelector(targetId).scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });
});
