// ==================== 粒子系统 ====================
class ParticleSystem {
    constructor(canvas) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.particles = [];
        this.particleCount = 60;
        this.connectionDistance = 120;
        this.mouse = { x: null, y: null };

        this.resize();
        this.init();
        this.bindEvents();
        this.animate();
    }

    resize() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
    }

    init() {
        this.particles = [];
        for (let i = 0; i < this.particleCount; i++) {
            this.particles.push({
                x: Math.random() * this.canvas.width,
                y: Math.random() * this.canvas.height,
                radius: Math.random() * 2 + 1,
                dx: (Math.random() - 0.5) * 0.5,
                dy: (Math.random() - 0.5) * 0.5,
                color: Math.random() > 0.5 ? '#8b5cf6' : '#06b6d4'
            });
        }
    }

    bindEvents() {
        window.addEventListener('resize', () => this.resize());
        window.addEventListener('mousemove', (e) => {
            this.mouse.x = e.x;
            this.mouse.y = e.y;
        });
        window.addEventListener('mouseout', () => {
            this.mouse.x = null;
            this.mouse.y = null;
        });
    }

    animate() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        this.particles.forEach((particle, i) => {
            particle.x += particle.dx;
            particle.y += particle.dy;

            if (particle.x < 0 || particle.x > this.canvas.width) particle.dx *= -1;
            if (particle.y < 0 || particle.y > this.canvas.height) particle.dy *= -1;

            if (this.mouse.x && this.mouse.y) {
                const dx = particle.x - this.mouse.x;
                const dy = particle.y - this.mouse.y;
                const dist = Math.sqrt(dx * dx + dy * dy);
                if (dist < 100) {
                    particle.x += dx * 0.02;
                    particle.y += dy * 0.02;
                }
            }

            this.ctx.beginPath();
            this.ctx.arc(particle.x, particle.y, particle.radius, 0, Math.PI * 2);
            this.ctx.fillStyle = particle.color;
            this.ctx.globalAlpha = 0.6;
            this.ctx.fill();

            for (let j = i + 1; j < this.particles.length; j++) {
                const other = this.particles[j];
                const dx = particle.x - other.x;
                const dy = particle.y - other.y;
                const dist = Math.sqrt(dx * dx + dy * dy);

                if (dist < this.connectionDistance) {
                    this.ctx.beginPath();
                    this.ctx.moveTo(particle.x, particle.y);
                    this.ctx.lineTo(other.x, other.y);
                    this.ctx.strokeStyle = `rgba(139, 92, 246, ${1 - dist / this.connectionDistance})`;
                    this.ctx.lineWidth = 0.5;
                    this.ctx.stroke();
                }
            }
        });

        this.ctx.globalAlpha = 1;
        requestAnimationFrame(() => this.animate());
    }
}

// ==================== 滚动进度条 ====================
function initScrollProgress() {
    const progressBar = document.querySelector('.scroll-progress');
    if (!progressBar) return;

    window.addEventListener('scroll', () => {
        const scrollTop = window.scrollY;
        const docHeight = document.documentElement.scrollHeight - window.innerHeight;
        const progress = (scrollTop / docHeight) * 100;
        progressBar.style.width = progress + '%';
    });
}

// ==================== 返回顶部按钮 ====================
function initBackToTop() {
    const btn = document.querySelector('.back-to-top');
    if (!btn) return;

    window.addEventListener('scroll', () => {
        if (window.scrollY > 300) {
            btn.classList.add('visible');
        } else {
            btn.classList.remove('visible');
        }
    });

    btn.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
}

// ==================== 页面切换动画 ====================
function initPageTransitions() {
    const mainContent = document.querySelector('.main-content');
    if (!mainContent) return;

    // 页面加载时触发动画
    mainContent.classList.add('visible');

    // 点击链接时添加退出动画
    document.querySelectorAll('a').forEach(link => {
        const href = link.getAttribute('href');
        if (href && !href.startsWith('#') && !href.startsWith('javascript')) {
            link.addEventListener('click', (e) => {
                if (link.target === '_blank') return;
                e.preventDefault();
                mainContent.classList.add('page-exit');
                setTimeout(() => {
                    window.location.href = href;
                }, 200);
            });
        }
    });
}

// ==================== 打字机效果 ====================
class Typewriter {
    constructor(element, text, speed = 80) {
        this.element = element;
        this.text = text;
        this.speed = speed;
        this.index = 0;
        this.start();
    }

    start() {
        const type = () => {
            if (this.index < this.text.length) {
                this.element.textContent += this.text.charAt(this.index);
                this.index++;
                setTimeout(type, this.speed);
            } else {
                // 打字完成后显示光标
                const cursor = document.querySelector('.typewriter-cursor');
                if (cursor) {
                    cursor.style.display = 'inline-block';
                }
            }
        };
        setTimeout(type, 800);
    }
}

function initTypewriter() {
    const typewriterEl = document.querySelector('.typewriter-text');
    if (typewriterEl) {
        const text = typewriterEl.getAttribute('data-text');
        new Typewriter(typewriterEl, text);
    }
}

// ==================== 骨架屏加载 ====================
function showSkeletons(container, count = 6) {
    let html = '';
    for (let i = 0; i < count; i++) {
        html += `
            <div class="skeleton-card">
                <div class="skeleton skeleton-image"></div>
                <div class="skeleton-content">
                    <div class="skeleton skeleton-title"></div>
                    <div class="skeleton skeleton-text"></div>
                    <div class="skeleton skeleton-text"></div>
                </div>
            </div>
        `;
    }
    container.innerHTML = html;
}

// ==================== 搜索功能 ====================
function initSearch() {
    const searchInput = document.querySelector('.search-input');
    if (!searchInput) return;

    let debounceTimer;

    searchInput.addEventListener('input', (e) => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            const query = e.target.value.trim();
            if (query.length >= 2) {
                performSearch(query);
            }
        }, 300);
    });
}

async function performSearch(query) {
    const resultsContainer = document.querySelector('.search-results');
    if (!resultsContainer) return;

    resultsContainer.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">搜索中...</p>';

    try {
        const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
        const articles = await response.json();

        if (articles.length === 0) {
            resultsContainer.innerHTML = `
                <div class="empty-state">
                    <div class="empty-illustration">🔍</div>
                    <h3>没有找到相关文章</h3>
                    <p>试试其他关键词吧</p>
                </div>
            `;
            return;
        }

        let html = '<div class="articles-list">';
        articles.forEach(article => {
            html += `
                <a href="/article/${article.id}" class="list-article-link">
                    <article class="list-article">
                        ${article.cover_image ? `
                            <div class="list-image">
                                <img src="${article.cover_image}" alt="${article.title}">
                            </div>
                        ` : ''}
                        <div class="list-content">
                            <span class="list-category">${article.category}</span>
                            <h2 class="list-title">${article.title}</h2>
                            <p class="list-excerpt">${article.content.replace(/<[^>]*>/g, '').substring(0, 100)}...</p>
                            <span class="list-date">${new Date(article.created_at).toLocaleDateString('zh-CN')}</span>
                        </div>
                    </article>
                </a>
            `;
        });
        html += '</div>';
        resultsContainer.innerHTML = html;

    } catch (error) {
        resultsContainer.innerHTML = '<p style="text-align: center; color: #ef4444;">搜索失败，请重试</p>';
    }
}

// ==================== 主题切换 ====================
const themeToggle = document.getElementById('theme-toggle');
const html = document.documentElement;

const savedTheme = localStorage.getItem('theme') || 'dark';
html.setAttribute('data-theme', savedTheme);
updateThemeIcon(savedTheme);

themeToggle.addEventListener('click', () => {
    const currentTheme = html.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
});

function updateThemeIcon(theme) {
    const icon = themeToggle?.querySelector('.theme-icon');
    if (icon) {
        icon.textContent = theme === 'dark' ? '☀️' : '🌙';
    }
}

// ==================== 页面初始化 ====================
document.addEventListener('DOMContentLoaded', () => {
    const canvas = document.getElementById('particles-canvas');
    if (canvas) {
        new ParticleSystem(canvas);
        setTimeout(() => {
            canvas.classList.add('visible');
        }, 100);
    }

    initScrollProgress();
    initBackToTop();
    initPageTransitions();
    initTypewriter();
    initSearch();
});
