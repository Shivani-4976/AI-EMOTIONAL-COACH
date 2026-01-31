/**
 * Authentication JavaScript for AI Emotional Coach
 * Handles OTP verification, form validation, and user interactions
 */

class AuthManager {
    constructor() {
        this.countdownInterval = null;
        this.canResend = false;
        this.init();
    }

    init() {
        console.log('🔐 Auth Manager initialized');
        
        // Initialize all authentication features
        this.initFormValidation();
        this.initOTPFeatures();
        this.initPasswordStrength();
        this.initFormAnimations();
        this.initNotifications();
        this.initSecurityFeatures();
        
        // Auto-focus first input
        this.autoFocusFirstInput();
    }

    /**
     * Form Validation
     */
    initFormValidation() {
        const forms = document.querySelectorAll('.auth-form');
        
        forms.forEach(form => {
            // Real-time validation
            const inputs = form.querySelectorAll('input');
            inputs.forEach(input => {
                input.addEventListener('blur', () => this.validateField(input));
                input.addEventListener('input', () => this.clearFieldError(input));
            });

            // Form submission
            form.addEventListener('submit', (e) => this.handleFormSubmit(e));
        });

        // Phone number formatting
        const phoneInputs = document.querySelectorAll('input[type="tel"], input[name*="phone"]');
        phoneInputs.forEach(input => {
            input.addEventListener('input', (e) => this.formatPhoneNumber(e));
        });
    }

    validateField(input) {
        const value = input.value.trim();
        const type = input.type || input.name;
        let isValid = true;
        let errorMessage = '';

        // Clear previous errors
        this.clearFieldError(input);

        switch (type) {
            case 'email':
                if (value && !this.isValidEmail(value)) {
                    isValid = false;
                    errorMessage = 'Please enter a valid email address';
                }
                break;
            
            case 'password':
                if (value && value.length < 8) {
                    isValid = false;
                    errorMessage = 'Password must be at least 8 characters';
                }
                break;
                
            case 'text':
                if (input.name === 'username' && value) {
                    if (value.length < 3) {
                        isValid = false;
                        errorMessage = 'Username must be at least 3 characters';
                    } else if (!/^[a-zA-Z0-9_]+$/.test(value)) {
                        isValid = false;
                        errorMessage = 'Username can only contain letters, numbers, and underscores';
                    }
                }
                break;
        }

        if (!isValid) {
            this.showFieldError(input, errorMessage);
        } else {
            this.showFieldSuccess(input);
        }

        return isValid;
    }

    showFieldError(input, message) {
        input.classList.add('is-invalid');
        input.classList.remove('is-valid');
        
        // Remove existing error
        const existingError = input.parentNode.querySelector('.field-error');
        if (existingError) {
            existingError.remove();
        }

        // Add new error message
        const errorDiv = document.createElement('div');
        errorDiv.className = 'field-error';
        errorDiv.textContent = message;
        errorDiv.style.cssText = `
            color: var(--danger-color);
            font-size: var(--font-size-sm);
            margin-top: var(--space-sm);
            display: flex;
            align-items: center;
            gap: var(--space-xs);
        `;
        errorDiv.innerHTML = `<i class="fas fa-exclamation-circle"></i> ${message}`;
        
        input.parentNode.appendChild(errorDiv);
    }

    showFieldSuccess(input) {
        input.classList.add('is-valid');
        input.classList.remove('is-invalid');
        this.clearFieldError(input);
    }

    clearFieldError(input) {
        input.classList.remove('is-invalid');
        const errorDiv = input.parentNode.querySelector('.field-error');
        if (errorDiv) {
            errorDiv.remove();
        }
    }

    isValidEmail(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    }

    formatPhoneNumber(event) {
        let value = event.target.value.replace(/\D/g, '');
        
        if (value.length >= 1 && !value.startsWith('1')) {
            value = '1' + value;
        }
        
        if (value.length >= 11) {
            value = value.substring(0, 11);
        }
        
        let formatted = '';
        if (value.length >= 1) {
            formatted = '+' + value;
        }
        
        event.target.value = formatted;
    }

    /**
     * OTP Features
     */
    initOTPFeatures() {
        this.initOTPInput();
        this.initResendOTP();
        this.initOTPCountdown();
    }

    initOTPInput() {
        const otpInput = document.querySelector('.otp-input');
        if (!otpInput) return;

        // Format input to only allow numbers
        otpInput.addEventListener('input', (e) => {
            e.target.value = e.target.value.replace(/[^0-9]/g, '');
            
            // Auto-submit when 6 digits are entered
            if (e.target.value.length === 6) {
                this.submitOTPForm();
            }
            
            // Update visual feedback
            this.updateOTPVisual(e.target);
        });

        // Handle paste
        otpInput.addEventListener('paste', (e) => {
            e.preventDefault();
            const pastedData = (e.clipboardData || window.clipboardData).getData('text');
            const numbers = pastedData.replace(/[^0-9]/g, '').substring(0, 6);
            e.target.value = numbers;
            
            this.updateOTPVisual(e.target);
            
            if (numbers.length === 6) {
                setTimeout(() => this.submitOTPForm(), 100);
            }
        });

        // Focus effect
        otpInput.addEventListener('focus', () => {
            otpInput.parentNode.classList.add('focused');
        });

        otpInput.addEventListener('blur', () => {
            otpInput.parentNode.classList.remove('focused');
        });
    }

    updateOTPVisual(input) {
        const value = input.value;
        const length = value.length;
        
        // Update visual feedback based on input length
        if (length === 0) {
            input.style.borderColor = 'var(--gray-300)';
        } else if (length < 6) {
            input.style.borderColor = 'var(--primary-color)';
        } else if (length === 6) {
            input.style.borderColor = 'var(--success-color)';
        }
    }

    submitOTPForm() {
        const form = document.getElementById('otpForm');
        if (form) {
            // Add loading state
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                this.setButtonLoading(submitBtn, 'Verifying...');
            }
            
            // Submit form with slight delay for better UX
            setTimeout(() => {
                form.submit();
            }, 500);
        }
    }

    initResendOTP() {
        const resendBtn = document.getElementById('resendBtn');
        if (!resendBtn) return;

        resendBtn.addEventListener('click', async () => {
            if (!this.canResend) return;

            const originalHTML = resendBtn.innerHTML;
            this.setButtonLoading(resendBtn, 'Sending...');

            try {
                const response = await fetch(window.resendOTPUrl || '/accounts/resend-otp/', {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': this.getCSRFToken(),
                        'Content-Type': 'application/json',
                    },
                });

                const data = await response.json();

                if (data.success) {
                    this.showNotification(data.message, 'success');
                    this.startCountdown(60);
                } else {
                    this.showNotification(data.message, 'error');
                    resendBtn.disabled = false;
                    resendBtn.innerHTML = originalHTML;
                }
            } catch (error) {
                console.error('Resend OTP error:', error);
                this.showNotification('Failed to resend OTP. Please try again.', 'error');
                resendBtn.disabled = false;
                resendBtn.innerHTML = originalHTML;
            }
        });
    }

    initOTPCountdown() {
        // Auto-start countdown if on OTP page
        if (document.querySelector('.otp-input')) {
            this.startCountdown(60);
        }
    }

    startCountdown(seconds) {
        const countdownEl = document.getElementById('countdown');
        const resendBtn = document.getElementById('resendBtn');
        
        if (!countdownEl || !resendBtn) return;

        // Clear any existing countdown
        if (this.countdownInterval) {
            clearInterval(this.countdownInterval);
        }

        resendBtn.disabled = true;
        this.canResend = false;

        this.countdownInterval = setInterval(() => {
            const minutes = Math.floor(seconds / 60);
            const remainingSeconds = seconds % 60;
            
            countdownEl.textContent = `Resend available in ${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
            countdownEl.style.cssText = `
                color: var(--primary-color);
                font-weight: 600;
                animation: pulse 2s infinite;
            `;

            if (seconds <= 0) {
                clearInterval(this.countdownInterval);
                countdownEl.textContent = '';
                resendBtn.disabled = false;
                resendBtn.classList.add('btn-ready');
                this.canResend = true;
                
                // Add visual indicator
                resendBtn.style.animation = 'pulse 1s ease-in-out 3';
            }
            seconds--;
        }, 1000);
    }

    /**
     * Password Strength Validation
     */
    initPasswordStrength() {
        const passwordInputs = document.querySelectorAll('input[type="password"]');
        
        passwordInputs.forEach(input => {
            if (input.name === 'password1' || input.id.includes('password1')) {
                input.addEventListener('input', () => this.checkPasswordStrength(input));
            }
        });
    }

    checkPasswordStrength(input) {
        const password = input.value;
        const requirements = {
            'length-check': password.length >= 8,
            'letter-check': /[a-z]/.test(password) && /[A-Z]/.test(password),
            'number-check': /\d/.test(password),
            'special-check': /[!@#$%^&*(),.?":{}|<>]/.test(password)
        };

        Object.entries(requirements).forEach(([id, isValid]) => {
            const element = document.getElementById(id);
            if (element) {
                const icon = element.querySelector('i');
                if (isValid) {
                    icon.className = 'fas fa-check text-success';
                    element.classList.add('valid');
                    element.style.color = 'var(--success-color)';
                } else {
                    icon.className = 'fas fa-times text-danger';
                    element.classList.remove('valid');
                    element.style.color = 'var(--danger-color)';
                }
            }
        });

        // Update overall strength
        const strength = Object.values(requirements).filter(Boolean).length;
        this.updatePasswordStrengthIndicator(input, strength);
    }

    updatePasswordStrengthIndicator(input, strength) {
        let strengthText = '';
        let strengthColor = '';
        
        switch (strength) {
            case 0:
            case 1:
                strengthText = 'Very Weak';
                strengthColor = 'var(--danger-color)';
                break;
            case 2:
                strengthText = 'Weak';
                strengthColor = 'var(--warning-color)';
                break;
            case 3:
                strengthText = 'Good';
                strengthColor = 'var(--accent-color)';
                break;
            case 4:
                strengthText = 'Strong';
                strengthColor = 'var(--success-color)';
                break;
        }

        // Create or update strength indicator
        let indicator = input.parentNode.querySelector('.password-strength');
        if (!indicator) {
            indicator = document.createElement('div');
            indicator.className = 'password-strength';
            indicator.style.cssText = `
                margin-top: var(--space-sm);
                font-size: var(--font-size-sm);
                font-weight: 600;
                transition: all var(--transition-fast);
            `;
            input.parentNode.appendChild(indicator);
        }

        indicator.textContent = `Password Strength: ${strengthText}`;
        indicator.style.color = strengthColor;
    }

    /**
     * Form Animations and UX
     */
    initFormAnimations() {
        // Floating labels effect
        const inputs = document.querySelectorAll('.form-control');
        inputs.forEach(input => {
            // Add focus effects
            input.addEventListener('focus', () => {
                input.parentNode.classList.add('focused');
                this.addFocusRipple(input);
            });

            input.addEventListener('blur', () => {
                input.parentNode.classList.remove('focused');
                if (!input.value) {
                    input.parentNode.classList.remove('filled');
                } else {
                    input.parentNode.classList.add('filled');
                }
            });

            // Check if already filled
            if (input.value) {
                input.parentNode.classList.add('filled');
            }
        });

        // Submit button enhancements
        const submitButtons = document.querySelectorAll('button[type="submit"]');
        submitButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                this.addClickRipple(button, e);
            });
        });
    }

    addFocusRipple(element) {
        const ripple = document.createElement('div');
        ripple.className = 'focus-ripple';
        ripple.style.cssText = `
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            border-radius: inherit;
            background: radial-gradient(circle, rgba(37, 99, 235, 0.1) 0%, transparent 70%);
            pointer-events: none;
            animation: focus-ripple 0.6s ease-out;
        `;

        element.style.position = 'relative';
        element.appendChild(ripple);

        setTimeout(() => {
            if (ripple.parentNode) {
                ripple.parentNode.removeChild(ripple);
            }
        }, 600);
    }

    addClickRipple(button, event) {
        const ripple = document.createElement('span');
        const rect = button.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = event.clientX - rect.left - size / 2;
        const y = event.clientY - rect.top - size / 2;

        ripple.style.cssText = `
            position: absolute;
            width: ${size}px;
            height: ${size}px;
            left: ${x}px;
            top: ${y}px;
            background: rgba(255, 255, 255, 0.4);
