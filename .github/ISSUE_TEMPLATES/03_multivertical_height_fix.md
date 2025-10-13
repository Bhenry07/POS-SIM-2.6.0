---
name: Fix Multi-Vertical Management Full Height Layout
about: Fix layout so inner UI fills full height without extra bottom space
title: "[BUG] Multi-Vertical Management - Full Height Layout Fix"
labels: bug, ui, march-horizon, high-priority
assignees: ""
---

## 🐛 Issue Description

The Multi-Vertical Management page's inner UI section doesn't fill the full height upon load, leaving unnecessary bottom space. The vertical list sidebar and details panel should extend to the full available height.

## 📋 Priority & Effort

- **Priority**: HIGH 🔴
- **Effort**: 2-3 hours
- **Epic**: March Horizon UI/UX Overhaul (v2.1.0)
- **Sprint**: Sprint 1 (Week 1-2)

## 🎯 Current Problem

As shown in the provided screenshot:

1. Content area has unnecessary bottom white space
2. Vertical list sidebar doesn't extend to full height
3. Details panel cuts off too soon
4. Layout doesn't properly calculate and use available viewport height

## ✅ Tasks

### CSS Fixes

- [ ] Calculate proper height for split-view container
- [ ] Set verticals-sidebar to fill 100% height
- [ ] Set vertical-details-panel to fill 100% height
- [ ] Add proper overflow-y handling for scrolling
- [ ] Set min-height to prevent collapse on small screens
- [ ] Ensure stats cards don't affect height calculation

### Layout Structure

- [ ] Review HTML structure for height inheritance
- [ ] Ensure parent containers have proper height
- [ ] Fix flexbox/grid layout if needed
- [ ] Test with different content amounts

### Responsive Testing

- [ ] Test on 1080p (1920x1080)
- [ ] Test on 1440p (2560x1440)
- [ ] Test on 4K (3840x2160)
- [ ] Test on laptop screens (1366x768, 1920x1080)
- [ ] Test with browser zoom at 80%, 100%, 125%

### Browser Testing

- [ ] Test on Chrome
- [ ] Test on Firefox
- [ ] Test on Edge
- [ ] Document any browser-specific issues

## 💻 Implementation Details

### Proposed CSS Solution

```css
/* Add to multi-vertical-management.html page_styles */
.split-view-container {
  height: calc(
    100vh - var(--header-height) - var(--stats-height) - var(--padding)
  );
  min-height: 600px;
  display: flex;
  flex-direction: row;
}

.verticals-sidebar {
  height: 100%;
  overflow-y: auto;
  flex-shrink: 0;
}

.vertical-details-panel {
  height: 100%;
  overflow-y: auto;
  flex-grow: 1;
}
```

### Variables to Define

- `--header-height`: Height of the top navigation/header
- `--stats-height`: Height of the stats cards section
- `--padding`: Any additional padding/margins

## 📦 Deliverables

- [ ] Updated CSS in `multi_vertical_management.html`
- [ ] Layout fills full height on all screen sizes
- [ ] Both sidebar and details panel scroll independently if content overflows
- [ ] No unwanted white space at bottom

## ✨ Acceptance Criteria

- [ ] Content area fills 100% of available height
- [ ] Vertical list sidebar extends to bottom of viewport
- [ ] Details panel extends to bottom of viewport
- [ ] Both panels scroll independently when content overflows
- [ ] No white space at bottom of page
- [ ] Looks correct on 1080p, 1440p, and 4K screens
- [ ] Works in all major browsers (Chrome, Firefox, Edge)
- [ ] Responsive behavior is smooth (no jumps or flickers)

## 🔍 Testing Steps

1. Open Multi-Vertical Management page
2. Verify no white space at bottom on initial load
3. Add/remove verticals and check layout stays full height
4. Resize browser window and verify layout adapts
5. Test with 2-3 verticals vs 10+ verticals
6. Test with empty state (no verticals)
7. Test with one vertical selected vs none selected

## 🔗 Dependencies

- Related: #2 (Custom Scrollbar - should work well together)

## 📝 Notes

Consider using CSS Grid or Flexbox with proper height calculations. The layout should handle:

- Variable header heights
- Variable stats card heights
- Dynamic content in both sidebar and details panel
- Smooth transitions between states

## 🔗 Related Issues

- Epic: #[March Horizon UI/UX Overhaul]
- Related: #2 (Custom Scrollbar)

---

**File to Modify**: `/app/templates/multi_vertical_management.html`  
**Branch**: `fix/multivertical-full-height`
