/**
 * Loading State Manager - Unified Loading System for POS-Sim-UI
 * 
 * Provides consistent loading states, progress tracking, and cancellation support
 * for all async operations across the application.
 * 
 * Usage Examples:
 * 
 * // Button loading
 * LoadingManager.showButtonLoading('btnStartAll', 'Starting...');
 * LoadingManager.hideButtonLoading('btnStartAll', 'Start All');
 * 
 * // Overlay with progress
 * LoadingManager.showOverlay('Processing streams...', 0);
 * LoadingManager.updateProgress('Processing streams...', 50, '5/10 complete');
 * LoadingManager.hideOverlay();
 * 
 * // Cancellation support
 * LoadingManager.showCancellableOperation('Starting streams...', cancelCallback);
 */

class LoadingStateManager {
  constructor() {
    this.activeOperations = new Map();
    this.overlayVisible = false;
    this.cancellationHandlers = new Map();
    this.originalButtonStates = new Map();
  }

  /**
   * Show loading state on a button
   * @param {string} buttonId - Button element ID
   * @param {string} loadingText - Text to show while loading
   * @param {boolean} disableButton - Whether to disable the button (default: true)
   */
  showButtonLoading(buttonId, loadingText, disableButton = true) {
    const button = document.getElementById(buttonId);
    if (!button) {
      console.warn(`Button with ID '${buttonId}' not found`);
      return;
    }

    // Store original state
    this.originalButtonStates.set(buttonId, {
      innerHTML: button.innerHTML,
      disabled: button.disabled,
      className: button.className
    });

    // Apply loading state
    button.innerHTML = `<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>${loadingText}`;
    if (disableButton) {
      button.disabled = true;
    }
    
    // Add loading class for styling
    button.classList.add('loading-state');
    
    this.activeOperations.set(buttonId, { type: 'button', startTime: Date.now() });
  }

  /**
   * Hide loading state on a button
   * @param {string} buttonId - Button element ID
   * @param {string} originalText - Original button text (optional, will restore from stored state)
   */
  hideButtonLoading(buttonId, originalText = null) {
    const button = document.getElementById(buttonId);
    if (!button) return;

    const originalState = this.originalButtonStates.get(buttonId);
    
    if (originalState) {
      // Restore original state
      button.innerHTML = originalText || originalState.innerHTML;
      button.disabled = originalState.disabled;
      button.className = originalState.className;
    } else if (originalText) {
      // Fallback to provided text
      button.innerHTML = originalText;
      button.disabled = false;
    }

    button.classList.remove('loading-state');
    this.activeOperations.delete(buttonId);
    this.originalButtonStates.delete(buttonId);
  }

  /**
   * Show full-screen loading overlay
   * @param {string} message - Loading message
   * @param {number} progress - Progress percentage (0-100, optional)
   * @param {string} subtext - Additional details (optional)
   */
  showOverlay(message, progress = null, subtext = null) {
    this.hideOverlay(); // Remove any existing overlay

    const overlay = document.createElement('div');
    overlay.id = 'loadingOverlay';
    overlay.className = 'loading-overlay';
    
    let progressHtml = '';
    if (progress !== null) {
      progressHtml = `
        <div class="loading-progress-container">
          <div class="progress mb-3" style="height: 8px;">
            <div class="progress-bar progress-bar-striped progress-bar-animated" 
                 role="progressbar" 
                 style="width: ${progress}%" 
                 id="loadingProgressBar">
            </div>
          </div>
          <div class="loading-progress-text" id="loadingProgressText">
            ${progress}% complete ${subtext ? `• ${subtext}` : ''}
          </div>
        </div>
      `;
    }

    overlay.innerHTML = `
      <div class="loading-backdrop"></div>
      <div class="loading-content">
        <div class="loading-spinner">
          <div class="spinner-border text-primary" role="status" style="width: 3rem; height: 3rem;">
            <span class="visually-hidden">Loading...</span>
          </div>
        </div>
        <div class="loading-message" id="loadingMessage">${message}</div>
        ${progressHtml}
        <div class="loading-actions" id="loadingActions">
          <!-- Cancel button will be added here if needed -->
        </div>
      </div>
    `;

    document.body.appendChild(overlay);
    this.overlayVisible = true;

    // Trigger animation
    setTimeout(() => overlay.classList.add('show'), 10);
  }

  /**
   * Update progress on the loading overlay
   * @param {string} message - Updated message
   * @param {number} progress - Progress percentage (0-100)
   * @param {string} subtext - Additional details
   */
  updateProgress(message, progress, subtext = null) {
    if (!this.overlayVisible) return;

    const messageEl = document.getElementById('loadingMessage');
    const progressBar = document.getElementById('loadingProgressBar');
    const progressText = document.getElementById('loadingProgressText');

    if (messageEl) messageEl.textContent = message;
    if (progressBar) progressBar.style.width = `${progress}%`;
    if (progressText) {
      progressText.textContent = `${progress}% complete ${subtext ? `• ${subtext}` : ''}`;
    }
  }

  /**
   * Hide the loading overlay
   */
  hideOverlay() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
      overlay.classList.remove('show');
      setTimeout(() => overlay.remove(), 300);
      this.overlayVisible = false;
      this.cancellationHandlers.clear();
    }
  }

  /**
   * Show a cancellable operation with cancel button
   * @param {string} message - Loading message
   * @param {Function} cancelCallback - Function to call when cancelled
   * @param {number} progress - Initial progress (optional)
   */
  showCancellableOperation(message, cancelCallback, progress = null) {
    this.showOverlay(message, progress);
    
    const actionsEl = document.getElementById('loadingActions');
    if (actionsEl) {
      const operationId = Date.now().toString();
      this.cancellationHandlers.set(operationId, cancelCallback);
      
      actionsEl.innerHTML = `
        <button class="btn btn-outline-danger mt-3" 
                onclick="LoadingManager.cancelOperation('${operationId}')"
                id="btnCancelOperation">
          <i class="bi bi-x-circle"></i> Cancel Operation
        </button>
      `;
    }
  }

  /**
   * Cancel an operation
   * @param {string} operationId - Operation identifier
   */
  cancelOperation(operationId) {
    const cancelHandler = this.cancellationHandlers.get(operationId);
    if (cancelHandler) {
      const cancelBtn = document.getElementById('btnCancelOperation');
      if (cancelBtn) {
        cancelBtn.disabled = true;
        cancelBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Cancelling...';
      }
      
      try {
        cancelHandler();
      } catch (error) {
        console.error('Error during cancellation:', error);
      }
      
      this.cancellationHandlers.delete(operationId);
    }
  }

  /**
   * Show inline loading state (for forms, sections, etc.)
   * @param {string} containerId - Container element ID
   * @param {string} message - Loading message
   */
  showInlineLoading(containerId, message) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const loadingEl = document.createElement('div');
    loadingEl.className = 'inline-loading';
    loadingEl.id = `${containerId}-loading`;
    loadingEl.innerHTML = `
      <div class="d-flex align-items-center justify-content-center p-4">
        <div class="spinner-border spinner-border-sm text-primary me-2" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
        <span class="text-muted">${message}</span>
      </div>
    `;

    container.style.position = 'relative';
    container.appendChild(loadingEl);
  }

  /**
   * Hide inline loading state
   * @param {string} containerId - Container element ID
   */
  hideInlineLoading(containerId) {
    const loadingEl = document.getElementById(`${containerId}-loading`);
    if (loadingEl) {
      loadingEl.remove();
    }
  }

  /**
   * Show skeleton loading for lists/grids
   * @param {string} containerId - Container element ID
   * @param {number} itemCount - Number of skeleton items to show
   */
  showSkeletonLoading(containerId, itemCount = 3) {
    const container = document.getElementById(containerId);
    if (!container) return;

    let skeletonHtml = '';
    for (let i = 0; i < itemCount; i++) {
      skeletonHtml += `
        <div class="skeleton-item card mb-3">
          <div class="card-body">
            <div class="skeleton-line skeleton-title mb-2"></div>
            <div class="skeleton-line skeleton-text mb-2"></div>
            <div class="skeleton-line skeleton-text-short"></div>
          </div>
        </div>
      `;
    }

    container.innerHTML = `<div class="skeleton-loading">${skeletonHtml}</div>`;
  }

  /**
   * Get active operations count
   */
  getActiveOperationsCount() {
    return this.activeOperations.size;
  }

  /**
   * Check if a specific operation is active
   * @param {string} operationId - Operation identifier
   */
  isOperationActive(operationId) {
    return this.activeOperations.has(operationId);
  }

  /**
   * Show toast notification with loading completion
   * @param {string} message - Success/error message
   * @param {string} type - Toast type (success, warning, danger, info)
   * @param {string} title - Toast title (optional)
   */
  showCompletionToast(message, type = 'success', title = null) {
    // Use existing toast system if available, otherwise fallback
    if (typeof showToast === 'function') {
      showToast(message, type, title);
    } else if (typeof showSuccess === 'function' && type === 'success') {
      showSuccess(message);
    } else if (typeof showError === 'function' && type === 'danger') {
      showError(message);
    } else {
      // Simple fallback toast
      const toast = document.createElement('div');
      toast.className = `toast align-items-center text-white bg-${type} border-0 position-fixed top-0 end-0 m-3`;
      toast.style.zIndex = '9999';
      toast.innerHTML = `
        <div class="d-flex">
          <div class="toast-body">
            ${title ? `<strong>${title}</strong><br>` : ''}${message}
          </div>
          <button type="button" class="btn-close btn-close-white me-2 m-auto" 
                  onclick="this.parentElement.parentElement.remove()"></button>
        </div>
      `;
      document.body.appendChild(toast);
      setTimeout(() => toast.remove(), 5000);
    }
  }
}

// Create global instance
window.LoadingManager = new LoadingStateManager();

// CSS Styles for loading states
if (!document.getElementById('loading-manager-styles')) {
  const styles = document.createElement('style');
  styles.id = 'loading-manager-styles';
  styles.textContent = `
    /* Loading Overlay Styles */
    .loading-overlay {
      position: fixed;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      z-index: 9999;
      opacity: 0;
      visibility: hidden;
      transition: opacity 0.3s ease, visibility 0.3s ease;
    }

    .loading-overlay.show {
      opacity: 1;
      visibility: visible;
    }

    .loading-backdrop {
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      background: rgba(0, 0, 0, 0.7);
      backdrop-filter: blur(4px);
    }

    .loading-content {
      position: absolute;
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      background: var(--bs-body-bg, #ffffff);
      padding: 2rem;
      border-radius: 12px;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
      text-align: center;
      min-width: 300px;
      max-width: 500px;
    }

    .loading-spinner {
      margin-bottom: 1rem;
    }

    .loading-message {
      font-size: 1.125rem;
      font-weight: 600;
      color: var(--bs-body-color, #000000);
      margin-bottom: 1rem;
    }

    .loading-progress-container {
      margin: 1rem 0;
    }

    .loading-progress-text {
      font-size: 0.875rem;
      color: var(--bs-secondary, #6c757d);
    }

    /* Button Loading State */
    .btn.loading-state {
      cursor: not-allowed;
      opacity: 0.8;
    }

    /* Inline Loading */
    .inline-loading {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: rgba(255, 255, 255, 0.9);
      z-index: 10;
      border-radius: inherit;
    }

    /* Skeleton Loading */
    .skeleton-loading {
      animation: pulse 1.5s ease-in-out infinite;
    }

    .skeleton-item {
      background: #f8f9fa;
      border: 1px solid #e9ecef;
    }

    .skeleton-line {
      height: 1rem;
      background: linear-gradient(90deg, #e9ecef 25%, #f8f9fa 50%, #e9ecef 75%);
      background-size: 200% 100%;
      animation: shimmer 1.5s infinite;
      border-radius: 4px;
    }

    .skeleton-title {
      height: 1.25rem;
      width: 60%;
    }

    .skeleton-text {
      height: 0.875rem;
      width: 100%;
    }

    .skeleton-text-short {
      height: 0.875rem;
      width: 40%;
    }

    @keyframes shimmer {
      0% {
        background-position: -200% 0;
      }
      100% {
        background-position: 200% 0;
      }
    }

    @keyframes pulse {
      0%, 100% {
        opacity: 1;
      }
      50% {
        opacity: 0.7;
      }
    }

    /* Dark theme support */
    body.dark-theme .loading-content {
      background: var(--bs-dark, #212529);
      color: var(--bs-light, #ffffff);
    }

    body.dark-theme .inline-loading {
      background: rgba(33, 37, 41, 0.9);
    }

    body.dark-theme .skeleton-item {
      background: #343a40;
      border-color: #495057;
    }

    body.dark-theme .skeleton-line {
      background: linear-gradient(90deg, #495057 25%, #343a40 50%, #495057 75%);
      background-size: 200% 100%;
    }

    /* Terminal Card Loading States */
    .terminal-stream-card.loading {
      opacity: 0.7;
      pointer-events: none;
    }

    .terminal-stream-card.loading .terminal-actions {
      opacity: 0.5;
    }

    .terminal-stream-card.loading::after {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.4), transparent);
      animation: loading-shimmer 1.5s infinite;
    }

    @keyframes loading-shimmer {
      0% { transform: translateX(-100%); }
      100% { transform: translateX(100%); }
    }

    /* Status dots with loading animation */
    .status-dot {
      position: relative;
      display: inline-block;
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background-color: #6c757d;
      margin-right: 0.25rem;
    }

    .status-dot.active {
      background-color: var(--persian-green, #1F9987);
      box-shadow: 0 0 0 2px rgba(31, 153, 135, 0.3);
    }

    .status-dot.loading {
      background-color: var(--amber, #FFC40C);
      animation: pulse-loading 1s infinite;
    }

    @keyframes pulse-loading {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.5; }
    }
  `;
  document.head.appendChild(styles);
}

// Export for module systems
if (typeof module !== 'undefined' && module.exports) {
  module.exports = LoadingStateManager;
}