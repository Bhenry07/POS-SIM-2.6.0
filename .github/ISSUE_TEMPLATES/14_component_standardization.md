---
name: Component Standardization and UI Polish
about: Standardize all UI components and apply final polish to match March Horizon design
title: "[UI] Component Standardization & UI Polish"
labels: ui, march-horizon, polish, medium-priority
assignees: ""
---

## ✨ Issue Description

Standardize all UI components (modals, forms, tables, buttons, cards, tabs, badges) across the application and apply final UI polish to ensure complete consistency with the March Horizon design system.

## 📋 Priority & Effort

- **Priority**: MEDIUM-HIGH 🟡
- **Effort**: 8-10 hours
- **Epic**: March Horizon UI/UX Overhaul (v2.1.0)
- **Sprint**: Sprint 5 (Week 9-10)

## 🎯 Objectives

1. Create reusable component styles that follow March Horizon design system
2. Ensure all components look consistent across all pages
3. Apply final polish and refinements
4. Fix any remaining visual inconsistencies
5. Optimize for both light and dark themes

## ✅ Tasks

### 🎴 Modal Standardization (5 tasks)

- [ ] **Consistent Header Styling**
  - Gradient header background (March Horizon purple-pink or blue)
  - White text on gradient
  - Close button on top right
  - Icon support in header
  - Consistent padding and height
- [ ] **Backdrop Blur Effect**
  - Semi-transparent backdrop (rgba(0, 0, 0, 0.5))
  - Blur effect (backdrop-filter: blur(8px))
  - Smooth fade-in animation
- [ ] **Open/Close Animations**
  - Modal slides in from top with fade (300ms ease-out)
  - Modal slides out to top with fade (200ms ease-in)
  - Backdrop fades in/out
- [ ] **March Horizon Colors**
  - Body background: white (light), #2a2d35 (dark)
  - Text colors per theme
  - Border: subtle shadow instead of border
- [ ] **Dark Theme Support**
  - Proper contrast for readability
  - Adjusted backdrop opacity for dark mode
  - Dark-appropriate colors

### 📝 Form Standardization (5 tasks)

- [ ] **Consistent Label Styling**
  - Font weight: 600 (semibold)
  - Color: #374151 (light), rgba(255,255,255,0.87) (dark)
  - Margin bottom: 0.5rem
  - Required indicator (\*) styling
- [ ] **Input Focus States**
  - Border color changes to cyan (#00AEEF)
  - Box shadow glow effect
  - Smooth transition (200ms)
  - Remove default browser outline
- [ ] **Validation Styling**
  - Success: green border (#10b981) with checkmark icon
  - Error: red border (#ef4444) with X icon
  - Error message below input in red
  - Success message in green
- [ ] **Error Message Display**
  - Small font size (0.875rem)
  - Red color (#ef4444)
  - Margin top: 0.25rem
  - Icon before text
- [ ] **Success Indicators**
  - Green checkmark icon
  - Green border flash
  - Success toast notification
  - Fade out after 2 seconds

### 📊 Table Standardization (5 tasks)

- [ ] **Hover States**
  - Row background changes on hover
  - Light mode: #f9fafb
  - Dark mode: rgba(255, 255, 255, 0.05)
  - Smooth transition (150ms)
- [ ] **Sortable Headers**
  - Cursor: pointer
  - Hover: background color change
  - Sort arrow icon (up/down)
  - Active column highlighted
- [ ] **Row Selection Styling**
  - Checkbox in first column
  - Selected row background: rgba(0, 174, 239, 0.1)
  - Select all checkbox in header
  - Row count indicator
- [ ] **Action Button Consistency**
  - Icon buttons (edit, delete, view)
  - Consistent size and spacing
  - Hover effects
  - Tooltips on hover
- [ ] **Pagination Styling**
  - March Horizon button styles
  - Active page highlighted
  - Disabled state for first/last
  - Page size selector

### 🔘 Button Standardization (5 tasks)

- [ ] **Variant Styles**
  - **Primary**: Gradient purple-pink background, white text
  - **Secondary**: Blue background (#3b82f6), white text
  - **Success**: Green background (#10b981), white text
  - **Danger**: Red background (#ef4444), white text
  - **Warning**: Amber background (#f59e0b), white text
  - **Info**: Cyan background (#00AEEF), white text
- [ ] **Hover and Active States**
  - Hover: Lighten background 10%
  - Active: Darken background 10%
  - Smooth transition (200ms)
  - Slight lift effect (transform: translateY(-1px))
- [ ] **Loading States**
  - Spinner icon inside button
  - Text changes to "Loading..."
  - Disabled state while loading
  - Cursor: not-allowed
- [ ] **Icon Buttons**
  - Square shape (40x40px)
  - Icon centered
  - No text
  - Tooltip on hover
  - Proper spacing in button groups
- [ ] **Button Groups**
  - No gap between buttons
  - Border radius only on first and last
  - Shared border
  - Proper focus states

### 🎴 Card Standardization (4 tasks)

- [ ] **Consistent Shadow/Border**
  - Light mode: box-shadow (0 1px 3px rgba(0,0,0,0.12))
  - Dark mode: border (1px solid rgba(255,255,255,0.1))
  - Border radius: 0.75rem
  - Background: white (light), #2a2d35 (dark)
- [ ] **Hover Lift Effect**
  - Transform: translateY(-4px)
  - Shadow increases (0 4px 12px rgba(0,0,0,0.15))
  - Transition: 300ms ease
  - Smooth and subtle
- [ ] **Header Gradient (Optional)**
  - Gradient background for card headers
  - Matches March Horizon palette
  - White text on gradient
  - Padding: 1rem 1.5rem
- [ ] **Dark Theme Support**
  - Appropriate background color
  - Border instead of shadow
  - Text contrast adjustment
  - Gradient adjusts for dark mode

### 📑 Tab Standardization (4 tasks)

- [ ] **Active State Styling**
  - Bottom border (3px solid cyan)
  - Text color: cyan (#00AEEF)
  - Background: subtle highlight
  - Font weight: 600
- [ ] **Hover Effects**
  - Background color change
  - Smooth transition
  - Cursor: pointer
  - Not for active tab
- [ ] **Icon Support**
  - Icon before text
  - Proper spacing (0.5rem)
  - Icon size: 1rem
  - Icon color matches text
- [ ] **Badge Support**
  - Small badge/counter next to text
  - Circular shape
  - Background color (red for alerts, gray for counts)
  - Font size: 0.75rem

### 🏷️ Badge/Tag Standardization (4 tasks)

- [ ] **Color Variants**
  - Status: green (success), red (error), yellow (warning), blue (info)
  - Profile: match profile colors
  - Custom: support any March Horizon color
  - Proper text contrast
- [ ] **Size Variants**
  - Small: 0.75rem text, 0.25rem padding
  - Medium: 0.875rem text, 0.5rem padding
  - Large: 1rem text, 0.75rem padding
- [ ] **Removable Tags**
  - X button on right
  - Hover effect on X
  - Smooth removal animation
  - Callback function on remove
- [ ] **Icon Badges**
  - Support icon before text
  - Proper alignment
  - Icon size scales with badge size
  - Optional icon-only badges

---

### Final UI Polish Tasks

- [ ] **Audit All Pages**
  - Check each page for inconsistencies
  - Note any components that don't match standard
  - Create checklist of fixes needed
- [ ] **Fix Spacing Inconsistencies**
  - Ensure consistent padding/margins
  - Use design system spacing scale
  - Check alignment across components
- [ ] **Fix Typography Inconsistencies**
  - Ensure font sizes match design system
  - Check font weights
  - Verify line heights
  - Check heading hierarchy
- [ ] **Fix Color Inconsistencies**
  - Ensure all colors are from March Horizon palette
  - Check color usage matches guidelines
  - Verify sufficient contrast (WCAG AA)
- [ ] **Animation Consistency**
  - All transitions use same duration (300ms)
  - All easing functions consistent
  - No jarring animations
  - Smooth and subtle
- [ ] **Dark Theme Audit**
  - Check every page in dark mode
  - Verify readability
  - Ensure proper contrast
  - Fix any dark mode issues
- [ ] **Responsive Design Audit**
  - Test on mobile (375px, 414px)
  - Test on tablet (768px, 1024px)
  - Test on desktop (1920px, 2560px)
  - Fix any layout issues
- [ ] **Cross-Browser Testing**
  - Test on Chrome
  - Test on Firefox
  - Test on Edge
  - Test on Safari (if available)
  - Fix browser-specific issues

## 📦 Deliverables

- [ ] Reusable component CSS classes created
- [ ] All modals standardized
- [ ] All forms standardized
- [ ] All tables standardized
- [ ] All buttons standardized
- [ ] All cards standardized
- [ ] All tabs standardized
- [ ] All badges standardized
- [ ] Final polish complete
- [ ] No visual inconsistencies remain

## ✨ Acceptance Criteria

- [ ] All components look consistent across all pages
- [ ] Components follow March Horizon design system
- [ ] Dark theme works perfectly on all components
- [ ] All animations are smooth and consistent
- [ ] No spacing or typography inconsistencies
- [ ] All colors are from March Horizon palette
- [ ] Components are responsive on all screen sizes
- [ ] Cross-browser compatibility verified
- [ ] Accessibility standards met (WCAG AA)

## 💻 Technical Implementation

### Create Component CSS File

Create `/app/static/css/march_horizon_components.css` with all standardized component styles.

### Component Class Naming Convention

Use BEM (Block Element Modifier) naming:

- `.mh-modal` (March Horizon modal)
- `.mh-btn-primary` (March Horizon primary button)
- `.mh-card` (March Horizon card)
- etc.

### CSS Variables

Use CSS variables for theming:

```css
:root {
  --mh-primary: #667eea;
  --mh-primary-hover: #764ba2;
  --mh-secondary: #3b82f6;
  --mh-success: #10b981;
  --mh-danger: #ef4444;
  --mh-warning: #f59e0b;
  --mh-info: #00aeef;

  --mh-card-bg: #ffffff;
  --mh-card-shadow: 0 1px 3px rgba(0, 0, 0, 0.12);
  --mh-text: #111827;

  --mh-transition: 300ms ease;
}

body.dark-theme {
  --mh-card-bg: #2a2d35;
  --mh-card-shadow: none;
  --mh-card-border: 1px solid rgba(255, 255, 255, 0.1);
  --mh-text: rgba(255, 255, 255, 0.87);
}
```

## 🔗 Dependencies

- Depends on: Design System Cut Sheet (#1)
- Depends on: All page conversions (#13)

## 📝 Notes

- This should be one of the last tasks before release
- Take screenshots before and after for documentation
- Create a component showcase page (optional) to demonstrate all components
- Consider creating Storybook or style guide (future enhancement)

## 🔗 Related Issues

- Epic: #[March Horizon UI/UX Overhaul]
- Part of: UI Polish phase
- Related: All other UI issues

---

**Files to Create/Modify**:

- `/app/static/css/march_horizon_components.css` (new)
- All template files (apply standardized classes)
- **Branch**: `feature/ui-polish`
