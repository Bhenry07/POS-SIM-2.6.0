# Page Conversion Template
# Copy this and fill in the blanks for each new page

"""
PAGE INFORMATION
================
Page Name: [e.g., "Multi-Vertical Management"]
Current File: [e.g., "app/templates/pages/multi_vertical_management.html"]
New File: [same or new location]
Route: [e.g., "/multi-vertical-management"]
Icon: [e.g., "bi-grid-3x3-gap-fill"]
"""

# STEP 1: BACKUP ORIGINAL
# Command: Copy-Item "app/templates/pages/OLD_FILE.html" "app/templates/archive/OLD_FILE.backup.html"

# STEP 2: CREATE NEW FILE STRUCTURE
NEW_TEMPLATE = '''
{% extends "layouts/sidebar_layout.html" %}

{% block title %}[PAGE_NAME] - POS Console{% endblock %}

{% block page_icon %}<i class="bi bi-[ICON_NAME]"></i>{% endblock %}

{% block page_title %}[PAGE_NAME]{% endblock %}

{% block top_actions %}
  <!-- Add action buttons here -->
  <!-- Example: -->
  <!-- <button class="action-btn" onclick="doSomething()">
    <i class="bi bi-funnel"></i>
    Filters
  </button>
  <button class="action-btn primary" onclick="createNew()">
    <i class="bi bi-plus-circle"></i>
    Create New
  </button> -->
{% endblock %}

{% block content %}
  <!-- PASTE YOUR EXISTING CONTENT HERE -->
  <!-- Remove: <html>, <head>, <body>, custom nav, footer -->
  <!-- Keep: Main content divs, tables, forms, etc. -->
{% endblock %}

{% block page_styles %}
  <style>
    /* PASTE YOUR CUSTOM CSS HERE */
    /* Remove: Reset styles, body styles, nav styles */
    /* Keep: Component-specific styles */
  </style>
{% endblock %}

{% block page_scripts %}
  <script>
    // PASTE YOUR CUSTOM JAVASCRIPT HERE
    // Keep all your existing JS functions
  </script>
{% endblock %}
'''

# STEP 3: EXTRACTION CHECKLIST
"""
FROM ORIGINAL FILE, EXTRACT:
□ Page title text → {% block page_title %}
□ Icon class → {% block page_icon %}
□ Main content HTML → {% block content %}
□ Custom CSS → {% block page_styles %}
□ Custom JavaScript → {% block page_scripts %}
□ Action buttons → {% block top_actions %}

REMOVE FROM EXTRACTION:
□ <!DOCTYPE html>
□ <html>, <head>, <body> tags
□ Navigation menus
□ Footer sections
□ Generic reset CSS
□ Bootstrap includes (already in layout)
"""

# STEP 4: COMMON COMPONENT PATTERNS

STATS_CARDS = '''
<!-- Copy to {% block content %} -->
<div class="stats-row">
  <div class="stat-card">
    <div class="stat-header">
      <span class="stat-title">Stat Title</span>
      <div class="stat-icon icon-blue">
        <i class="bi bi-icon-name"></i>
      </div>
    </div>
    <div class="stat-value">123</div>
    <div class="stat-label">
      <i class="bi bi-arrow-up"></i> Change text
    </div>
  </div>
</div>
'''

CONTENT_CARD = '''
<!-- Copy to {% block content %} -->
<div class="content-card">
  <div class="card-header">
    <h3 class="card-title">Card Title</h3>
    <button class="action-btn">Button Text</button>
  </div>
  <div class="card-body">
    <!-- Your content here -->
  </div>
</div>
'''

REQUIRED_STYLES = '''
/* Copy to {% block page_styles %} if using stats or cards */
<style>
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
</style>
'''

# STEP 5: TESTING CHECKLIST
"""
AFTER CONVERSION, TEST:
□ Page loads without errors
□ All content visible
□ Light theme displays correctly
□ Dark theme displays correctly
□ Navigation highlights current page
□ Action buttons work
□ Custom JavaScript functions
□ Responsive on mobile (F12 > Device toolbar)
□ All links work
□ Forms submit correctly
"""

# STEP 6: UPDATE NAVIGATION (if new page)
"""
Edit: app/templates/partials/_sidebar_nav.html

Add to appropriate section:
<a href="/your-route" class="nav-item" data-page="your-page-name">
  <i class="bi bi-your-icon"></i>
  <span>Your Page Name</span>
</a>
"""

# STEP 7: ROUTE CHECK
"""
Verify route exists in app/main.py:

@app.get("/your-route")
def your_page(request: Request):
    return render("pages/your_file.html", page="your-page-name", cfg=_effective_cfg())

If missing, add it!
"""

# EXAMPLE CONVERSION
"""
BEFORE (multi_vertical_management.html):
─────────────────────────────────────
<!DOCTYPE html>
<html>
<head>
  <title>Multi-Vertical Management</title>
  <style>
    body { background: #f5f7fa; }
    .container { padding: 2rem; }
  </style>
</head>
<body>
  <nav>...</nav>
  <div class="container">
    <h1>Multi-Vertical Management</h1>
    <div class="content">...</div>
  </div>
  <script>
    function loadData() { ... }
  </script>
</body>
</html>

AFTER (using sidebar layout):
─────────────────────────────
{% extends "layouts/sidebar_layout.html" %}

{% block title %}Multi-Vertical Management - POS Console{% endblock %}

{% block page_icon %}<i class="bi bi-grid-3x3-gap-fill"></i>{% endblock %}

{% block page_title %}Multi-Vertical Management{% endblock %}

{% block content %}
  <div class="content">...</div>
{% endblock %}

{% block page_styles %}
  <style>
    .container { padding: 2rem; }
  </style>
{% endblock %}

{% block page_scripts %}
  <script>
    function loadData() { ... }
  </script>
{% endblock %}
"""

# QUICK REFERENCE: ICON NAMES
"""
Common Bootstrap Icons:
- bi-speedometer2 (dashboard)
- bi-people-fill (users)
- bi-gear-fill (settings)
- bi-grid-3x3-gap-fill (grid/management)
- bi-bug-fill (debug)
- bi-tools (tools)
- bi-lightning-charge-fill (automation)
- bi-camera-video-fill (cameras)
- bi-palette-fill (design/UX)
- bi-star-fill (favorites)
- bi-clock-history (history)
- bi-graph-up (analytics)

See more: https://icons.getbootstrap.com/
"""

# TROUBLESHOOTING
"""
Issue: Page shows "Template not found"
Fix: Check file path matches route in main.py

Issue: Styles not applying
Fix: Ensure CSS is in {% block page_styles %}

Issue: Theme toggle not working
Fix: Layout includes this automatically - do nothing

Issue: Navigation not highlighting
Fix: Add data-page="page-name" to nav item in _sidebar_nav.html

Issue: Content looks weird
Fix: Check if you kept wrapper divs from original (may conflict)
"""

print("📋 Conversion Template Ready!")
print("Follow steps 1-7 for each page")
print("Refer to SIDEBAR_LAYOUT_DEPLOYMENT_GUIDE.md for details")
