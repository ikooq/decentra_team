import { authAPI } from './api.js';
import { showToast } from './ui.js';

// Auth state management
let currentUser = null;

// Get current user from API
export async function getCurrentUser() {
    try {
        if (!authAPI.isAuthenticated()) {
            return null;
        }

        currentUser = await authAPI.getCurrentUser();
        return currentUser;
    } catch (error) {
        console.error('Failed to get current user:', error);
        authAPI.logout();
        return null;
    }
}

// Check if user is authenticated
export function isAuthenticated() {
    return authAPI.isAuthenticated();
}

// Get current user data
export function getCurrentUserData() {
    return currentUser;
}

// Login function
export async function login(email, password) {
    try {
        const response = await authAPI.login({ email, password });
        currentUser = await getCurrentUser();
        showToast('Успешный вход в систему!', 'success');
        return response;
    } catch (error) {
        showToast(error.message || 'Ошибка входа в систему', 'error');
        throw error;
    }
}

// Register function
export async function register(userData) {
    try {
        const response = await authAPI.register(userData);
        showToast('Регистрация прошла успешно! Проверьте почту.', 'success');
        return response;
    } catch (error) {
        showToast(error.message || 'Ошибка регистрации', 'error');
        throw error;
    }
}

// Logout function
export function logout() {
    authAPI.logout();
    currentUser = null;
}

// Auth guard for protected pages
export function requireAuth() {
    if (!isAuthenticated()) {
        window.location.href = '/login.html';
        return false;
    }
    return true;
}

// Auth guard for admin pages
export async function requireAdmin() {
    if (!requireAuth()) {
        return false;
    }

    const user = await getCurrentUser();
    if (!user || !user.is_admin) {
        showToast('Недостаточно прав доступа', 'error');
        window.location.href = '/index.html';
        return false;
    }

    return true;
}

// Initialize auth on page load
export async function initAuth() {
    if (isAuthenticated()) {
        try {
            currentUser = await getCurrentUser();
            updateAuthUI();
        } catch (error) {
            console.error('Auth initialization failed:', error);
            logout();
        }
    } else {
        updateAuthUI();
    }
}

// Update UI based on auth state
function updateAuthUI() {
    const authElements = document.querySelectorAll('[data-auth]');
    const guestElements = document.querySelectorAll('[data-guest]');
    const adminElements = document.querySelectorAll('[data-admin]');

    const isLoggedIn = isAuthenticated();
    const isAdmin = currentUser && currentUser.is_admin;

    // Show/hide auth elements
    authElements.forEach(element => {
        element.style.display = isLoggedIn ? 'block' : 'none';
    });

    // Show/hide guest elements
    guestElements.forEach(element => {
        element.style.display = isLoggedIn ? 'none' : 'block';
    });

    // Show/hide admin elements
    adminElements.forEach(element => {
        element.style.display = isLoggedIn && isAdmin ? 'block' : 'none';
    });

    // Update user info in UI
    const userInfoElements = document.querySelectorAll('[data-user-name]');
    userInfoElements.forEach(element => {
        if (currentUser) {
            element.textContent = currentUser.name;
        }
    });

    const userHandleElements = document.querySelectorAll('[data-user-handle]');
    userHandleElements.forEach(element => {
        if (currentUser) {
            element.textContent = `@${currentUser.handle}`;
        }
    });
}

// Form validation helpers
export function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

export function validatePassword(password) {
    return password.length >= 6;
}

export function validateHandle(handle) {
    const re = /^[a-zA-Z0-9_]+$/;
    return re.test(handle) && handle.length >= 3;
}

// Form submission handlers
export function setupLoginForm() {
    const form = document.getElementById('loginForm');
    if (!form) return;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const email = form.email.value.trim();
        const password = form.password.value;

        // Validation
        if (!email || !password) {
            showToast('Заполните все поля', 'error');
            return;
        }

        if (!validateEmail(email)) {
            showToast('Введите корректный email', 'error');
            return;
        }

        try {
            const submitBtn = form.querySelector('button[type="submit"]');
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner"></span> Вход...';

            await login(email, password);

            // Redirect to dashboard or intended page
            const urlParams = new URLSearchParams(window.location.search);
            const redirect = urlParams.get('redirect') || '/dashboard.html';
            window.location.href = redirect;

        } catch (error) {
            // Error handling is done in login function
        } finally {
            const submitBtn = form.querySelector('button[type="submit"]');
            submitBtn.disabled = false;
            submitBtn.innerHTML = 'Войти';
        }
    });
}

export function setupRegisterForm() {
    const form = document.getElementById('registerForm');
    if (!form) return;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const formData = {
            email: form.email.value.trim(),
            password: form.password.value,
            name: form.name.value.trim(),
            handle: form.handle.value.trim(),
            city: form.city.value.trim(),
            skills: form.skills.value.trim()
        };

        // Validation
        if (!formData.email || !formData.password || !formData.name || !formData.handle) {
            showToast('Заполните обязательные поля', 'error');
            return;
        }

        if (!validateEmail(formData.email)) {
            showToast('Введите корректный email', 'error');
            return;
        }

        if (!validatePassword(formData.password)) {
            showToast('Пароль должен содержать минимум 6 символов', 'error');
            return;
        }

        if (!validateHandle(formData.handle)) {
            showToast('Никнейм может содержать только буквы, цифры и подчеркивания (минимум 3 символа)', 'error');
            return;
        }

        try {
            const submitBtn = form.querySelector('button[type="submit"]');
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner"></span> Регистрация...';

            await register(formData);

            // Redirect to login page
            setTimeout(() => {
                window.location.href = '/login.html';
            }, 2000);

        } catch (error) {
            // Error handling is done in register function
        } finally {
            const submitBtn = form.querySelector('button[type="submit"]');
            submitBtn.disabled = false;
            submitBtn.innerHTML = 'Зарегистрироваться';
        }
    });
}

// Initialize auth when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    initAuth();
    setupLoginForm();
    setupRegisterForm();
});

