# Analytics Feeds Modal Fix

## Issue
The "Create Feed" button on the Analytics Feeds page was not showing the modal dialog.

## Root Cause
The analytics_feeds.html template was using custom modal CSS that conflicted with Bootstrap 5's modal system already loaded in the sidebar_layout.html. The custom CSS had `display: none` that was not being properly overridden when the `.active` class was added.

## Solution Applied

### 1. Converted to Bootstrap 5 Modal Structure
- Changed from custom modal div to Bootstrap's proper modal structure
- Added proper Bootstrap classes: `modal fade`, `modal-dialog`, `modal-dialog-centered`, `modal-dialog-scrollable`
- Structured the modal with proper Bootstrap sections: `modal-header`, `modal-body`, `modal-footer`

### 2. Updated JavaScript Functions
**Before:**
```javascript
function showCreateFeedModal() {
    const modal = document.getElementById('createFeedModal');
    modal.classList.add('active');
    modal.style.display = 'flex';
}
```

**After:**
```javascript
function showCreateFeedModal() {
    const modalEl = document.getElementById('createFeedModal');
    const modal = new bootstrap.Modal(modalEl);
    modal.show();
}
```

### 3. Updated Form Structure
- Changed `form-group` to Bootstrap's `mb-3` class
- Changed select elements from `form-control` to `form-select`
- Added `form-text` class to help text alongside custom `form-help` class
- Moved submit button to modal-footer for better UX

### 4. Fixed Dark Mode Support
Added CSS variables and dark mode styling:
```css
:root {
    --march-blue: #0067AB;
    --march-teal: #1F9987;
    --text-primary: #2c3e50;
}

[data-theme="dark"] {
    --text-primary: #e2e8f0;
}
```

Added dark mode styles for:
- Form controls and selects
- Form labels
- Modal content
- Form help text

### 5. Improved UX
- Added click-outside-to-close functionality
- Used Bootstrap's built-in close button with proper accessibility
- Moved action buttons to modal footer following Bootstrap best practices
- Made the form scrollable for long forms

## Files Modified
- `app/templates/analytics_feeds.html`
  - Updated modal HTML structure (lines 385-454)
  - Updated modal CSS (lines 248-262, 265-277)
  - Updated JavaScript functions (lines 619-638)
  - Added CSS variables (lines 7-16)

## Testing
1. Navigate to Analytics Feeds page: http://localhost:8090/analytics-feeds
2. Click "Create Feed" button
3. Modal should appear with proper styling in both light and dark modes
4. Click outside modal or press ESC to close
5. Form should be scrollable if content exceeds viewport height

## Benefits
- ✅ Consistent with rest of application (using Bootstrap modals)
- ✅ Better accessibility (proper ARIA labels and Bootstrap semantics)
- ✅ Improved UX (footer buttons, scrollable content)
- ✅ Dark mode support
- ✅ Mobile responsive
- ✅ Standard keyboard navigation (ESC to close)
