document.addEventListener('DOMContentLoaded', function() {
    // Initialize animations
    AOS.init({
        duration: 800,
        easing: 'ease-out-quad',
        once: true,
        offset: 100
    });

    // Initialize particles
    initParticles();

    const chatMessages = document.getElementById('chat-messages');
    const quickBtns = document.querySelectorAll('.quick-btn');

    // Add message to chat
    function addBotMessage(text) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'bot-message';
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.innerHTML = `<p>${text}</p>`;
        
        messageDiv.appendChild(contentDiv);
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // Quick buttons functionality
    quickBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const question = this.textContent;
            addBotMessage(`You asked: ${question}`);
            
            // Simulate bot response
            setTimeout(() => {
                let response = "";
                if (question.includes("improve")) {
                    response = "To improve your CV: 1) Add quantifiable achievements 2) Use relevant keywords 3) Highlight soft skills";
                } else if (question.includes("strongest")) {
                    response = "Your strongest skills: Python (Advanced), Project Management (5 years), Data Analysis (Expert)";
                } else if (question.includes("weak")) {
                    response = "Areas needing improvement: 1) Certifications 2) Detailed project descriptions 3) Technical skills depth";
                }
                addBotMessage(response);
            }, 800);
        });
    });
});

// Particles effect
function initParticles() {
    const canvas = document.querySelector('.particles');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    
    let particles = [];
    const particleCount = Math.floor(window.innerWidth * window.innerHeight / 5000);
    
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
    
    function animate() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        particles.forEach(p => {
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(99, 102, 241, ${p.opacity})`;
            ctx.fill();
            
            p.x += p.speedX;
            p.y += p.speedY;
            
            if (p.x < 0 || p.x > canvas.width) p.speedX *= -1;
            if (p.y < 0 || p.y > canvas.height) p.speedY *= -1;
        });
        
        requestAnimationFrame(animate);
    }
    
    animate();
}