---
name: Implement Custom March Horizon Scrollbar
about: Replace default browser scrollbar with themed custom scrollbar
title: "[UI] Implement Custom March Horizon Scrollbar"
labels: ui, enhancement, march-horizon, high-priority
assignees: ""
---

## 🎨 Issue Description

Implement custom scrollbar styling across the entire application to match the March Horizon design theme, replacing the default browser scrollbar.

## 📋 Priority & Effort

- **Priority**: MEDIUM-HIGH 🟡
- **Effort**: 2-3 hours
- **Epic**: March Horizon UI/UX Overhaul (v2.1.0)
- **Sprint**: Sprint 1 (Week 1-2)

## 🎯 Objectives

Create a custom scrollbar that:

- Matches March Horizon purple-pink gradient theme
- Works in both light and dark modes
- Is cross-browser compatible
- Provides smooth scrolling behavior
- Applies to all pages and scrollable containers

## ✅ Tasks

### CSS Implementation

- [ ] Create scrollbar CSS file (`/app/static/css/march_horizon_scrollbar.css`)
- [ ] Define WebKit scrollbar styles (Chrome, Safari, Edge)
- [ ] Define Firefox scrollbar styles
- [ ] Implement light theme scrollbar
- [ ] Implement dark theme scrollbar
- [ ] Add hover effects
- [ ] Test smooth scrolling behavior

### Integration

- [ ] Include scrollbar CSS in `sidebar_layout.html`
- [ ] Apply to all modal scrollbars
- [ ] Apply to all table scrollbars
- [ ] Apply to sidebar scrollbars
- [ ] Test on all existing pages

### Cross-Browser Testing

- [ ] Test on Chrome/Edge (WebKit)
- [ ] Test on Firefox
- [ ] Test on Safari (if available)
- [ ] Document any browser-specific fallbacks needed

## 💻 Implementation Details

### Scrollbar Specifications

**Width/Height**: 8px

**Track Colors**:

- Light mode: `#f3f4f6`
- Dark mode: `#1f2937`

**Thumb Colors**:

- Normal: `linear-gradient(135deg, #667eea, #764ba2)`
- Hover: `linear-gradient(135deg, #764ba2, #f093fb)`

**Border Radius**: 10px

### CSS Structure

```css
/* WebKit browsers (Chrome, Safari, Edge) */
::-webkit-scrollbar {
}
::-webkit-scrollbar-track {
}
::-webkit-scrollbar-thumb {
}
::-webkit-scrollbar-thumb:hover {
}

/* Dark theme overrides */
body.dark-theme ::-webkit-scrollbar-track {
}
body.dark-theme ::-webkit-scrollbar-thumb {
}

/* Firefox */
* {
  scrollbar-width: thin;
  scrollbar-color: [thumb] [track];
}
body.dark-theme * {
  scrollbar-color: [thumb-dark] [track-dark];
}
```

## 📦 Deliverables

- [ ] `/app/static/css/march_horizon_scrollbar.css` file created
- [ ] Scrollbar integrated into base layout template
- [ ] Works in light and dark modes
- [ ] Tested on multiple browsers

## ✨ Acceptance Criteria

- [ ] Scrollbar appears on all pages with March Horizon styling
- [ ] Gradient colors match design system
- [ ] Dark theme has appropriate contrast
- [ ] Hover effect works smoothly
- [ ] No layout shifts when scrollbar appears/disappears
- [ ] Works on Chrome, Firefox, and Edge
- [ ] Applies to modals, tables, and all scrollable content

## 🔗 Dependencies

- Depends on: Design System Cut Sheet (#1)

## 📝 Notes

- WebKit browsers have full customization support
- Firefox has limited scrollbar customization (only width and colors)
- Consider progressive enhancement approach for unsupported browsers

## 🔗 Related Issues

- Epic: #[March Horizon UI/UX Overhaul]
- Related: #3 (Multi-Vertical Full Height Fix)

---

**Files to Create/Modify**:

- `/app/static/css/march_horizon_scrollbar.css` (new)
- `/app/templates/sidebar_layout.html` (modify to include CSS)
- **Branch**: `feature/custom-scrollbar`
