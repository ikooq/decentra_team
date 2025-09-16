// Simple client-side router for SPA-like navigation
class Router {
    constructor() {
        this.routes = new Map();
        this.currentRoute = null;
        this.init();
    }

    // Initialize router
    init() {
        // Listen for popstate events (back/forward buttons)
        window.addEventListener('popstate', (e) => {
            this.handleRoute(e.state);
        });

        // Listen for link clicks
        document.addEventListener('click', (e) => {
            const link = e.target.closest('a[data-router]');
            if (link) {
                e.preventDefault();
                this.navigate(link.href);
            }
        });

        // Handle initial route
        this.handleRoute(window.location.pathname);
    }

    // Add route
    addRoute(path, handler) {
        this.routes.set(path, handler);
    }

    // Navigate to route
    navigate(path) {
        if (path === window.location.pathname) return;

        // Update URL without page reload
        window.history.pushState({ path }, '', path);
        this.handleRoute(path);
    }

    // Handle route change
    handleRoute(path) {
        // Find matching route
        let matchedRoute = null;
        let params = {};

        for (const [routePath, handler] of this.routes) {
            const match = this.matchRoute(routePath, path);
            if (match) {
                matchedRoute = handler;
                params = match.params;
                break;
            }
        }

        if (matchedRoute) {
            this.currentRoute = path;
            matchedRoute(params);
        } else {
            // Default behavior for unmatched routes
            this.handleDefaultRoute(path);
        }
    }

    // Match route with parameters
    matchRoute(routePath, currentPath) {
        const routeParts = routePath.split('/');
        const pathParts = currentPath.split('/');

        if (routeParts.length !== pathParts.length) {
            return null;
        }

        const params = {};
        for (let i = 0; i < routeParts.length; i++) {
            const routePart = routeParts[i];
            const pathPart = pathParts[i];

            if (routePart.startsWith(':')) {
                // Parameter
                const paramName = routePart.slice(1);
                params[paramName] = pathPart;
            } else if (routePart !== pathPart) {
                // Static part doesn't match
                return null;
            }
        }

        return { params };
    }

    // Handle default route (page navigation)
    handleDefaultRoute(path) {
        // For static HTML pages, just navigate normally
        if (path.endsWith('.html') || path === '/') {
            window.location.href = path;
        }
    }
}

// Create router instance
const router = new Router();

// Route handlers
router.addRoute('/', () => {
    // Load home page content
    loadPageContent('index');
});

router.addRoute('/about', () => {
    loadPageContent('about');
});

router.addRoute('/schedule', () => {
    loadPageContent('schedule');
});

router.addRoute('/tracks', () => {
    loadPageContent('tracks');
});

router.addRoute('/team', () => {
    loadPageContent('team');
});

router.addRoute('/faq', () => {
    loadPageContent('faq');
});

router.addRoute('/blog', () => {
    loadPageContent('blog');
});

router.addRoute('/blog/:slug', (params) => {
    loadPageContent('post', params);
});

router.addRoute('/contact', () => {
    loadPageContent('contact');
});

router.addRoute('/register', () => {
    loadPageContent('register');
});

router.addRoute('/login', () => {
    loadPageContent('login');
});

router.addRoute('/dashboard', () => {
    loadPageContent('dashboard');
});

router.addRoute('/profile', () => {
    loadPageContent('profile');
});

router.addRoute('/team-dashboard', () => {
    loadPageContent('team-dashboard');
});

router.addRoute('/submit', () => {
    loadPageContent('submit');
});

router.addRoute('/admin', () => {
    loadPageContent('admin');
});

// Load page content dynamically
async function loadPageContent(pageName, params = {}) {
    try {
        // Show loading state
        showPageLoading();

        // Load page content
        const response = await fetch(`/pages/${pageName}.html`);
        if (!response.ok) {
            throw new Error('Page not found');
        }

        const html = await response.text();

        // Update page content
        const main = document.querySelector('main');
        if (main) {
            main.innerHTML = html;
        }

        // Initialize page-specific functionality
        initializePage(pageName, params);

        // Update navigation
        updateNavigation(pageName);

        // Scroll to top
        window.scrollTo(0, 0);

    } catch (error) {
        console.error('Failed to load page:', error);
        showPageError('Страница не найдена');
    }
}

// Show page loading state
function showPageLoading() {
    const main = document.querySelector('main');
    if (main) {
        main.innerHTML = `
      <div class="container" style="padding: 4rem 0; text-align: center;">
        <div class="spinner" style="margin: 0 auto 1rem;"></div>
        <p>Загрузка...</p>
      </div>
    `;
    }
}

// Show page error
function showPageError(message) {
    const main = document.querySelector('main');
    if (main) {
        main.innerHTML = `
      <div class="container" style="padding: 4rem 0; text-align: center;">
        <h2>Ошибка</h2>
        <p>${message}</p>
        <a href="/" class="btn btn-primary">На главную</a>
      </div>
    `;
    }
}

// Initialize page-specific functionality
function initializePage(pageName, params) {
    // Import and initialize page modules
    switch (pageName) {
        case 'index':
            initializeHomePage();
            break;
        case 'blog':
            initializeBlogPage();
            break;
        case 'post':
            initializePostPage(params);
            break;
        case 'dashboard':
            initializeDashboardPage();
            break;
        case 'profile':
            initializeProfilePage();
            break;
        case 'team-dashboard':
            initializeTeamDashboardPage();
            break;
        case 'submit':
            initializeSubmitPage();
            break;
        case 'admin':
            initializeAdminPage();
            break;
    }
}

// Page initializers
async function initializeHomePage() {
    // Load and display recent posts, partners, schedule
    try {
        const [posts, partners, events] = await Promise.all([
            postsAPI.getPosts(3),
            partnersAPI.getPartners(),
            scheduleAPI.getEvents()
        ]);

        // Update posts section
        const postsContainer = document.getElementById('recent-posts');
        if (postsContainer && posts.length > 0) {
            postsContainer.innerHTML = posts.map(post => `
        <div class="card">
          <div class="card-body">
            <h3>${post.title}</h3>
            <p>${post.excerpt || ''}</p>
            <a href="/blog/${post.slug}" class="btn btn-outline">Читать далее</a>
          </div>
        </div>
      `).join('');
        }

        // Update partners section
        const partnersContainer = document.getElementById('partners');
        if (partnersContainer && partners.length > 0) {
            partnersContainer.innerHTML = partners.map(partner => `
        <div class="partner-item">
          <img src="${partner.logo_url || '/assets/placeholder-logo.png'}" alt="${partner.name}" style="height: 60px;">
          <h4>${partner.name}</h4>
        </div>
      `).join('');
        }

        // Update schedule section
        const scheduleContainer = document.getElementById('upcoming-events');
        if (scheduleContainer && events.length > 0) {
            scheduleContainer.innerHTML = events.slice(0, 3).map(event => `
        <div class="card">
          <div class="card-body">
            <h3>${event.title}</h3>
            <p><strong>Время:</strong> ${formatDate(event.starts_at)}</p>
            <p><strong>Место:</strong> ${event.location || 'TBA'}</p>
          </div>
        </div>
      `).join('');
        }

    } catch (error) {
        console.error('Failed to load home page data:', error);
    }
}

async function initializeBlogPage() {
    try {
        const posts = await postsAPI.getPosts(10);
        const postsContainer = document.getElementById('posts-list');

        if (postsContainer && posts.length > 0) {
            postsContainer.innerHTML = posts.map(post => `
        <article class="card">
          <div class="card-body">
            <h2><a href="/blog/${post.slug}">${post.title}</a></h2>
            <p class="text-muted">${formatDate(post.published_at)}</p>
            <p>${post.excerpt || ''}</p>
            <a href="/blog/${post.slug}" class="btn btn-outline">Читать далее</a>
          </div>
        </article>
      `).join('');
        }
    } catch (error) {
        console.error('Failed to load blog posts:', error);
    }
}

async function initializePostPage(params) {
    try {
        const post = await postsAPI.getPost(params.slug);
        const postContainer = document.getElementById('post-content');

        if (postContainer) {
            postContainer.innerHTML = `
        <article class="card">
          <div class="card-header">
            <h1>${post.title}</h1>
            <p class="text-muted">${formatDate(post.published_at)}</p>
          </div>
          <div class="card-body">
            <div class="post-content">
              ${post.content_md ? marked.parse(post.content_md) : ''}
            </div>
          </div>
        </article>
      `;
        }
    } catch (error) {
        console.error('Failed to load post:', error);
        showPageError('Статья не найдена');
    }
}

async function initializeDashboardPage() {
    // Dashboard-specific initialization
    if (!isAuthenticated()) {
        window.location.href = '/login.html';
        return;
    }

    try {
        const user = await getCurrentUser();
        const submissions = await submissionsAPI.getSubmissions();

        // Update user info
        const userInfo = document.getElementById('user-info');
        if (userInfo) {
            userInfo.innerHTML = `
        <h2>Добро пожаловать, ${user.name}!</h2>
        <p>@${user.handle}</p>
      `;
        }

        // Update submissions
        const submissionsContainer = document.getElementById('submissions');
        if (submissionsContainer) {
            if (submissions.length > 0) {
                submissionsContainer.innerHTML = submissions.map(submission => `
          <div class="card">
            <div class="card-body">
              <h3>${submission.title}</h3>
              <p>Статус: <span class="badge badge-${submission.status}">${submission.status}</span></p>
              <p>${submission.summary || ''}</p>
              <a href="/submit" class="btn btn-outline">Редактировать</a>
            </div>
          </div>
        `).join('');
            } else {
                submissionsContainer.innerHTML = `
          <div class="card">
            <div class="card-body text-center">
              <h3>У вас пока нет заявок</h3>
              <p>Создайте команду и подайте заявку на участие</p>
              <a href="/submit" class="btn btn-primary">Подать заявку</a>
            </div>
          </div>
        `;
            }
        }

    } catch (error) {
        console.error('Failed to load dashboard data:', error);
    }
}

// Update navigation active state
function updateNavigation(currentPage) {
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === `/${currentPage}.html`) {
            link.classList.add('active');
        }
    });
}

// Utility functions
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('ru-RU', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Export router for external use
export default router;

