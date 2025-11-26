document.addEventListener("DOMContentLoaded", function () {
  // Initialize animations
  AOS.init({
    duration: 800,
    easing: "ease-out-quad",
    once: true,
    offset: 100,
  });

  // Initialize particles
  initParticles();

  const chatMessages = document.getElementById("chat-messages");
  const quickBtns = document.querySelectorAll(".quick-btn");
  const sendBtn = document.getElementById("sendBtn");

  // وظيفة لإضافة رسالة بوت
  function addBotMessage(text) {
    const messageDiv = document.createElement("div");
    messageDiv.className = "bot-message";
    const contentDiv = document.createElement("div");
    contentDiv.className = "message-content";
    contentDiv.innerHTML = `<p>${text}</p>`;
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  // --- 1) عرض نتيجة تقييم السيرة من sessionStorage عند الفتح ---
  const raw = sessionStorage.getItem("cv_rank_result");
  if (raw) {
    const res = JSON.parse(raw);

    // عرض feedback
    if (res.feedback) {
      addBotMessage(res.feedback);
    }
    // عرض score
    if (res.score !== undefined) {
      addBotMessage(`Score: ${res.score}`);
    }
    // عرض matched_skills
    if (res.matched_skills && res.matched_skills.length) {
      addBotMessage(`Matched Skills: ${res.matched_skills.join(", ")}`);
    }
    // عرض missing_skills
    if (res.missing_skills && res.missing_skills.length) {
      addBotMessage(`Missing Skills: ${res.missing_skills.join(", ")}`);
    }
    // عرض Q&A إضافية إن وجدت
    if (res.qna) {
      if (res.qna.how_to_improve) {
        addBotMessage(`How to improve: ${res.qna.how_to_improve}`);
      }
      if (res.qna.strongest_skills) {
        addBotMessage(`Strongest Skills: ${res.qna.strongest_skills}`);
      }
      if (res.qna.weak_areas) {
        addBotMessage(`Weak Areas: ${res.qna.weak_areas}`);
      }
    }
  }

  function sendMessageToBot(message, job) {
    fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: message, job: job }),
    })
      .then((response) => response.json())
      .then((data) => {
        if (data.feedback) {
          addBotMessage(data.feedback);
        } else {
          addBotMessage("مفيش رد راجع من السيرفر.");
        }
      })
      .catch((error) => {
        console.error("Error in chat request:", error);
        addBotMessage("حصل خطأ أثناء الاتصال بالسيرفر.");
      });
  }

  // المعالجات للزرّ
  if (sendBtn) {
    sendBtn.addEventListener("click", function () {
      const message = document.getElementById("userInput").value;
      const job = document.getElementById("jobSelect").value;
      if (message.trim() !== "") {
        addBotMessage("جاري التحليل...");
        sendMessageToBot(message, job);
      }
    });
  }

  quickBtns.forEach((btn) => {
    btn.addEventListener("click", function () {
      const question = this.textContent;
      addBotMessage(`You asked: ${question}`);

      setTimeout(() => {
        let response = "";
        if (question.includes("improve")) {
          response =
            "To improve your CV: 1) Add quantifiable achievements 2) Use relevant keywords 3) Highlight soft skills";
        } else if (question.includes("strongest")) {
          response =
            "Your strongest skills: Python (Advanced), Project Management (5 years), Data Analysis (Expert)";
        } else if (question.includes("weak")) {
          response =
            "Areas needing improvement: 1) Certifications 2) Detailed project descriptions 3) Technical skills depth";
        }
        addBotMessage(response);
      }, 800);
    });
  });
});

function initParticles() {
  const canvas = document.querySelector(".particles");
  if (!canvas) return;

  const ctx = canvas.getContext("2d");
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;

  let particles = [];
  const particleCount = Math.floor(
    (window.innerWidth * window.innerHeight) / 5000
  );

  for (let i = 0; i < particleCount; i++) {
    particles.push({
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      size: Math.random() * 3 + 1,
      speedX: Math.random() * 1 - 0.5,
      speedY: Math.random() * 1 - 0.5,
      opacity: Math.random() * 0.5 + 0.3,
    });
  }

  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    particles.forEach((p) => {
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
