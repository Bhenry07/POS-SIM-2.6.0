/**
 * Enhanced Error Handling and Toast Notification System
 * Provides structured error display with recovery actions
 */

class ErrorToastManager {
    constructor() {
        this.container = null;
        this.init();
    }

    init() {
        // Create toast container if it doesn't exist
        if (!document.getElementById('error-toast-container')) {
            this.container = document.createElement('div');
            this.container.id = 'error-toast-container';
            this.container.className = 'toast-container position-fixed top-0 end-0 p-3';
            this.container.style.zIndex = '9999';
            document.body.appendChild(this.container);
        } else {
            this.container = document.getElementById('error-toast-container');
        }
    }

    /**
     * Show a structured error toast with recovery actions
     * @param {Object} errorResponse - Structured error response from API
     */
    showStructuredError(errorResponse) {
        const toastId = `error-toast-${Date.now()}`;
        
        // Determine toast type based on HTTP status
        let toastType = 'error';
        if (errorResponse.http_status === 404) toastType = 'warning';
        else if (errorResponse.http_status === 403) toastType = 'danger';
        else if (errorResponse.http_status >= 500) toastType = 'danger';

        const toast = this.createToast({
            id: toastId,
            type: toastType,
            title: errorResponse.title || `Error ${errorResponse.http_status}`,
            message: errorResponse.message || 'An error occurred',
            errorCode: errorResponse.error_code,
            requestId: errorResponse.request_id,
            suggestions: errorResponse.suggestions || [],
            recoveryActions: errorResponse.recovery_actions || [],
            autoHide: errorResponse.http_status < 500, // Don't auto-hide server errors
            duration: errorResponse.http_status >= 500 ? 0 : 10000 // Server errors stay until dismissed
        });

        this.container.appendChild(toast);
        
        // Initialize Bootstrap toast
        const bsToast = new bootstrap.Toast(toast, {
            autohide: errorResponse.http_status < 500,
            delay: errorResponse.http_status >= 500 ? 0 : 10000
        });
        
        bsToast.show();

        // Auto-remove after hiding
        toast.addEventListener('hidden.bs.toast', () => {
            toast.remove();
        });

        return toastId;
    }

    /**
     * Show a simple success toast
     * @param {string} message - Success message
     * @param {number} duration - Duration in milliseconds
     */
    showSuccess(message, duration = 5000) {
        const toast = this.createToast({
            id: `success-toast-${Date.now()}`,
            type: 'success',
            title: 'Success',
            message: message,
            autoHide: true,
            duration: duration
        });

        this.container.appendChild(toast);
        
        const bsToast = new bootstrap.Toast(toast, {
            autohide: true,
            delay: duration
        });
        
        bsToast.show();

        toast.addEventListener('hidden.bs.toast', () => {
            toast.remove();
        });
    }

    /**
     * Show a warning toast
     * @param {string} message - Warning message
     * @param {Array} suggestions - Optional suggestions
     */
    showWarning(message, suggestions = []) {
        const toast = this.createToast({
            id: `warning-toast-${Date.now()}`,
            type: 'warning',
            title: 'Warning',
            message: message,
            suggestions: suggestions,
            autoHide: true,
            duration: 8000
        });

        this.container.appendChild(toast);
        
        const bsToast = new bootstrap.Toast(toast, {
            autohide: true,
            delay: 8000
        });
        
        bsToast.show();

        toast.addEventListener('hidden.bs.toast', () => {
            toast.remove();
        });
    }

    /**
     * Create a toast element
     * @param {Object} options - Toast configuration
     */
    createToast(options) {
        const {
            id,
            type = 'info',
            title,
            message,
            errorCode,
            requestId,
            suggestions = [],
            recoveryActions = [],
            autoHide = true,
            duration = 5000
        } = options;

        // Color schemes for different toast types
        const typeStyles = {
            success: { bg: 'bg-success', icon: '✅', border: 'border-success' },
            warning: { bg: 'bg-warning', icon: '⚠️', border: 'border-warning' },
            error: { bg: 'bg-danger', icon: '❌', border: 'border-danger' },
            danger: { bg: 'bg-danger', icon: '🚨', border: 'border-danger' },
            info: { bg: 'bg-info', icon: 'ℹ️', border: 'border-info' }
        };

        const style = typeStyles[type] || typeStyles.info;

        const toast = document.createElement('div');
        toast.id = id;
        toast.className = `toast align-items-center text-white ${style.bg} ${style.border}`;
        toast.setAttribute('role', 'alert');
        toast.setAttribute('aria-live', 'assertive');
        toast.setAttribute('aria-atomic', 'true');
        toast.style.minWidth = '400px';

        let suggestionsList = '';
        if (suggestions.length > 0) {
            suggestionsList = `
                <div class="mt-2">
                    <strong>💡 Suggestions:</strong>
                    <ul class="mb-0 mt-1" style="padding-left: 1.2rem; font-size: 0.9rem;">
                        ${suggestions.map(s => `<li>${s}</li>`).join('')}
                    </ul>
                </div>
            `;
        }

        let actionsHtml = '';
        if (recoveryActions.length > 0) {
            actionsHtml = `
                <div class="mt-2 d-flex flex-wrap gap-2">
                    ${recoveryActions.map(action => {
                        const btnClass = action.action === 'navigate' ? 'btn-light' : 
                                       action.action === 'retry' ? 'btn-outline-light' : 'btn-secondary';
                        return `
                            <button class="btn btn-sm ${btnClass}" 
                                    onclick="handleRecoveryAction('${action.action}', '${action.url || ''}', '${action.label}', '${id}')"
                                    style="font-size: 0.8rem;">
                                ${action.icon || ''} ${action.label}
                            </button>
                        `;
                    }).join('')}
                </div>
            `;
        }

        let metaInfo = '';
        if (errorCode || requestId) {
            metaInfo = `
                <div class="mt-2 pt-2 border-top border-light" style="font-size: 0.75rem; opacity: 0.9;">
                    ${errorCode ? `Code: ${errorCode}` : ''}
                    ${errorCode && requestId ? ' | ' : ''}
                    ${requestId ? `ID: ${requestId}` : ''}
                </div>
            `;
        }

        toast.innerHTML = `
            <div class="d-flex">
                <div class="toast-body flex-grow-1">
                    <div class="d-flex align-items-start">
                        <div class="me-2" style="font-size: 1.2rem;">${style.icon}</div>
                        <div class="flex-grow-1">
                            <strong>${title}</strong>
                            <div class="mt-1">${message}</div>
                            ${suggestionsList}
                            ${actionsHtml}
                            ${metaInfo}
                        </div>
                    </div>
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" 
                        data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        `;

        return toast;
    }

    /**
     * Clear all toasts
     */
    clearAll() {
        const toasts = this.container.querySelectorAll('.toast');
        toasts.forEach(toast => {
            const bsToast = bootstrap.Toast.getInstance(toast);
            if (bsToast) {
                bsToast.hide();
            } else {
                toast.remove();
            }
        });
    }
}

// Global recovery action handler
window.handleRecoveryAction = function(action, url, label, toastId) {
    console.log(`Recovery action: ${action}`, { url, label, toastId });
    
    switch (action) {
        case 'navigate':
            if (url) {
                window.location.href = url;
            }
            break;
            
        case 'refresh':
            window.location.reload();
            break;
            
        case 'retry':
            // Hide the current toast first
            const toast = document.getElementById(toastId);
            if (toast) {
                const bsToast = bootstrap.Toast.getInstance(toast);
                if (bsToast) bsToast.hide();
            }
            
            // Retry the last action (reload page or go back)
            if (url) {
                window.location.href = url;
            } else {
                window.location.reload();
            }
            break;
            
        case 'contact':
            // Open email client or support form
            const subject = encodeURIComponent('Support Request - Error Assistance');
            const body = encodeURIComponent(`
I need assistance with an error I encountered.

Error Details:
- Page: ${window.location.href}
- Time: ${new Date().toISOString()}
- Action attempted: ${label}

Please help me resolve this issue.
            `);
            window.location.href = `mailto:support@yourcompany.com?subject=${subject}&body=${body}`;
            break;
            
        default:
            console.warn(`Unknown recovery action: ${action}`);
    }
};

// Enhanced API error handling
window.handleApiError = async function(response) {
    try {
        // Try to parse as structured error response
        const errorData = await response.json();
        
        if (errorData.error_code && errorData.message) {
            // This is a structured error response
            window.errorToast.showStructuredError(errorData);
        } else {
            // Fallback for non-structured errors
            window.errorToast.showStructuredError({
                http_status: response.status,
                error_code: `HTTP_${response.status}`,
                title: `Error ${response.status}`,
                message: errorData.detail || errorData.message || 'An error occurred',
                suggestions: ['Please try again', 'Contact support if the problem persists'],
                recovery_actions: [
                    { label: 'Try Again', action: 'retry', icon: '🔄' },
                    { label: 'Go Home', action: 'navigate', url: '/', icon: '🏠' }
                ]
            });
        }
    } catch (parseError) {
        // Couldn't parse JSON, show generic error
        window.errorToast.showStructuredError({
            http_status: response.status,
            error_code: `HTTP_${response.status}`,
            title: `Error ${response.status}`,
            message: `An error occurred (${response.statusText})`,
            suggestions: ['Please try again', 'Check your internet connection'],
            recovery_actions: [
                { label: 'Try Again', action: 'retry', icon: '🔄' },
                { label: 'Go Home', action: 'navigate', url: '/', icon: '🏠' }
            ]
        });
    }
};

// Initialize global error toast manager
document.addEventListener('DOMContentLoaded', function() {
    window.errorToast = new ErrorToastManager();
    
    // Global error handler for unhandled promise rejections
    window.addEventListener('unhandledrejection', function(event) {
        console.error('Unhandled promise rejection:', event.reason);
        
        if (event.reason && event.reason.response) {
            // This looks like a fetch error
            handleApiError(event.reason.response);
        } else {
            // Generic error
            window.errorToast.showStructuredError({
                http_status: 500,
                error_code: 'UNHANDLED_ERROR',
                title: 'Unexpected Error',
                message: 'An unexpected error occurred in the application',
                suggestions: ['Try refreshing the page', 'Contact support if the problem persists'],
                recovery_actions: [
                    { label: 'Refresh Page', action: 'refresh', icon: '🔄' },
                    { label: 'Contact Support', action: 'contact', icon: '🆘' }
                ]
            });
        }
    });
});

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ErrorToastManager;
}