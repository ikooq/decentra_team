// Toast notification system
let toastContainer = null;

// Create toast container if it doesn't exist
function createToastContainer() {
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.style.cssText = `
      position: fixed;
      top: 1rem;
      right: 1rem;
      z-index: 1000;
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
    `;
        document.body.appendChild(toastContainer);
    }
    return toastContainer;
}

// Show toast notification
export function showToast(message, type = 'info', duration = 5000) {
    const container = createToastContainer();

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
    <div style="display: flex; align-items: center; justify-content: space-between;">
      <span>${message}</span>
      <button onclick="this.parentElement.parentElement.remove()" style="
        background: none;
        border: none;
        color: inherit;
        font-size: 1.2rem;
        cursor: pointer;
        margin-left: 1rem;
      ">&times;</button>
    </div>
  `;

    container.appendChild(toast);

    // Auto remove after duration
    setTimeout(() => {
        if (toast.parentNode) {
            toast.remove();
        }
    }, duration);

    return toast;
}

// Modal system
let currentModal = null;

// Show modal
export function showModal(title, content, options = {}) {
    // Close existing modal
    if (currentModal) {
        hideModal();
    }

    const modalOverlay = document.createElement('div');
    modalOverlay.className = 'modal-overlay';
    modalOverlay.innerHTML = `
    <div class="modal">
      <div class="modal-header">
        <h3 class="modal-title">${title}</h3>
        <button class="modal-close" onclick="hideModal()">&times;</button>
      </div>
      <div class="modal-body">
        ${content}
      </div>
      ${options.footer ? `<div class="modal-footer">${options.footer}</div>` : ''}
    </div>
  `;

    document.body.appendChild(modalOverlay);
    currentModal = modalOverlay;

    // Show modal with animation
    setTimeout(() => {
        modalOverlay.classList.add('show');
    }, 10);

    // Close on overlay click
    modalOverlay.addEventListener('click', (e) => {
        if (e.target === modalOverlay) {
            hideModal();
        }
    });

    return modalOverlay;
}

// Hide modal
export function hideModal() {
    if (currentModal) {
        currentModal.classList.remove('show');
        setTimeout(() => {
            if (currentModal && currentModal.parentNode) {
                currentModal.parentNode.removeChild(currentModal);
            }
            currentModal = null;
        }, 300);
    }
}

// Loading spinner
export function showLoading(element, text = 'Загрузка...') {
    if (typeof element === 'string') {
        element = document.querySelector(element);
    }

    if (!element) return;

    element.dataset.originalContent = element.innerHTML;
    element.innerHTML = `<span class="spinner"></span> ${text}`;
    element.disabled = true;
}

export function hideLoading(element) {
    if (typeof element === 'string') {
        element = document.querySelector(element);
    }

    if (!element) return;

    if (element.dataset.originalContent) {
        element.innerHTML = element.dataset.originalContent;
        delete element.dataset.originalContent;
    }
    element.disabled = false;
}

// Navigation helpers
export function setActiveNavItem() {
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');

    navLinks.forEach(link => {
        const href = link.getAttribute('href');
        if (href && currentPath.includes(href.replace('.html', ''))) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
}

// Mobile navigation toggle
export function setupMobileNav() {
    const navToggle = document.querySelector('.nav-toggle');
    const navMenu = document.querySelector('.nav-menu');

    if (navToggle && navMenu) {
        navToggle.addEventListener('click', () => {
            navMenu.classList.toggle('active');
        });

        // Close menu when clicking on a link
        navMenu.addEventListener('click', (e) => {
            if (e.target.classList.contains('nav-link')) {
                navMenu.classList.remove('active');
            }
        });
    }
}

// Countdown timer
export function setupCountdown(targetDate, containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    function updateCountdown() {
        const now = new Date().getTime();
        const target = new Date(targetDate).getTime();
        const distance = target - now;

        if (distance < 0) {
            container.innerHTML = '<p>Хакатон начался!</p>';
            return;
        }

        const days = Math.floor(distance / (1000 * 60 * 60 * 24));
        const hours = Math.floor((distance % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
        const minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
        const seconds = Math.floor((distance % (1000 * 60)) / 1000);

        container.innerHTML = `
      <div class="countdown">
        <div class="countdown-item">
          <span class="countdown-number">${days}</span>
          <span class="countdown-label">дней</span>
        </div>
        <div class="countdown-item">
          <span class="countdown-number">${hours}</span>
          <span class="countdown-label">часов</span>
        </div>
        <div class="countdown-item">
          <span class="countdown-number">${minutes}</span>
          <span class="countdown-label">минут</span>
        </div>
        <div class="countdown-item">
          <span class="countdown-number">${seconds}</span>
          <span class="countdown-label">секунд</span>
        </div>
      </div>
    `;
    }

    updateCountdown();
    setInterval(updateCountdown, 1000);
}

// Form validation helpers
export function validateForm(form) {
    const requiredFields = form.querySelectorAll('[required]');
    let isValid = true;

    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            showFieldError(field, 'Это поле обязательно для заполнения');
            isValid = false;
        } else {
            clearFieldError(field);
        }
    });

    return isValid;
}

export function showFieldError(field, message) {
    clearFieldError(field);

    const errorElement = document.createElement('div');
    errorElement.className = 'form-error';
    errorElement.textContent = message;

    field.classList.add('error');
    field.parentNode.appendChild(errorElement);
}

export function clearFieldError(field) {
    field.classList.remove('error');
    const errorElement = field.parentNode.querySelector('.form-error');
    if (errorElement) {
        errorElement.remove();
    }
}

// File upload helpers
export function setupFileUpload(inputId, previewId, maxSize = 5 * 1024 * 1024) {
    const input = document.getElementById(inputId);
    const preview = document.getElementById(previewId);

    if (!input || !preview) return;

    input.addEventListener('change', (e) => {
        const file = e.target.files[0];

        if (!file) {
            preview.innerHTML = '';
            return;
        }

        if (file.size > maxSize) {
            showToast(`Файл слишком большой. Максимальный размер: ${Math.round(maxSize / 1024 / 1024)}MB`, 'error');
            input.value = '';
            preview.innerHTML = '';
            return;
        }

        // Show file info
        preview.innerHTML = `
      <div class="file-preview">
        <p><strong>Файл:</strong> ${file.name}</p>
        <p><strong>Размер:</strong> ${Math.round(file.size / 1024)} KB</p>
      </div>
    `;
    });
}

// Utility functions
export function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('ru-RU', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

export function formatRelativeTime(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffInSeconds = Math.floor((now - date) / 1000);

    if (diffInSeconds < 60) {
        return 'только что';
    } else if (diffInSeconds < 3600) {
        const minutes = Math.floor(diffInSeconds / 60);
        return `${minutes} мин. назад`;
    } else if (diffInSeconds < 86400) {
        const hours = Math.floor(diffInSeconds / 3600);
        return `${hours} ч. назад`;
    } else {
        const days = Math.floor(diffInSeconds / 86400);
        return `${days} дн. назад`;
    }
}

export function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Initialize UI components
document.addEventListener('DOMContentLoaded', () => {
    setActiveNavItem();
    setupMobileNav();

    // Setup countdown if element exists
    const countdownElement = document.getElementById('countdown');
    if (countdownElement) {
        // Set target date to 30 days from now (example)
        const targetDate = new Date();
        targetDate.setDate(targetDate.getDate() + 30);
        setupCountdown(targetDate, 'countdown');
    }
});

// Make functions available globally for inline event handlers
window.showToast = showToast;
window.hideModal = hideModal;

