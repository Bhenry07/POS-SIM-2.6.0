/**
 * Permission Helper Module
 * 
 * Provides frontend permission checks for UI elements
 * Integrates with backend permission system
 */

// Global permission state
window.userPermissions = {
    permissions: [],
    isAdmin: false,
    isLoaded: false
};

/**
 * Load current user permissions from backend
 * Should be called on page load
 */
async function loadUserPermissions() {
    try {
        const response = await fetch('/api/auth/me', {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            window.userPermissions = {
                permissions: data.permissions || [],
                isAdmin: data.is_admin || false,
                isLoaded: true,
                userId: data.id,
                username: data.username,
                profileName: data.profile_name
            };
            
            console.log('✅ Permissions loaded:', {
                count: window.userPermissions.permissions.length,
                isAdmin: window.userPermissions.isAdmin,
                profile: window.userPermissions.profileName
            });
            
            // Trigger custom event for other modules
            document.dispatchEvent(new CustomEvent('permissionsLoaded', {
                detail: window.userPermissions
            }));
            
            return window.userPermissions;
        } else {
            console.warn('⚠️ Failed to load permissions:', response.status);
            window.userPermissions.isLoaded = true;
            return window.userPermissions;
        }
    } catch (error) {
        console.error('❌ Error loading permissions:', error);
        window.userPermissions.isLoaded = true;
        return window.userPermissions;
    }
}

/**
 * Check if user has a specific permission
 * @param {string} permission - Permission name (e.g., 'create_vertical')
 * @returns {boolean} - True if user has permission
 */
function hasPermission(permission) {
    if (!window.userPermissions.isLoaded) {
        console.warn('⚠️ Permissions not loaded yet');
        return false;
    }
    
    // Admins have all permissions
    if (window.userPermissions.isAdmin) {
        return true;
    }
    
    return window.userPermissions.permissions.includes(permission);
}

/**
 * Check if user has ANY of the specified permissions
 * @param {string[]} permissions - Array of permission names
 * @returns {boolean} - True if user has at least one permission
 */
function hasAnyPermission(permissions) {
    return permissions.some(perm => hasPermission(perm));
}

/**
 * Check if user has ALL of the specified permissions
 * @param {string[]} permissions - Array of permission names
 * @returns {boolean} - True if user has all permissions
 */
function hasAllPermissions(permissions) {
    return permissions.every(perm => hasPermission(perm));
}

/**
 * Check if user is an administrator
 * @returns {boolean} - True if user is admin
 */
function isAdmin() {
    return window.userPermissions.isAdmin;
}

/**
 * Disable a button and add tooltip explaining why
 * @param {HTMLElement} button - Button element to disable
 * @param {string} permission - Required permission name
 */
function disableButtonWithPermission(button, permission) {
    if (!button) return;
    
    button.disabled = true;
    button.classList.add('permission-disabled');
    button.title = `Permission required: ${permission}`;
    button.style.cursor = 'not-allowed';
    button.style.opacity = '0.6';
    
    // Add lock icon if it doesn't exist
    if (!button.querySelector('.permission-lock-icon')) {
        const icon = document.createElement('i');
        icon.className = 'bi bi-lock-fill permission-lock-icon';
        icon.style.marginLeft = '5px';
        icon.style.fontSize = '0.85em';
        button.appendChild(icon);
    }
}

/**
 * Enable a button (remove permission restrictions)
 * @param {HTMLElement} button - Button element to enable
 */
function enableButton(button) {
    if (!button) return;
    
    button.disabled = false;
    button.classList.remove('permission-disabled');
    button.title = '';
    button.style.cursor = '';
    button.style.opacity = '';
    
    // Remove lock icon
    const lockIcon = button.querySelector('.permission-lock-icon');
    if (lockIcon) {
        lockIcon.remove();
    }
}

/**
 * Apply permission check to a button
 * @param {string} buttonSelector - CSS selector for button
 * @param {string|string[]} requiredPermissions - Required permission(s)
 * @param {string} mode - 'any' or 'all' (default: 'any')
 */
function applyPermissionToButton(buttonSelector, requiredPermissions, mode = 'any') {
    const button = document.querySelector(buttonSelector);
    if (!button) return;
    
    const permissions = Array.isArray(requiredPermissions) ? requiredPermissions : [requiredPermissions];
    
    const hasAccess = mode === 'all' 
        ? hasAllPermissions(permissions)
        : hasAnyPermission(permissions);
    
    if (hasAccess) {
        enableButton(button);
    } else {
        const permString = permissions.join(', ');
        disableButtonWithPermission(button, permString);
    }
}

/**
 * Apply permission checks to all buttons with data-permission attribute
 */
function applyAllPermissions() {
    if (!window.userPermissions.isLoaded) {
        console.warn('⚠️ Permissions not loaded, waiting...');
        // Retry after permissions are loaded
        document.addEventListener('permissionsLoaded', applyAllPermissions, { once: true });
        return;
    }
    
    // Find all elements with data-permission attribute
    const permissionElements = document.querySelectorAll('[data-permission]');
    
    console.log(`🔍 Found ${permissionElements.length} elements with permissions`);
    
    permissionElements.forEach(element => {
        const requiredPerms = element.dataset.permission.split(',').map(p => p.trim());
        const mode = element.dataset.permissionMode || 'any';
        
        const hasAccess = mode === 'all'
            ? hasAllPermissions(requiredPerms)
            : hasAnyPermission(requiredPerms);
        
        if (element.tagName === 'BUTTON' || element.tagName === 'A') {
            if (hasAccess) {
                enableButton(element);
            } else {
                disableButtonWithPermission(element, requiredPerms.join(', '));
            }
        } else {
            // For non-button elements, hide if no permission
            if (!hasAccess) {
                element.style.display = 'none';
            }
        }
    });
    
    console.log('✅ Permission checks applied');
}

/**
 * Show element only if user has permission
 * @param {string} selector - CSS selector
 * @param {string|string[]} requiredPermissions - Required permission(s)
 */
function showIfHasPermission(selector, requiredPermissions) {
    const element = document.querySelector(selector);
    if (!element) return;
    
    const permissions = Array.isArray(requiredPermissions) ? requiredPermissions : [requiredPermissions];
    const hasAccess = hasAnyPermission(permissions);
    
    element.style.display = hasAccess ? '' : 'none';
}

/**
 * Initialize permission system
 * Call this on page load
 */
async function initPermissions() {
    console.log('🔐 Initializing permission system...');
    
    // Load permissions from backend
    await loadUserPermissions();
    
    // Apply permissions to all marked elements
    applyAllPermissions();
    
    console.log('✅ Permission system initialized');
}

// Auto-initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initPermissions);
} else {
    // DOM already loaded
    initPermissions();
}

// Export functions for use in other scripts
window.PermissionHelper = {
    loadUserPermissions,
    hasPermission,
    hasAnyPermission,
    hasAllPermissions,
    isAdmin,
    applyPermissionToButton,
    applyAllPermissions,
    showIfHasPermission,
    disableButtonWithPermission,
    enableButton,
    initPermissions
};
