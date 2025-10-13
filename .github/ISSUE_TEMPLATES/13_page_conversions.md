---
name: Convert Remaining Pages to March Horizon Layout
about: Update User Management, Profile Management, Automation Workflows, and RTSP Streams pages
title: "[UI] Convert Pages to March Horizon Layout"
labels: ui, march-horizon, high-priority, page-conversion
assignees: ""
---

## 🖼️ Issue Description

Convert 4 remaining pages to the March Horizon sidebar layout with updated styling, ensuring consistency across the entire application.

## 📋 Priority & Effort

- **Priority**: HIGH 🔴
- **Effort**: 16-20 hours (4-5 hours per page)
- **Epic**: March Horizon UI/UX Overhaul (v2.1.0)
- **Sprint**: Sprint 1 (Week 1-2) and Sprint 5 (Week 9-10)

## 🎯 Objectives

Update all remaining pages to use the March Horizon sidebar layout, applying consistent styling, colors, components, and ensuring dark theme support.

## ✅ Tasks

### Page 1: User Management (`/users`)

#### Conversion Tasks

- [ ] Extend `sidebar_layout.html` base template
- [ ] Set page icon (👥 Users icon)
- [ ] Set page title ("User Management")
- [ ] Add top actions (Add User button)
- [ ] Update user table styling
  - Apply March Horizon table styles
  - Add hover effects
  - Color-coded status badges
- [ ] Update user form/modal styling
  - Match March Horizon modal design
  - Apply input field styles
  - Update button styles
- [ ] Update delete confirmation modal
- [ ] Add search and filter bar with March Horizon styling
- [ ] Ensure dark theme support
- [ ] Test responsiveness

#### Specific Elements

- [ ] User table with sortable columns
- [ ] Status badges (Active/Inactive/Locked)
- [ ] Action buttons (Edit, Delete)
- [ ] Add/Edit user modal
- [ ] Profile selector dropdown
- [ ] Password strength indicator
- [ ] Search bar
- [ ] Pagination controls

---

### Page 2: Profile Management (`/profiles`)

#### Conversion Tasks

- [ ] Extend `sidebar_layout.html` base template
- [ ] Set page icon (🔐 Shield/Key icon)
- [ ] Set page title ("Profile Management")
- [ ] Add top actions (Add Profile button)
- [ ] Update profile list styling
  - Card-based or table layout
  - March Horizon card styles
  - Hover effects
- [ ] Update profile details panel
  - Permissions list with checkboxes
  - Grouped by category
  - March Horizon styling
- [ ] Update profile form/modal styling
- [ ] Update delete confirmation modal
- [ ] Ensure dark theme support
- [ ] Test responsiveness

#### Specific Elements

- [ ] Profile cards or table
- [ ] Permission checklist (28 permissions)
- [ ] Permission categories/grouping
- [ ] Add/Edit profile modal
- [ ] Users count per profile
- [ ] Delete confirmation with user reassignment
- [ ] Search/filter functionality

---

### Page 3: Automation Workflows (`/automation`)

#### Conversion Tasks

- [ ] Extend `sidebar_layout.html` base template
- [ ] Set page icon (🤖 Automation icon)
- [ ] Set page title ("Automation Workflows")
- [ ] Add top actions (Create Workflow button)
- [ ] Update workflow list styling
  - Table or card layout
  - March Horizon styles
  - Status indicators
- [ ] Update workflow editor styling
  - Form inputs
  - Trigger/action builders
  - Condition editors
- [ ] Update workflow execution log styling
- [ ] Ensure dark theme support
- [ ] Test responsiveness

#### Specific Elements

- [ ] Workflow list with status (enabled/disabled)
- [ ] Workflow name, description, trigger type
- [ ] Last run timestamp and status
- [ ] Enable/disable toggle
- [ ] Edit/Delete/Run buttons
- [ ] Workflow editor (if exists)
- [ ] Execution history table
- [ ] Search and filter bar

#### Note

If this page doesn't exist yet, create placeholder structure following March Horizon layout for future implementation.

---

### Page 4: RTSP Streams (`/streams` or `/rtsp`)

#### Conversion Tasks

- [ ] Extend `sidebar_layout.html` base template
- [ ] Set page icon (📹 Camera/Video icon)
- [ ] Set page title ("RTSP Streams")
- [ ] Add top actions (Start All, Stop All buttons)
- [ ] Update stream list styling
  - Grid or table layout
  - March Horizon card/table styles
  - Status indicators (green/yellow/red)
- [ ] Update stream details panel
  - Stream info card
  - Stats display
  - Control buttons
- [ ] Add video preview (if not present)
- [ ] Update stream controls styling
- [ ] Ensure dark theme support
- [ ] Test responsiveness

#### Specific Elements

- [ ] Stream list with thumbnails (optional)
- [ ] Status indicators (active/inactive/error)
- [ ] Stream info (ID, URL, terminal, vertical)
- [ ] FPS and bandwidth display
- [ ] Start/Stop stream buttons
- [ ] Restart stream button
- [ ] View stream button (video player)
- [ ] Filter by vertical/terminal
- [ ] Search functionality

---

### Common Conversion Requirements (All Pages)

#### Layout Structure

- [ ] Extend `{% extends "sidebar_layout.html" %}`
- [ ] Define `{% block page_icon %}` with appropriate icon
- [ ] Define `{% block page_title %}` with page name
- [ ] Define `{% block top_actions %}` with action buttons
- [ ] Define `{% block content %}` with page content
- [ ] Define `{% block page_styles %}` for page-specific CSS
- [ ] Define `{% block page_scripts %}` for page-specific JS

#### Styling Requirements

- [ ] Use March Horizon color palette
- [ ] White/light cards with subtle shadows in light mode
- [ ] Dark cards with appropriate contrast in dark mode
- [ ] Apply glassmorphism effects where appropriate
- [ ] Smooth transitions on hover states (300ms ease)
- [ ] Consistent button styles (primary, secondary, danger)
- [ ] Consistent form input styles
- [ ] Consistent table/card styles
- [ ] Consistent modal styles
- [ ] Proper spacing (use design system spacing scale)

#### Dark Theme Support

- [ ] Test in dark mode
- [ ] Adjust text colors for readability
- [ ] Adjust background colors
- [ ] Adjust border colors
- [ ] Ensure sufficient contrast (WCAG AA)

#### Responsive Design

- [ ] Test on desktop (1920x1080+)
- [ ] Test on laptop (1366x768, 1440x900)
- [ ] Test on tablet (768px - 1024px)
- [ ] Test on mobile (< 768px)
- [ ] Adjust layouts for smaller screens
- [ ] Ensure touch-friendly targets (44x44px minimum)

#### Component Consistency

- [ ] Buttons match design system
- [ ] Forms match design system
- [ ] Tables match design system
- [ ] Cards match design system
- [ ] Modals match design system
- [ ] Badges match design system
- [ ] Icons from consistent icon set

## 📦 Deliverables

- [ ] User Management page converted to March Horizon layout
- [ ] Profile Management page converted to March Horizon layout
- [ ] Automation Workflows page converted to March Horizon layout
- [ ] RTSP Streams page converted to March Horizon layout
- [ ] All pages styled consistently
- [ ] Dark theme works on all pages
- [ ] All pages are responsive

## ✨ Acceptance Criteria

### Per Page

- [ ] Page extends sidebar_layout.html correctly
- [ ] Page icon and title are set
- [ ] Top actions bar is present and functional
- [ ] Content is properly styled with March Horizon theme
- [ ] All interactive elements work correctly
- [ ] Dark theme is fully supported
- [ ] Page is responsive on all screen sizes
- [ ] No console errors
- [ ] No visual glitches or inconsistencies

### Overall

- [ ] All 4 pages look consistent with each other
- [ ] All pages match existing converted pages (Debug Console, Multi-Vertical Management, etc.)
- [ ] Design system is followed consistently
- [ ] Cross-browser compatibility (Chrome, Firefox, Edge)

## 💻 Technical Implementation

### Template Structure Example

```html
{% extends "sidebar_layout.html" %} {% block page_icon %}
<i class="fas fa-users"></i>
{% endblock %} {% block page_title %} User Management {% endblock %} {% block
top_actions %}
<button class="btn btn-primary" onclick="openAddUserModal()">
  <i class="fas fa-plus"></i> Add User
</button>
{% endblock %} {% block content %}
<!-- Page content here -->
{% endblock %} {% block page_styles %}
<style>
  /* Page-specific styles */
</style>
{% endblock %} {% block page_scripts %}
<script>
  // Page-specific JavaScript
</script>
{% endblock %}
```

## 🔗 Dependencies

- Depends on: Design System Cut Sheet (#1)
- Depends on: sidebar_layout.html template (already exists)

## 📝 Notes

- Follow examples from already converted pages:
  - Debug Console (`debug.html`)
  - Multi-Vertical Management (`multi_vertical_management.html`)
  - Settings (`settings.html`)
- Maintain existing functionality while updating design
- Don't break existing JavaScript or API integrations
- Take before/after screenshots for documentation

## 🔗 Related Issues

- Epic: #[March Horizon UI/UX Overhaul]
- Part of: Page Conversions to March Horizon Layout
- Depends on: #1 (Design System Cut Sheet)

---

**Files to Modify**:

- `/app/templates/user_management.html`
- `/app/templates/profile_management.html`
- `/app/templates/automation_workflows.html` (or create if doesn't exist)
- `/app/templates/rtsp_streams.html` (or similar)
- **Branch**: `feature/page-conversions-batch-2`
