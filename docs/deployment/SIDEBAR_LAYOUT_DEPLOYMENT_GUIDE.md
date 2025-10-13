# Sidebar Layout v2 Deployment Guide

## 📋 Overview

The v2 sidebar layout provides a consistent, modern interface across all pages with:

- Fixed left sidebar navigation
- Top bar with page title and actions
- Light/dark theme toggle
- Responsive design
- Reusable components

## 📁 File Structure

```
app/templates/
├── layouts/
│   └── sidebar_layout.html        # Main layout template
├── partials/
│   └── _sidebar_nav.html          # Reusable sidebar navigation
├── pages/
│   ├── your_page.html             # Your page extends the layout
│   └── ...
└── archive/
    ├── ux_testing_v1.html         # Saved v1 design
    └── ux_testing_v3.html         # Saved v3 design
```

## 🚀 How to Deploy to a New Page

### Method 1: Extend the Layout (Recommended)

Create or update your page template:

```html
{% extends "layouts/sidebar_layout.html" %} {% block title %}Your Page Name -
POS Console{% endblock %} {% block page_icon %}<i class="bi bi-your-icon"></i>{%
endblock %} {% block page_title %}Your Page Name{% endblock %} {% block
top_actions %}
<!-- Optional: Add action buttons -->
<button class="action-btn primary">
  <i class="bi bi-plus-circle"></i>
  New Item
</button>
{% endblock %} {% block content %}
<!-- Your page content here -->
<div class="container-fluid">
  <h2>Your Content</h2>
  <!-- Add your HTML here -->
</div>
{% endblock %} {% block page_styles %}
<style>
  /* Add page-specific CSS here */
</style>
{% endblock %} {% block page_scripts %}
<script>
  // Add page-specific JavaScript here
</script>
{% endblock %}
```

### Method 2: Component Styles (For Custom Cards/Stats)

Add these common component styles to your `{% block page_styles %}`:

```css
/* Stats Cards */
.stats-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.stat-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transform: translateY(-2px);
}

body.dark-theme .stat-card {
  background: #2a2d35;
}

.stat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
}

.stat-title {
  font-size: 0.875rem;
  color: #6b7280;
  font-weight: 500;
}

body.dark-theme .stat-title {
  color: rgba(255, 255, 255, 0.6);
}

.stat-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
  color: white;
}

.icon-blue {
  background: linear-gradient(135deg, var(--masitee-blue), var(--cyan));
}
.icon-green {
  background: linear-gradient(135deg, var(--persian-green), #2ecc71);
}
.icon-amber {
  background: linear-gradient(135deg, var(--amber), #f39c12);
}
.icon-red {
  background: linear-gradient(135deg, var(--red-orange), #c0392b);
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  color: var(--cello-navy);
  margin-bottom: 0.25rem;
}

body.dark-theme .stat-value {
  color: rgba(255, 255, 255, 0.87);
}

.stat-label {
  font-size: 0.75rem;
  color: #10b981;
  font-weight: 500;
}

/* Content Cards */
.content-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  margin-bottom: 1.5rem;
}

body.dark-theme .content-card {
  background: #2a2d35;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #e5e7eb;
}

body.dark-theme .card-header {
  border-bottom-color: rgba(255, 255, 255, 0.1);
}

.card-title {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--cello-navy);
  margin: 0;
}

body.dark-theme .card-title {
  color: rgba(255, 255, 255, 0.87);
}
```

## 📝 Example Pages to Convert

### Priority Order:

1. ✅ UX Testing Hub (already done)
2. 🔄 Multi-Vertical Management
3. 🔄 Users Page
4. 🔄 Settings Page
5. 🔄 Automation Page
6. 🔄 Debug Interface
7. 🔄 Debug 2 - Professional
8. 🔄 Dashboard

### Example: Converting Multi-Vertical Management

**Before:** Standalone HTML with custom navigation

**After:**

```html
{% extends "layouts/sidebar_layout.html" %} {% block title %}Multi-Vertical
Management - POS Console{% endblock %} {% block page_icon %}<i
  class="bi bi-grid-3x3-gap-fill"
></i
>{% endblock %} {% block page_title %}Multi-Vertical Management{% endblock %} {%
block top_actions %}
<button class="action-btn" onclick="openFilters()">
  <i class="bi bi-funnel"></i>
  Filters
</button>
<button class="action-btn primary" onclick="createNewVertical()">
  <i class="bi bi-plus-circle"></i>
  New Vertical
</button>
{% endblock %} {% block content %}
<!-- Existing page content from multi_vertical_management.html -->
<!-- Just keep the main content, remove head, nav, footer -->
{% endblock %} {% block page_scripts %}
<script>
  // Existing JavaScript from the page
</script>
{% endblock %}
```

## 🎨 Customization Options

### Custom Sidebar for Specific Pages

Override the sidebar navigation for a specific page:

```html
{% block sidebar_nav %}
<div class="nav-section">
  <div class="nav-section-title">Custom Menu</div>
  <a href="#" class="nav-item active">
    <i class="bi bi-house"></i>
    <span>Custom Item</span>
  </a>
</div>
{% endblock %}
```

### Add Page-Specific Action Buttons

```html
{% block top_actions %}
<button class="action-btn" onclick="exportData()">
  <i class="bi bi-download"></i>
  Export
</button>
<button class="action-btn" onclick="refreshData()">
  <i class="bi bi-arrow-clockwise"></i>
  Refresh
</button>
<button class="action-btn primary" onclick="createNew()">
  <i class="bi bi-plus-circle"></i>
  Create New
</button>
{% endblock %}
```

## 🔧 Configuration

### Update Navigation Items

Edit `app/templates/partials/_sidebar_nav.html` to:

- Add new menu items
- Remove items
- Reorganize sections
- Change icons

### Theme Configuration

The layout uses a single `appTheme` localStorage key for theme persistence across all pages.

**Default:** Light theme
**Storage Key:** `localStorage.getItem('appTheme')`

## ✅ Benefits

- **Consistency:** All pages look and feel the same
- **Maintainability:** Update navigation in one place
- **Theme Support:** Automatic light/dark mode on all pages
- **Responsive:** Mobile-friendly by default
- **Performance:** Shared CSS means faster page loads
- **Accessibility:** Proper semantic HTML structure

## 🐛 Troubleshooting

### Issue: Navigation not highlighting

**Solution:** Ensure the `data-page` attribute matches your route name

### Issue: Theme not persisting

**Solution:** Check that localStorage is enabled in browser

### Issue: Sidebar overlapping content

**Solution:** Verify `.main-wrapper { margin-left: 280px; }` is present

### Issue: Custom styles not applying

**Solution:** Use `{% block page_styles %}` for page-specific CSS

## 📦 Migration Checklist

For each page:

- [ ] Backup original file
- [ ] Create new file extending `layouts/sidebar_layout.html`
- [ ] Copy main content to `{% block content %}`
- [ ] Move custom CSS to `{% block page_styles %}`
- [ ] Move custom JS to `{% block page_scripts %}`
- [ ] Set page icon and title
- [ ] Add top action buttons if needed
- [ ] Test light and dark themes
- [ ] Verify navigation highlighting
- [ ] Check responsive behavior

## 🎯 Next Steps

1. **Convert existing pages** one by one using this guide
2. **Test each conversion** in both light and dark modes
3. **Update navigation** in `_sidebar_nav.html` as needed
4. **Document any page-specific customizations**
5. **Create reusable component snippets** for common patterns
