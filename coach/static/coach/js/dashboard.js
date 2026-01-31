// AI Emotional Context Coach - Complete Dashboard JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initNavigation();
    initDashboard();
    initAnalysisForm();
    initCommunityFeatures();
    initAnimations();
    initUtilities();
    
    console.log('🧠 AI Emotional Context Coach initialized successfully');
});

// Navigation functionality
function initNavigation() {
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav__link');
    
    // Remove all active classes first
    navLinks.forEach(link => link.classList.remove('active'));
    
    // Add active class based on current path
    navLinks.forEach(link => {
        const href = link.getAttribute('href');
        
        if ((currentPath === '/' && href.includes('index')) ||
            (currentPath.includes('dashboard') && href.includes('dashboard')) ||
            (currentPath.includes('analysis') && href.includes('analysis')) ||
            (currentPath.includes('community') && href.includes('community')) ||
            (currentPath.includes('progress') && href.includes('progress'))) {
            link.classList.add('active');
        }
    });
    
    // Add hover effects to navigation links
    navLinks.forEach(link => {
        link.addEventListener('mouseenter', function() {
            if (!this.classList.contains('active')) {
                this.style.transform = 'translateY(-2px)';
            }
        });
        
        link.addEventListener('mouseleave', function() {
            if (!this.classList.contains('active')) {
                this.style.transform = 'translateY(0)';
            }
        });
    });
}

// Dashboard functionality
function initDashboard() {
    // Animate progress cards on load
    const progressCards = document.querySelectorAll('.progress-card');
    progressCards.forEach((card, index) => {
        setTimeout(() => {
            card.classList.add('fade-in');
            animateProgressScore(card);
        }, index * 100);
    });
    
    // Animate feature cards
    const featureCards = document.querySelectorAll('.feature-card');
    featureCards.forEach((card, index) => {
        setTimeout(() => {
            card.classList.add('slide-up');
        }, (index + 2) * 150);
    });
    
    // Animate achievement items
    const achievementItems = document.querySelectorAll('.achievement-item');
    achievementItems.forEach((item, index) => {
        setTimeout(() => {
            item.classList.add('scale-in');
        }, (index + 6) * 100);
    });
    
    // Enhanced hover effects for action cards
    const actionCards = document.querySelectorAll('.action-card');
    actionCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            const icon = this.querySelector('.action-icon');
            if (icon) {
                icon.style.transform = 'scale(1.1) rotate(5deg)';
            }
        });
        
        card.addEventListener('mouseleave', function() {
            const icon = this.querySelector('.action-icon');
            if (icon) {
                icon.style.transform = 'scale(1) rotate(0deg)';
            }
        });
    });
    
    // Initialize demo interaction
    initDemo();
}

// Demo card functionality
function initDemo() {
    const demoInput = document.querySelector('.demo-input textarea');
    const demoAnalysis = document.querySelector('.demo-analysis');
    const analysisItems = document.querySelectorAll('.analysis-item');
    
    if (demoInput && demoAnalysis) {
        // Add typing effect on focus
        demoInput.addEventListener('focus', function() {
            this.style.borderColor = '#2563eb';
            this.style.boxShadow = '0 0 0 4px rgba(37, 99, 235, 0.1)';
            
            // Animate analysis items
            analysisItems.forEach((item, index) => {
                setTimeout(() => {
                    item.style.opacity = '1';
                    item.style.transform = 'translateX(0)';
                }, index * 100);
            });
        });
        
        demoInput.addEventListener('blur', function() {
            this.style.borderColor = '#d1d5db';
            this.style.boxShadow = 'none';
        });
        
        // Initially hide analysis items
        analysisItems.forEach(item => {
            item.style.opacity = '0.7';
            item.style.transform = 'translateX(-10px)';
            item.style.transition = 'all 0.3s ease';
        });
    }
}

// Analysis form functionality
function initAnalysisForm() {
    const form = document.getElementById('analysis-form');
    if (!form) return;
    
    const textInput = document.getElementById('text');
    const goalSelect = document.getElementById('goal');
    const wordCount = document.getElementById('wordCount');
    const charCount = document.getElementById('charCount');
    const clearBtn = document.getElementById('clearBtn');
    const loadingIndicator = document.getElementById('loadingIndicator');
    const resultsContainer = document.getElementById('analysisResults');
    
    // Real-time text statistics
    function updateTextStats() {
        if (!textInput || !wordCount || !charCount) return;
        
        const text = textInput.value;
        const words = text.trim() === '' ? 0 : text.trim().split(/\s+/).length;
        const chars = text.length;
        
        wordCount.textContent = `${words} word${words !== 1 ? 's' : ''}`;
        charCount.textContent = `${chars} character${chars !== 1 ? 's' : ''}`;
        
        // Update progress indicator
        const maxChars = 1000;
        const progress = Math.min((chars / maxChars) * 100, 100);
        
        // Visual feedback based on length
        if (chars > maxChars * 0.8) {
            charCount.style.color = '#f59e0b';
        } else if (chars > maxChars * 0.9) {
            charCount.style.color = '#ef4444';
        } else {
            charCount.style.color = '#6b7280';
        }
    }
    
    // Real-time analysis preview (debounced)
    let analysisTimeout;
    function debounceAnalysis() {
        clearTimeout(analysisTimeout);
        analysisTimeout = setTimeout(() => {
            const text = textInput.value.trim();
            if (text.length > 20) {
                showPreviewAnalysis(text);
            }
        }, 1000);
    }
    
    function showPreviewAnalysis(text) {
        // Simple client-side preview
        const sentiment = analyzeBasicSentiment(text);
        showNotification(`Preview: ${sentiment.dominant} tone detected`, 'info');
    }
    
    // Event listeners
    if (textInput) {
        textInput.addEventListener('input', function() {
            updateTextStats();
            debounceAnalysis();
        });
        
        // Auto-resize textarea
        textInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 300) + 'px';
        });
    }
    
    if (clearBtn) {
        clearBtn.addEventListener('click', function() {
            if (textInput) textInput.value = '';
            if (goalSelect) goalSelect.value = '';
            if (resultsContainer) resultsContainer.style.display = 'none';
            if (loadingIndicator) loadingIndicator.style.display = 'none';
            updateTextStats();
            
            showNotification('Form cleared successfully', 'success');
        });
    }
    
    // Enhanced form submission
    if (form) {
        form.addEventListener('submit', async function(e) {
            e.preventDefault();
            await performAnalysis();
        });
    }
    
    // Perform analysis with enhanced UX
    async function performAnalysis() {
        const goal = goalSelect ? goalSelect.value : '';
        const text = textInput ? textInput.value.trim() : '';
        
        if (!text) {
            showNotification('Please enter some text to analyze.', 'warning');
            textInput?.focus();
            return;
        }
        
        if (text.length < 10) {
            showNotification('Please enter at least 10 characters for meaningful analysis.', 'warning');
            return;
        }
        
        // Enhanced loading state
        if (loadingIndicator) {
            loadingIndicator.style.display = 'block';
            loadingIndicator.classList.add('fade-in');
        }
        if (resultsContainer) {
            resultsContainer.style.display = 'none';
        }
        
        try {
            const csrfToken = getCsrfToken();
            const response = await fetch('/api/analyze/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken
                },
                body: JSON.stringify({ goal, text })
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            displayAnalysisResults(data);
            showNotification('Analysis completed successfully!', 'success');
            
        } catch (error) {
            console.error('Analysis error:', error);
            showNotification('Analysis failed. Please try again.', 'error');
            
            // Show fallback analysis
            const fallbackData = generateFallbackAnalysis(text);
            displayAnalysisResults(fallbackData);
            
        } finally {
            if (loadingIndicator) {
                loadingIndicator.style.display = 'none';
            }
        }
    }
    
    // Display results with animations
    function displayAnalysisResults(data) {
        if (!resultsContainer) return;
        
        displayEmotionScores(data.emotion_scores);
        displayToneAnalysis(data.tone_analysis);
        displaySuggestions(data.suggestions);
        displayImprovedVersion(data.improved_version);
        displayConfidenceScore(data.confidence_score);
        
        resultsContainer.style.display = 'block';
        resultsContainer.classList.add('fade-in');
        
        // Animate result cards
        const resultCards = resultsContainer.querySelectorAll('.result-card');
        resultCards.forEach((card, index) => {
            setTimeout(() => {
                card.classList.add('slide-up');
            }, index * 100);
        });
    }
    
    function displayEmotionScores(scores) {
        const container = document.getElementById('emotionScores');
        if (!container || !scores) return;
        
        container.innerHTML = '';
        
        Object.entries(scores).forEach(([emotion, score]) => {
            const scoreItem = document.createElement('div');
            scoreItem.className = 'score-item';
            
            const progressBar = document.createElement('div');
            progressBar.style.width = '100%';
            progressBar.style.height = '4px';
            progressBar.style.background = '#e5e7eb';
            progressBar.style.borderRadius = '2px';
            progressBar.style.marginTop = '8px';
            
            const progressFill = document.createElement('div');
            progressFill.style.height = '100%';
            progressFill.style.background = getScoreColor(score);
            progressFill.style.borderRadius = '2px';
            progressFill.style.transition = 'width 1s ease-out';
            progressFill.style.width = '0%';
            
            progressBar.appendChild(progressFill);
            
            scoreItem.innerHTML = `
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span class="score-label">${capitalize(emotion)}</span>
                    <span class="score-value ${getScoreClass(score)}">${score.toFixed(1)}%</span>
                </div>
            `;
            scoreItem.appendChild(progressBar);
            
            container.appendChild(scoreItem);
            
            // Animate progress bar
            setTimeout(() => {
                progressFill.style.width = `${score}%`;
            }, 100);
        });
    }
    
    function displayToneAnalysis(tones) {
        const container = document.getElementById('toneAnalysis');
        if (!container || !tones) return;
        
        container.innerHTML = '';
        
        Object.entries(tones).forEach(([tone, score]) => {
            const scoreItem = document.createElement('div');
            scoreItem.className = 'score-item';
            scoreItem.innerHTML = `
                <span class="score-label">${capitalize(tone)}</span>
                <span class="score-value ${getScoreClass(score)}">${score.toFixed(1)}%</span>
            `;
            container.appendChild(scoreItem);
        });
    }
    
    function displaySuggestions(suggestions) {
        const container = document.getElementById('suggestions');
        if (!container || !suggestions) return;
        
        container.innerHTML = '';
        
        suggestions.forEach((suggestion, index) => {
            const suggestionItem = document.createElement('div');
            suggestionItem.className = 'suggestion-item';
            suggestionItem.style.opacity = '0';
            suggestionItem.style.transform = 'translateX(-20px)';
            
            suggestionItem.innerHTML = `
                <div class="suggestion-number">${index + 1}</div>
                <div class="suggestion-text">${suggestion}</div>
            `;
            
            container.appendChild(suggestionItem);
            
            // Animate suggestion items
            setTimeout(() => {
                suggestionItem.style.transition = 'all 0.3s ease';
                suggestionItem.style.opacity = '1';
                suggestionItem.style.transform = 'translateX(0)';
            }, index * 100);
        });
    }
    
    function displayImprovedVersion(improvedText) {
        const container = document.getElementById('improvedVersion');
        if (!container) return;
        
        container.textContent = improvedText || 'No improved version available';
        
        // Add typewriter effect for improved text
        if (improvedText) {
            typeWriter(container, improvedText, 50);
        }
    }
    
    function displayConfidenceScore(score) {
        const container = document.getElementById('confidenceScore');
        if (!container) return;
        
        container.innerHTML = `
            <div class="confidence-score">0%</div>
            <div class="confidence-label">Analysis Confidence</div>
        `;
        
        // Animate confidence score
        const scoreElement = container.querySelector('.confidence-score');
        animateValue(scoreElement, 0, score || 0, 2000);
    }
    
    // Copy improved text functionality
    const copyBtn = document.getElementById('copyImproved');
    if (copyBtn) {
        copyBtn.addEventListener('click', function() {
            const improvedVersion = document.getElementById('improvedVersion');
            if (!improvedVersion) return;
            
            const text = improvedVersion.textContent;
            
            if (navigator.clipboard) {
                navigator.clipboard.writeText(text).then(() => {
                    showNotification('Improved text copied to clipboard!', 'success');
                    
                    // Visual feedback
                    this.innerHTML = '<i class="fas fa-check"></i> Copied!';
                    setTimeout(() => {
                        this.innerHTML = '<i class="fas fa-copy"></i> Copy';
                    }, 2000);
                });
            } else {
                // Fallback for older browsers
                const textArea = document.createElement('textarea');
                textArea.value = text;
                document.body.appendChild(textArea);
                textArea.select();
                document.execCommand('copy');
                document.body.removeChild(textArea);
                showNotification('Improved text copied to clipboard!', 'success');
            }
        });
    }
}

// Community features
function initCommunityFeatures() {
    // Category filtering
    const filterBtns = document.querySelectorAll('.filter-btn');
    filterBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            // Update active button
            filterBtns.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            
            // Filter posts with animation
            const category = this.dataset.category;
            filterCommunityPosts(category);
            
            showNotification(`Filtered by: ${category === 'all' ? 'All Categories' : category}`, 'info');
        });
    });
    
    // New post button
    const newPostBtn = document.getElementById('newPostBtn');
    if (newPostBtn) {
        newPostBtn.addEventListener('click', function() {
            showNotification('New post feature coming soon!', 'info');
        });
    }
    
    // Post interaction buttons
    const actionBtns = document.querySelectorAll('.post-action-btn');
    actionBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            
            const icon = this.querySelector('i');
            if (icon.classList.contains('fa-thumbs-up')) {
                // Like animation
                this.style.transform = 'scale(1.2)';
                setTimeout(() => {
                    this.style.transform = 'scale(1)';
                }, 150);
                
                showNotification('Thanks for your feedback!', 'success');
            }
        });
    });
}

// Animation and visual effects
function initAnimations() {
    // Intersection Observer for scroll animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Observe elements for scroll animations
    const animateElements = document.querySelectorAll('.feature-card, .analysis-item-card, .action-card, .achievement-item, .post-card, .stat-card');
    animateElements.forEach(el => {
        observer.observe(el);
    });
    
    // Parallax effect for hero section
    const hero = document.querySelector('.hero');
    if (hero) {
        window.addEventListener('scroll', () => {
            const scrolled = window.pageYOffset;
            const rate = scrolled * -0.5;
            hero.style.transform = `translateY(${rate}px)`;
        });
    }
}

// Utility functions
function initUtilities() {
    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + Enter to submit analysis form
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            const form = document.getElementById('analysis-form');
            if (form) {
                form.dispatchEvent(new Event('submit'));
            }
        }
        
        // Escape to clear notifications
        if (e.key === 'Escape') {
            const notifications = document.querySelectorAll('.notification');
            notifications.forEach(notification => {
                hideNotification(notification);
            });
        }
    });
    
    // Auto-save analysis text (localStorage)
    const textInput = document.getElementById('text');
    if (textInput) {
        // Load saved text
        const savedText = localStorage.getItem('analysisText');
        if (savedText) {
            textInput.value = savedText;
        }
        
        // Save text on change
        textInput.addEventListener('input', debounce(() => {
            localStorage.setItem('analysisText', textInput.value);
        }, 1000));
    }
}

// Helper functions
function capitalize(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
}

function getScoreClass(score) {
    if (score >= 70) return 'score-high';
    if (score >= 40) return 'score-medium';
    return 'score-low';
}

function getScoreColor(score) {
    if (score >= 70) return '#22c55e';
    if (score >= 40) return '#f59e0b';
    return '#ef4444';
}

function getCsrfToken() {
    const cookieValue = document.cookie
        .split('; ')
        .find(row => row.startsWith('csrftoken='));
    
    if (cookieValue) {
        return cookieValue.split('=')[1];
    }
    
    const metaTag = document.querySelector('meta[name="csrf-token"]');
    return metaTag ? metaTag.getAttribute('content') : '';
}

// Advanced animations
function animateValue(element, start, end, duration) {
    let startTimestamp = null;
    const step = (timestamp) => {
        if (!startTimestamp) startTimestamp = timestamp;
        const progress = Math.min((timestamp - startTimestamp) / duration, 1);
        const value = Math.floor(progress * (end - start) + start);
        element.textContent = value + '%';
        if (progress < 1) {
            window.requestAnimationFrame(step);
        }
    };
    window.requestAnimationFrame(step);
}

function animateProgressScore(card) {
    const scoreElement = card.querySelector('.progress-score');
    if (scoreElement) {
        const targetValue = parseInt(scoreElement.textContent);
        animateValue(scoreElement, 0, targetValue, 1500);
    }
}

function typeWriter(element, text, speed = 50) {
    element.textContent = '';
    let i = 0;
    
    function type() {
        if (i < text.length) {
            element.textContent += text.charAt(i);
            i++;
            setTimeout(type, speed);
        }
    }
    type();
}

function debounce(func, wait) {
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

// Notification system
function showNotification(message, type = 'info') {
    const existingNotifications = document.querySelectorAll('.notification');
    existingNotifications.forEach(notification => {
        hideNotification(notification);
    });
    
    const notification = document.createElement('div');
    notification.className = `notification notification--${type}`;
    notification.innerHTML = `
        <div class="notification__content">
            <div class="notification__icon">
                ${getNotificationIcon(type)}
            </div>
            <span class="notification__message">${message}</span>
            <button class="notification__close">&times;</button>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.classList.add('notification--show');
    }, 100);
    
    setTimeout(() => {
        hideNotification(notification);
    }, 5000);
    
    const closeBtn = notification.querySelector('.notification__close');
    closeBtn.addEventListener('click', () => {
        hideNotification(notification);
    });
}

function hideNotification(notification) {
    notification.classList.add('notification--hide');
    setTimeout(() => {
        if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
        }
    }, 300);
}

function getNotificationIcon(type) {
    const icons = {
        success: '<i class="fas fa-check-circle"></i>',
        error: '<i class="fas fa-exclamation-circle"></i>',
        warning: '<i class="fas fa-exclamation-triangle"></i>',
        info: '<i class="fas fa-info-circle"></i>'
    };
    return icons[type] || icons.info;
}

// Fallback analysis for demo purposes
function generateFallbackAnalysis(text) {
    const basic = analyzeBasicSentiment(text);
    
    return {
        emotion_scores: {
            positive: basic.positive,
            negative: basic.negative,
            neutral: basic.neutral
        },
        tone_analysis: {
            formal: Math.random() * 40 + 30,
            casual: Math.random() * 40 + 30,
            assertive: Math.random() * 50 + 25,
            empathetic: Math.random() * 50 + 25
        },
        suggestions: [
            "Consider adding more empathetic language",
            "Try to be more specific about your expectations",
            "Include a clear call to action"
        ],
        improved_version: `Here's an improved version: ${text.slice(0, 100)}...`,
        confidence_score: Math.floor(Math.random() * 30) + 70
    };
}

function analyzeBasicSentiment(text) {
    const positiveWords = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'love', 'like', 'happy', 'pleased'];
    const negativeWords = ['bad', 'terrible', 'awful', 'horrible', 'hate', 'dislike', 'angry', 'frustrated', 'disappointed', 'sad'];
    
    const lowerText = text.toLowerCase();
    let positive = 0;
    let negative = 0;
    
    positiveWords.forEach(word => {
        if (lowerText.includes(word)) positive += 10;
    });
    
    negativeWords.forEach(word => {
        if (lowerText.includes(word)) negative += 10;
    });
    
    const total = positive + negative;
    if (total === 0) {
        return { positive: 50, negative: 50, neutral: 0, dominant: 'neutral' };
    }
    
    const posPerc = (positive / total) * 100;
    const negPerc = (negative / total) * 100;
    
    return {
        positive: posPerc,
        negative: negPerc,
        neutral: 100 - posPerc - negPerc,
        dominant: posPerc > negPerc ? 'positive' : 'negative'
    };
}

// Global error handling
window.addEventListener('error', function(event) {
    console.error('JavaScript error:', event.error);
    showNotification('An unexpected error occurred', 'error');
});

window.addEventListener('unhandledrejection', function(event) {
    console.error('Unhandled promise rejection:', event.reason);
    showNotification('An unexpected error occurred', 'error');
});

// Notification styles (injected dynamically)
const notificationStyles = `
.notification {
    position: fixed;
    top: 20px;
    right: 20px;
    padding: 16px 20px;
    border-radius: 12px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.15);
    z-index: 10000;
    max-width: 400px;
    transform: translateX(100%);
    opacity: 0;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    border: 1px solid rgba(255, 255, 255, 0.2);
}

.notification--show {
    transform: translateX(0);
    opacity: 1;
}

.notification--hide {
    transform: translateX(100%);
    opacity: 0;
}

.notification--info {
    background: linear-gradient(135deg, #2563eb, #3b82f6);
    color: white;
}

.notification--success {
    background: linear-gradient(135deg, #10b981, #22c55e);
    color: white;
}

.notification--warning {
    background: linear-gradient(135deg, #f59e0b, #f97316);
    color: white;
}

.notification--error {
    background: linear-gradient(135deg, #ef4444, #f87171);
    color: white;
}

.notification__content {
    display: flex;
    align-items: center;
    gap: 12px;
}

.notification__icon {
    font-size: 18px;
    flex-shrink: 0;
}

.notification__message {
    flex: 1;
    font-weight: 500;
}

.notification__close {
    background: none;
    border: none;
    color: inherit;
    font-size: 20px;
    cursor: pointer;
    padding: 0;
    line-height: 1;
    opacity: 0.8;
    transition: opacity 0.2s;
}

.notification__close:hover {
    opacity: 1;
}

@media (max-width: 480px) {
    .notification {
        left: 20px;
        right: 20px;
        max-width: none;
        transform: translateY(-100%);
    }
    
    .notification--show {
        transform: translateY(0);
    }
    
    .notification--hide {
        transform: translateY(-100%);
    }
}
`;

// Add notification styles to document head if not already present
if (!document.querySelector('#notification-styles')) {
    const styleSheet = document.createElement('style');
    styleSheet.id = 'notification-styles';
    styleSheet.textContent = notificationStyles;
    document.head.appendChild(styleSheet);
}
