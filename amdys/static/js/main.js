document.addEventListener('DOMContentLoaded', function() {
    // Initialize animations
    AOS.init({
        duration: 800,
        easing: 'ease-out-quad',
        once: true,
        offset: 100
    });

    // Initialize features
    initParticles();
    setupMobileMenu();
    setupFileUpload();
    setupMessageForm();
    setupProceedButton();
    setupJobDropdown();
    fixHeroHeight();
    
    // Recalculate on window resize
    window.addEventListener('resize', function() {
        fixHeroHeight();
    });
});

// Particles effect
function initParticles() {
    const canvas = document.querySelector('.particles');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    let particles = [];
    const particleCount = window.innerWidth < 768 ? 30 : 80;
    
    function resizeCanvas() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    }
    
    function createParticles() {
        particles = [];
        for (let i = 0; i < particleCount; i++) {
            particles.push({
                x: Math.random() * canvas.width,
                y: Math.random() * canvas.height,
                size: Math.random() * 3 + 1,
                speedX: Math.random() * 1 - 0.5,
                speedY: Math.random() * 1 - 0.5,
                opacity: Math.random() * 0.5 + 0.3
            });
        }
    }
    
    function drawParticles() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        particles.forEach(p => {
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(99, 102, 241, ${p.opacity})`;
            ctx.fill();
            
            // Move particles
            p.x += p.speedX;
            p.y += p.speedY;
            
            // Bounce particles at edges
            if (p.x < 0 || p.x > canvas.width) p.speedX *= -1;
            if (p.y < 0 || p.y > canvas.height) p.speedY *= -1;
        });
        
        requestAnimationFrame(drawParticles);
    }
    
    // Initialize particles
    resizeCanvas();
    createParticles();
    drawParticles();
    
    // Reset on resize
    window.addEventListener('resize', function() {
        resizeCanvas();
        createParticles();
    });
}

// Mobile menu functionality
function setupMobileMenu() {
    const menuBtn = document.querySelector('.mobile-menu-btn');
    const sidebar = document.querySelector('.sidebar');
    
    if (!menuBtn || !sidebar) return;
    
    menuBtn.addEventListener('click', function() {
        menuBtn.classList.toggle('active');
        sidebar.classList.toggle('open');
    });
    
    // Close menu when clicking links
    document.querySelectorAll('.sidebar .nav-link').forEach(link => {
        link.addEventListener('click', function() {
            menuBtn.classList.remove('active');
            sidebar.classList.remove('open');
        });
    });
    
    // Change navbar color on scroll
    window.addEventListener('scroll', function() {
        const navbar = document.querySelector('.navbar');
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    });
}

// File upload functionality
function setupFileUpload() {
    const uploadBox = document.querySelector('.upload-box');
    const fileInput = document.getElementById('cv-upload');
    const uploadText = document.querySelector('.upload-text');
    const uploadBtn = document.querySelector('.upload-btn');
    const proceedBtn = document.getElementById('proceed-btn');
    
    if (!uploadBox || !fileInput || !uploadText || !uploadBtn || !proceedBtn) return;
    
    // Handle drag and drop
    uploadBox.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadBox.classList.add('drag-over');
    });
    
    uploadBox.addEventListener('dragleave', () => {
        uploadBox.classList.remove('drag-over');
    });
    
    uploadBox.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadBox.classList.remove('drag-over');
        if (e.dataTransfer.files.length) {
            fileInput.files = e.dataTransfer.files;
            updateFileName();
        }
    });
    
    // Handle file selection
    fileInput.addEventListener('change', updateFileName);
    
    function updateFileName() {
        if (fileInput.files.length) {
            const fileName = fileInput.files[0].name;
            uploadText.textContent = `Selected: ${fileName}`;
            proceedBtn.style.display = 'flex';
        }
    }
}

// Message form functionality
function setupMessageForm() {
    const messageForm = document.querySelector('.message-form');
    
    if (messageForm) {
        messageForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            // Get form values
            const name = document.getElementById('user-name').value;
            const email = document.getElementById('user-email').value;
            const subject = document.getElementById('message-subject').value;
            const message = document.getElementById('user-message').value;
            
            // Here you would typically send the data to your server
            console.log('Message submitted:', { name, email, subject, message });
            
            // Show success message
            alert('Thank you for your message! We will contact you soon.');
            messageForm.reset();
        });
    }
}

// Proceed button functionality
function setupProceedButton() {
    const proceedBtn = document.getElementById('proceed-btn');
    
    if (!proceedBtn) return;
    
    // When button is clicked
    proceedBtn.addEventListener('click', function() {
        // Show loading message
        this.innerHTML = 'In progress... <span class="loading-dots"></span>';
        
        // Redirect user after 2 seconds
        setTimeout(() => {
            window.location.href = 'chatbot.html';
        }, 2000);
    });
}

// Job dropdown functionality
function setupJobDropdown() {
    const dropdownBtn = document.getElementById('jobDropdownBtn');
    const dropdownContent = document.getElementById('jobDropdown');
    const successMessage = document.getElementById('successMessage');
    const selectedJobText = document.getElementById('selectedJobText');
    const uploadText = document.querySelector('.upload-text');
    const uploadInput = document.getElementById('cv-upload');
    const uploadLabel = document.querySelector('label[for="cv-upload"]');
    const proceedBtn = document.getElementById('proceed-btn');

    if (!dropdownBtn || !dropdownContent || !successMessage || !selectedJobText) return;

    // إخفاء العناصر المرتبطة بالرفع في البداية
    uploadInput.disabled = true;
    uploadLabel.style.display = 'none';
    proceedBtn.style.display = 'none';

    // Toggle dropdown visibility
    dropdownBtn.addEventListener('click', function(e) {
        e.stopPropagation();
        dropdownContent.style.display = dropdownContent.style.display === 'block' ? 'none' : 'block';
    });

    // Handle job selection
    document.querySelectorAll('.dropdown-content a').forEach(item => {
        item.addEventListener('click', function(e) {
            e.preventDefault();
            const selectedJob = this.getAttribute('data-job');
            
            // Update UI
            dropdownBtn.textContent = selectedJob;
            dropdownContent.style.display = 'none';
            selectedJobText.textContent = selectedJob;
            successMessage.style.display = 'flex';
            setTimeout(() => {
                successMessage.style.opacity = '1';
            }, 10);
            
            // تفعيل حقل الرفع وإظهار الزر
            uploadText.textContent = "Drag & drop your CV here or click to browse";
            uploadInput.disabled = false;
            uploadLabel.style.display = 'inline-block';
        });
    });

    // Close dropdown when clicking outside
    document.addEventListener('click', function() {
        dropdownContent.style.display = 'none';
    });

    // عند اختيار ملف، إظهار زر Proceed
    uploadInput.addEventListener('change', function() {
        if (this.files.length > 0) {
            proceedBtn.style.display = 'flex';
        }
    });
}
// Adjust hero section height
function fixHeroHeight() {
    const hero = document.querySelector('.hero');
    if (!hero) return;
    
    const navbarHeight = document.querySelector('.navbar').offsetHeight;
    hero.style.minHeight = `calc(100vh - ${navbarHeight}px)`;
}