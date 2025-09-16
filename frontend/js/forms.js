import { showToast, showFieldError, clearFieldError, validateForm } from './ui.js';

// Form validation rules
const validationRules = {
    email: {
        required: true,
        pattern: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
        message: 'Введите корректный email адрес'
    },
    password: {
        required: true,
        minLength: 6,
        message: 'Пароль должен содержать минимум 6 символов'
    },
    name: {
        required: true,
        minLength: 2,
        message: 'Имя должно содержать минимум 2 символа'
    },
    handle: {
        required: true,
        pattern: /^[a-zA-Z0-9_]+$/,
        minLength: 3,
        message: 'Никнейм может содержать только буквы, цифры и подчеркивания (минимум 3 символа)'
    },
    phone: {
        pattern: /^[\+]?[1-9][\d]{0,15}$/,
        message: 'Введите корректный номер телефона'
    },
    url: {
        pattern: /^https?:\/\/.+/,
        message: 'Введите корректный URL (начинающийся с http:// или https://)'
    }
};

// Validate single field
export function validateField(field) {
    const fieldName = field.name || field.id;
    const value = field.value.trim();
    const rules = validationRules[fieldName];

    if (!rules) return true;

    // Required validation
    if (rules.required && !value) {
        showFieldError(field, 'Это поле обязательно для заполнения');
        return false;
    }

    // Skip other validations if field is empty and not required
    if (!value && !rules.required) {
        clearFieldError(field);
        return true;
    }

    // Pattern validation
    if (rules.pattern && !rules.pattern.test(value)) {
        showFieldError(field, rules.message);
        return false;
    }

    // Min length validation
    if (rules.minLength && value.length < rules.minLength) {
        showFieldError(field, rules.message);
        return false;
    }

    // Max length validation
    if (rules.maxLength && value.length > rules.maxLength) {
        showFieldError(field, `Максимальная длина: ${rules.maxLength} символов`);
        return false;
    }

    clearFieldError(field);
    return true;
}

// Setup form validation
export function setupFormValidation(formId) {
    const form = document.getElementById(formId);
    if (!form) return;

    // Validate fields on blur
    const fields = form.querySelectorAll('input, textarea, select');
    fields.forEach(field => {
        field.addEventListener('blur', () => {
            validateField(field);
        });

        field.addEventListener('input', () => {
            // Clear error on input
            if (field.classList.contains('error')) {
                clearFieldError(field);
            }
        });
    });

    // Validate form on submit
    form.addEventListener('submit', (e) => {
        if (!validateForm(form)) {
            e.preventDefault();
            showToast('Пожалуйста, исправьте ошибки в форме', 'error');
        }
    });
}

// Setup file upload with validation
export function setupFileUpload(inputId, options = {}) {
    const input = document.getElementById(inputId);
    if (!input) return;

    const {
        maxSize = 5 * 1024 * 1024, // 5MB
        allowedTypes = [],
        previewId = null
    } = options;

    input.addEventListener('change', (e) => {
        const file = e.target.files[0];

        if (!file) {
            if (previewId) {
                const preview = document.getElementById(previewId);
                if (preview) preview.innerHTML = '';
            }
            return;
        }

        // Size validation
        if (file.size > maxSize) {
            showToast(`Файл слишком большой. Максимальный размер: ${Math.round(maxSize / 1024 / 1024)}MB`, 'error');
            input.value = '';
            return;
        }

        // Type validation
        if (allowedTypes.length > 0 && !allowedTypes.includes(file.type)) {
            showToast(`Неподдерживаемый тип файла. Разрешены: ${allowedTypes.join(', ')}`, 'error');
            input.value = '';
            return;
        }

        // Show preview
        if (previewId) {
            const preview = document.getElementById(previewId);
            if (preview) {
                preview.innerHTML = `
          <div class="file-preview">
            <p><strong>Файл:</strong> ${file.name}</p>
            <p><strong>Размер:</strong> ${Math.round(file.size / 1024)} KB</p>
            <p><strong>Тип:</strong> ${file.type}</p>
          </div>
        `;
            }
        }
    });
}

// Setup form submission with loading state
export function setupFormSubmission(formId, submitHandler) {
    const form = document.getElementById(formId);
    if (!form) return;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const submitBtn = form.querySelector('button[type="submit"]');
        if (!submitBtn) return;

        // Show loading state
        const originalText = submitBtn.innerHTML;
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<span class="spinner"></span> Отправка...';

        try {
            await submitHandler(form);
        } catch (error) {
            console.error('Form submission error:', error);
            showToast(error.message || 'Произошла ошибка при отправке формы', 'error');
        } finally {
            // Restore button state
            submitBtn.disabled = false;
            submitBtn.innerHTML = originalText;
        }
    });
}

// Form data helpers
export function getFormData(form) {
    const formData = new FormData(form);
    const data = {};

    for (let [key, value] of formData.entries()) {
        data[key] = value;
    }

    return data;
}

export function getFormDataJSON(form) {
    const formData = new FormData(form);
    const data = {};

    for (let [key, value] of formData.entries()) {
        // Convert string numbers to numbers
        if (!isNaN(value) && value !== '') {
            data[key] = Number(value);
        } else if (value === 'true') {
            data[key] = true;
        } else if (value === 'false') {
            data[key] = false;
        } else {
            data[key] = value;
        }
    }

    return data;
}

// Input masks
export function setupInputMask(inputId, mask) {
    const input = document.getElementById(inputId);
    if (!input) return;

    input.addEventListener('input', (e) => {
        let value = e.target.value.replace(/\D/g, ''); // Remove non-digits

        if (mask === 'phone') {
            if (value.length > 0) {
                if (value.length <= 3) {
                    value = `+7 (${value}`;
                } else if (value.length <= 6) {
                    value = `+7 (${value.slice(1, 4)}) ${value.slice(4)}`;
                } else if (value.length <= 8) {
                    value = `+7 (${value.slice(1, 4)}) ${value.slice(4, 7)}-${value.slice(7)}`;
                } else if (value.length <= 10) {
                    value = `+7 (${value.slice(1, 4)}) ${value.slice(4, 7)}-${value.slice(7, 9)}-${value.slice(9)}`;
                }
            }
        }

        e.target.value = value;
    });
}

// Auto-resize textarea
export function setupAutoResizeTextarea(textareaId) {
    const textarea = document.getElementById(textareaId);
    if (!textarea) return;

    textarea.addEventListener('input', () => {
        textarea.style.height = 'auto';
        textarea.style.height = textarea.scrollHeight + 'px';
    });
}

// Character counter
export function setupCharacterCounter(inputId, maxLength) {
    const input = document.getElementById(inputId);
    if (!input) return;

    const counter = document.createElement('div');
    counter.className = 'character-counter';
    counter.style.cssText = 'font-size: 0.875rem; color: var(--fg-muted); text-align: right; margin-top: 0.25rem;';

    input.parentNode.appendChild(counter);

    function updateCounter() {
        const remaining = maxLength - input.value.length;
        counter.textContent = `${remaining} символов осталось`;

        if (remaining < 0) {
            counter.style.color = 'var(--accent-error)';
        } else if (remaining < 50) {
            counter.style.color = 'var(--accent-warning)';
        } else {
            counter.style.color = 'var(--fg-muted)';
        }
    }

    input.addEventListener('input', updateCounter);
    updateCounter();
}

// Initialize common form features
document.addEventListener('DOMContentLoaded', () => {
    // Setup phone mask for phone inputs
    const phoneInputs = document.querySelectorAll('input[type="tel"]');
    phoneInputs.forEach(input => {
        setupInputMask(input.id, 'phone');
    });

    // Setup auto-resize for textareas
    const textareas = document.querySelectorAll('textarea[data-auto-resize]');
    textareas.forEach(textarea => {
        setupAutoResizeTextarea(textarea.id);
    });

    // Setup character counters
    const counterInputs = document.querySelectorAll('input[data-max-length], textarea[data-max-length]');
    counterInputs.forEach(input => {
        const maxLength = input.dataset.maxLength;
        if (maxLength) {
            setupCharacterCounter(input.id, parseInt(maxLength));
        }
    });
});

