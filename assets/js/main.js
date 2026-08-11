// ============================================================
// 云安华通官网 - 主交互脚本
// 包含：粒子动画、滚动动画、数字计数器、导航栏效果
// ============================================================

document.addEventListener('DOMContentLoaded', () => {
  initNavbar();
  initMobileMenu();
  initParticles();
  initScrollAnimate();   // 新动画系统 [data-animate]
  initScrollReveal();    // 旧动画系统 .reveal（兼容）
  initCounters();
});

// ========== 导航栏滚动效果 ==========
function initNavbar() {
  const navbar = document.getElementById('navbar');
  if (!navbar) return;
  let ticking = false;
  window.addEventListener('scroll', () => {
    if (!ticking) {
      requestAnimationFrame(() => {
        navbar.classList.toggle('scrolled', window.scrollY > 50);
        ticking = false;
      });
      ticking = true;
    }
  });
}

// ========== 移动端菜单 ==========
function initMobileMenu() {
  const toggle = document.getElementById('menuToggle') || document.getElementById('mobileMenuBtn');
  const links = document.getElementById('navLinks');
  if (!toggle || !links) return;

  function toggleMenu() {
    const isActive = !links.classList.contains('active');
    toggle.classList.toggle('active', isActive);
    links.classList.toggle('active', isActive);
    document.body.style.overflow = isActive ? 'hidden' : '';
  }

  function closeMenu() {
    toggle.classList.remove('active');
    links.classList.remove('active');
    document.body.style.overflow = '';
  }

  // 同时绑定 click 和 touchend，确保移动端可靠触发
  toggle.addEventListener('click', function(e) { e.preventDefault(); toggleMenu(); });
  toggle.addEventListener('touchend', function(e) { e.preventDefault(); toggleMenu(); });

  // 点击菜单链接后关闭
  links.querySelectorAll('a').forEach(a => {
    a.addEventListener('click', closeMenu);
  });

  // 点击菜单外部区域关闭（移动端重要）
  document.addEventListener('click', function(e) {
    if (links.classList.contains('active') &&
        !links.contains(e.target) &&
        !toggle.contains(e.target)) {
      closeMenu();
    }
  });

  // 滑动手势关闭（向右滑动关闭侧边栏）
  let touchStartX = 0;
  links.addEventListener('touchstart', function(e) {
    touchStartX = e.touches[0].clientX;
  }, { passive: true });
  links.addEventListener('touchmove', function(e) {
    if (e.touches[0].clientX - touchStartX > 80) {
      closeMenu();
    }
  }, { passive: true });
}

// ========== 粒子网络动画 (Canvas) ==========
function initParticles() {
  // 兼容不同页面上的 Canvas ID
  const canvas = document.getElementById('heroCanvas') || document.getElementById('particle-canvas') || document.getElementById('productHeroCanvas');
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  let width, height, particles, mouse;

  function resize() {
    width = canvas.width = canvas.offsetWidth;
    height = canvas.height = canvas.offsetHeight;
  }

  class Particle {
    constructor(x, y) {
      this.x = Number.isFinite(x) ? x : Math.random() * width;
      this.y = Number.isFinite(y) ? y : Math.random() * height;
      this.vx = (Math.random() - 0.5) * 0.5;
      this.vy = (Math.random() - 0.5) * 0.5;
      this.radius = Math.max(1, Math.random() * 2 + 1);
      this.opacity = Math.random() * 0.4 + 0.2;
    }

    update() {
      this.x += this.vx;
      this.y += this.vy;

      if (this.x < 0 || this.x > width) this.vx *= -1;
      if (this.y < 0 || this.y > height) this.vy *= -1;

      this.x = Math.max(0, Math.min(width, this.x));
      this.y = Math.max(0, Math.min(height, this.y));

      // 鼠标排斥
      if (mouse && mouse.x !== null && mouse.y !== null) {
        const dx = this.x - mouse.x;
        const dy = this.y - mouse.y;
        const dist = Math.sqrt(dx * dx + dy * dy);
        if (dist < 120 && dist > 0) {
          const force = (120 - dist) / 120 * 0.02;
          this.vx += (dx / dist) * force;
          this.vy += (dy / dist) * force;
        }
      }

      // 速度限制
      const speed = Math.sqrt(this.vx * this.vx + this.vy * this.vy);
      if (speed > 1.5) {
        this.vx = (this.vx / speed) * 1.5;
        this.vy = (this.vy / speed) * 1.5;
      }
    }

    draw() {
      ctx.beginPath();
      ctx.arc(this.x, this.y, Math.max(0.5, this.radius), 0, Math.PI * 2);
      ctx.fillStyle = `rgba(0, 212, 255, ${this.opacity})`;
      ctx.fill();
    }
  }

  function initParticleArray() {
    const count = Math.min(80, Math.floor((width * height) / 14000));
    particles = [];
    for (let i = 0; i < count; i++) {
      particles.push(new Particle());
    }
  }

  function drawLines() {
    const maxDist = 160;
    for (let i = 0; i < particles.length; i++) {
      for (let j = i + 1; j < particles.length; j++) {
        const dx = particles[i].x - particles[j].x;
        const dy = particles[i].y - particles[j].y;
        const dist = Math.sqrt(dx * dx + dy * dy);

        if (dist < maxDist) {
          const opacity = (1 - dist / maxDist) * 0.15;
          ctx.beginPath();
          ctx.moveTo(particles[i].x, particles[i].y);
          ctx.lineTo(particles[j].x, particles[j].y);
          ctx.strokeStyle = `rgba(0, 212, 255, ${opacity})`;
          ctx.lineWidth = 0.6;
          ctx.stroke();
        }
      }
    }
  }

  function animate() {
    ctx.clearRect(0, 0, width, height);
    particles.forEach(p => {
      p.update();
      p.draw();
    });
    drawLines();
    requestAnimationFrame(animate);
  }

  // 鼠标跟踪
  mouse = { x: null, y: null };
  canvas.addEventListener('mousemove', e => {
    const rect = canvas.getBoundingClientRect();
    mouse.x = e.clientX - rect.left;
    mouse.y = e.clientY - rect.top;
  });
  canvas.addEventListener('mouseleave', () => { mouse.x = null; mouse.y = null; });

  resize();
  initParticleArray();
  animate();

  window.addEventListener('resize', () => {
    resize();
    initParticleArray();
  });

  // 减少动效偏好
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    canvas.style.display = 'none';
  }
}

// ========== 滚动显示动画（新系统：[data-animate]） ==========
function initScrollAnimate() {
  const items = document.querySelectorAll('[data-animate]');
  if (!items.length) return;

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        const el = entry.target;
        const delay = parseInt(el.dataset.delay) || 0;
        setTimeout(() => el.classList.add('animated'), delay);
        observer.unobserve(el);
      }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });

  items.forEach(el => observer.observe(el));
}

// ========== 滚动显示动画（旧系统：.reveal，兼容） ==========
function initScrollReveal() {
  const reveals = document.querySelectorAll('.reveal');
  if (!reveals.length) return;

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry, index) => {
      if (entry.isIntersecting) {
        setTimeout(() => entry.target.classList.add('visible'), index * 80);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });

  reveals.forEach(el => observer.observe(el));
}

// ========== 数字滚动计数器 ==========
function initCounters() {
  // 支持 data-target（旧）和 data-count（新）两种属性
  const counters = document.querySelectorAll('.stat-number[data-target], .stat-number[data-count]');
  if (!counters.length) return;

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        animateCounter(entry.target);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.5 });

  counters.forEach(el => observer.observe(el));
}

function animateCounter(el) {
  const target = parseFloat(el.dataset.count || el.dataset.target);
  if (isNaN(target)) return;

  const isFloat = target % 1 !== 0;
  const duration = 2000;
  const startTime = performance.now();

  function update(currentTime) {
    const elapsed = currentTime - startTime;
    const progress = Math.min(elapsed / duration, 1);

    // easeOutExpo
    const eased = progress === 1 ? 1 : 1 - Math.pow(2, -10 * progress);
    const current = target * eased;

    // 保留原来的后缀 HTML（如 <span>%</span>）
    const suffix = el.querySelector('span') ? el.querySelector('span').outerHTML : '';
    el.innerHTML = (isFloat ? current.toFixed(1) : Math.round(current)) + suffix;

    if (progress < 1) requestAnimationFrame(update);
  }

  requestAnimationFrame(update);
}
