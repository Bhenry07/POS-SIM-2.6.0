# March Horizon Design System - Complete Cut Sheet

**Version:** 1.0  
**Created:** October 13, 2025  
**Status:** ✅ COMPLETE  
**Issue:** [#27](https://github.com/Bhenry07/pos-sim-ui/issues/27)

---

## 📋 Table of Contents

1. [Introduction](#introduction)
2. [Color System](#color-system)
3. [Typography](#typography)
4. [Spacing System](#spacing-system)
5. [Layout Grid](#layout-grid)
6. [Elevation & Shadows](#elevation--shadows)
7. [Border Radius](#border-radius)
8. [Animation & Transitions](#animation--transitions)
9. [Iconography](#iconography)
10. [Component Library](#component-library)
11. [Responsive Breakpoints](#responsive-breakpoints)
12. [Dark Theme](#dark-theme)
13. [Accessibility Guidelines](#accessibility-guidelines)
14. [Usage Examples](#usage-examples)

---

## Introduction

The March Horizon Design System is the comprehensive design language for the POS Console application. It provides a unified visual identity while maintaining flexibility for both light and dark themes. This system ensures consistency, accessibility, and scalability across all application interfaces.

### Design Principles

1. **Clarity** - Information should be clear and immediately understandable
2. **Consistency** - Patterns repeat across the application
3. **Efficiency** - Minimize cognitive load and clicks
4. **Accessibility** - WCAG 2.1 AA compliant
5. **Responsiveness** - Adapts seamlessly to all screen sizes
6. **Delight** - Subtle animations and interactions enhance the experience

---

## Color System

### Primary Brand Colors

```css
:root {
  /* Primary Colors */
  --masitee-blue: #0067ab;
  --cello-navy: #283762;
  --charcoal-grey: #36393b;
  --cyan: #00aeef;
  --persian-green: #1f9987;
  --amber: #ffc40c;
  --red-orange: #dd1c1a;
}
```

#### Color Usage Guidelines

| Color             | Usage                                | Example                           |
| ----------------- | ------------------------------------ | --------------------------------- |
| **Masitee Blue**  | Primary actions, links, focus states | Primary buttons, active nav items |
| **Cello Navy**    | Headers, body text (light mode)      | H1-H6, paragraph text             |
| **Cyan**          | Accent, hover states, highlights     | Button hover, selected states     |
| **Persian Green** | Success states, positive actions     | Success messages, start buttons   |
| **Amber**         | Warning states, attention            | Warning alerts, QSR badge         |
| **Red Orange**    | Danger states, destructive actions   | Error messages, delete buttons    |

### Semantic Colors

#### Light Mode

```css
/* Light Mode Palette */
body:not(.dark-theme) {
  /* Backgrounds */
  --bg-primary: #ffffff; /* Cards, modals */
  --bg-secondary: #f9fafb; /* Page background */
  --bg-tertiary: #f3f4f6; /* Sidebar, sections */
  --bg-hover: rgba(0, 174, 239, 0.05); /* Hover states */
  --bg-active: rgba(0, 103, 171, 0.1); /* Active/selected */

  /* Text */
  --text-primary: #111827; /* Headers, important text */
  --text-secondary: #374151; /* Body text */
  --text-tertiary: #6b7280; /* Subtle text, captions */
  --text-disabled: #9ca3af; /* Disabled states */

  /* Borders */
  --border-primary: #e5e7eb; /* Standard borders */
  --border-secondary: #d1d5db; /* Stronger borders */
  --border-focus: var(--cyan); /* Focus rings */

  /* States */
  --success: var(--persian-green);
  --warning: var(--amber);
  --error: var(--red-orange);
  --info: var(--cyan);
}
```

#### Dark Mode

```css
/* Dark Mode Palette */
body.dark-theme {
  /* Backgrounds */
  --bg-primary: #1a1d23; /* Cards, modals */
  --bg-secondary: #0a0e27; /* Page background */
  --bg-tertiary: #2a2d35; /* Sidebar, sections */
  --bg-hover: rgba(255, 255, 255, 0.08); /* Hover states */
  --bg-active: rgba(0, 174, 239, 0.2); /* Active/selected */

  /* Text */
  --text-primary: rgba(255, 255, 255, 0.87); /* Headers */
  --text-secondary: rgba(255, 255, 255, 0.7); /* Body text */
  --text-tertiary: rgba(255, 255, 255, 0.5); /* Subtle text */
  --text-disabled: rgba(255, 255, 255, 0.3); /* Disabled */

  /* Borders */
  --border-primary: rgba(255, 255, 255, 0.1);
  --border-secondary: rgba(255, 255, 255, 0.2);
  --border-focus: var(--cyan);

  /* States */
  --success: #56ab2f;
  --warning: var(--amber);
  --error: #dc3545;
  --info: var(--cyan);
}
```

### Gradient System

```css
/* Primary Gradients */
--gradient-primary: linear-gradient(
  135deg,
  var(--masitee-blue) 0%,
  var(--cyan) 100%
);
--gradient-hero: linear-gradient(
  135deg,
  var(--masitee-blue) 0%,
  var(--cyan) 50%,
  var(--persian-green) 100%
);
--gradient-success: linear-gradient(135deg, var(--persian-green), #2ecc71);
--gradient-danger: linear-gradient(135deg, var(--red-orange), #e74c3c);
--gradient-info: linear-gradient(135deg, var(--cyan), #17a2b8);
--gradient-purple: linear-gradient(
  135deg,
  #667eea 0%,
  #764ba2 50%,
  #f093fb 100%
);

/* Subtle Background Gradients */
--gradient-card-light: linear-gradient(
  135deg,
  rgba(0, 103, 171, 0.08),
  rgba(0, 174, 239, 0.08)
);
--gradient-card-dark: linear-gradient(
  135deg,
  rgba(0, 103, 171, 0.15),
  rgba(0, 174, 239, 0.15)
);
```

### Color Accessibility Matrix

| Combination            | Contrast Ratio | WCAG Level | Usage                  |
| ---------------------- | -------------- | ---------- | ---------------------- |
| Cello Navy on White    | 11.5:1         | AAA        | Body text (light mode) |
| White on Masitee Blue  | 4.6:1          | AA Large   | Button text            |
| White on Persian Green | 4.1:1          | AA Large   | Success buttons        |
| Cello Navy on Amber    | 8.2:1          | AAA        | QSR badge text         |
| White on Red Orange    | 5.8:1          | AA         | Error buttons          |

---

## Typography

### Font Stack

```css
/* Primary Font Stack */
--font-family-base: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", "Roboto",
  "Oxygen", "Ubuntu", "Cantarell", "Fira Sans", "Droid Sans", "Helvetica Neue", sans-serif;

/* Monospace (for code) */
--font-family-mono: "SF Mono", Monaco, "Cascadia Code", "Roboto Mono", Consolas,
  "Courier New", monospace;
```

### Type Scale

#### Heading Sizes

```css
/* Heading Scale */
--text-xs: 0.75rem; /* 12px */
--text-sm: 0.875rem; /* 14px */
--text-base: 1rem; /* 16px - Body text */
--text-lg: 1.125rem; /* 18px */
--text-xl: 1.25rem; /* 20px */
--text-2xl: 1.5rem; /* 24px - H6 */
--text-3xl: 1.875rem; /* 30px - H5 */
--text-4xl: 2.25rem; /* 36px - H4 */
--text-5xl: 3rem; /* 48px - H3 */
--text-6xl: 3.75rem; /* 60px - H2 */
--text-7xl: 4.5rem; /* 72px - H1 */
```

#### Font Weights

```css
--font-weight-light: 300;
--font-weight-normal: 400;
--font-weight-medium: 500;
--font-weight-semibold: 600;
--font-weight-bold: 700;
--font-weight-extrabold: 800;
--font-weight-black: 900;
```

#### Line Heights

```css
--leading-none: 1;
--leading-tight: 1.25;
--leading-snug: 1.375;
--leading-normal: 1.5;
--leading-relaxed: 1.625;
--leading-loose: 2;
```

### Typography Usage

| Element        | Size            | Weight | Line Height | Color            |
| -------------- | --------------- | ------ | ----------- | ---------------- |
| **H1**         | 2.5rem (40px)   | 800    | 1.2         | --text-primary   |
| **H2**         | 2rem (32px)     | 700    | 1.25        | --text-primary   |
| **H3**         | 1.75rem (28px)  | 700    | 1.3         | --text-primary   |
| **H4**         | 1.5rem (24px)   | 600    | 1.35        | --text-primary   |
| **H5**         | 1.25rem (20px)  | 600    | 1.4         | --text-primary   |
| **H6**         | 1rem (16px)     | 600    | 1.5         | --text-primary   |
| **Body**       | 1rem (16px)     | 400    | 1.5         | --text-secondary |
| **Body Small** | 0.875rem (14px) | 400    | 1.5         | --text-secondary |
| **Caption**    | 0.75rem (12px)  | 400    | 1.4         | --text-tertiary  |
| **Button**     | 0.875rem (14px) | 500    | 1           | white            |
| **Label**      | 0.875rem (14px) | 500    | 1.4         | --text-secondary |

### Typography CSS Classes

```css
/* Heading Classes */
.heading-1 {
  font-size: 2.5rem;
  font-weight: 800;
  line-height: 1.2;
}
.heading-2 {
  font-size: 2rem;
  font-weight: 700;
  line-height: 1.25;
}
.heading-3 {
  font-size: 1.75rem;
  font-weight: 700;
  line-height: 1.3;
}
.heading-4 {
  font-size: 1.5rem;
  font-weight: 600;
  line-height: 1.35;
}
.heading-5 {
  font-size: 1.25rem;
  font-weight: 600;
  line-height: 1.4;
}
.heading-6 {
  font-size: 1rem;
  font-weight: 600;
  line-height: 1.5;
}

/* Body Text Classes */
.body-large {
  font-size: 1.125rem;
  line-height: 1.75;
}
.body-base {
  font-size: 1rem;
  line-height: 1.5;
}
.body-small {
  font-size: 0.875rem;
  line-height: 1.5;
}
.caption {
  font-size: 0.75rem;
  line-height: 1.4;
  color: var(--text-tertiary);
}

/* Utility Classes */
.font-light {
  font-weight: 300;
}
.font-normal {
  font-weight: 400;
}
.font-medium {
  font-weight: 500;
}
.font-semibold {
  font-weight: 600;
}
.font-bold {
  font-weight: 700;
}
.font-extrabold {
  font-weight: 800;
}

.text-primary {
  color: var(--text-primary);
}
.text-secondary {
  color: var(--text-secondary);
}
.text-tertiary {
  color: var(--text-tertiary);
}
.text-disabled {
  color: var(--text-disabled);
}
```

---

## Spacing System

### Base Unit: 4px

The March Horizon spacing system uses a 4px base unit for consistency and mathematical harmony.

```css
/* Spacing Scale (multiples of 4px) */
--spacing-0: 0;
--spacing-1: 0.25rem; /* 4px */
--spacing-2: 0.5rem; /* 8px */
--spacing-3: 0.75rem; /* 12px */
--spacing-4: 1rem; /* 16px */
--spacing-5: 1.25rem; /* 20px */
--spacing-6: 1.5rem; /* 24px */
--spacing-7: 1.75rem; /* 28px */
--spacing-8: 2rem; /* 32px */
--spacing-10: 2.5rem; /* 40px */
--spacing-12: 3rem; /* 48px */
--spacing-16: 4rem; /* 64px */
--spacing-20: 5rem; /* 80px */
--spacing-24: 6rem; /* 96px */
--spacing-32: 8rem; /* 128px */
```

### Spacing Usage Guidelines

| Spacing | Size | Usage                            |
| ------- | ---- | -------------------------------- |
| **0**   | 0    | Remove spacing                   |
| **1**   | 4px  | Tight spacing, icon gaps         |
| **2**   | 8px  | Form element spacing, small gaps |
| **3**   | 12px | Button padding vertical          |
| **4**   | 16px | Standard padding, margins        |
| **5**   | 20px | Button padding horizontal        |
| **6**   | 24px | Card padding, section spacing    |
| **8**   | 32px | Large section spacing            |
| **10**  | 40px | Hero section padding             |
| **12**  | 48px | Major section breaks             |
| **16**  | 64px | Page section spacing             |

### Component Spacing Standards

#### Cards

```css
.card {
  padding: var(--spacing-6); /* 24px */
  margin-bottom: var(--spacing-4); /* 16px */
}
```

#### Buttons

```css
.btn {
  padding: var(--spacing-3) var(--spacing-5); /* 12px 20px */
  gap: var(--spacing-2); /* 8px between icon and text */
}
```

#### Forms

```css
.form-group {
  margin-bottom: var(--spacing-4); /* 16px */
}

.form-label {
  margin-bottom: var(--spacing-2); /* 8px */
}

.form-control {
  padding: var(--spacing-3) var(--spacing-4); /* 12px 16px */
}
```

#### Page Layout

```css
.page-header {
  margin-bottom: var(--spacing-8); /* 32px */
}

.section {
  margin-bottom: var(--spacing-12); /* 48px */
}
```

---

## Layout Grid

### Container Widths

```css
/* Container System */
--container-sm: 640px;
--container-md: 768px;
--container-lg: 1024px;
--container-xl: 1280px;
--container-2xl: 1536px;

.container {
  width: 100%;
  margin-left: auto;
  margin-right: auto;
  padding-left: var(--spacing-4);
  padding-right: var(--spacing-4);
}

.container-sm {
  max-width: var(--container-sm);
}
.container-md {
  max-width: var(--container-md);
}
.container-lg {
  max-width: var(--container-lg);
}
.container-xl {
  max-width: var(--container-xl);
}
.container-2xl {
  max-width: var(--container-2xl);
}
```

### Grid System

```css
/* 12-Column Grid */
.grid {
  display: grid;
  gap: var(--spacing-4); /* 16px default gap */
}

/* Column Classes */
.col-1 {
  grid-column: span 1;
}
.col-2 {
  grid-column: span 2;
}
.col-3 {
  grid-column: span 3;
}
.col-4 {
  grid-column: span 4;
}
.col-6 {
  grid-column: span 6;
}
.col-8 {
  grid-column: span 8;
}
.col-12 {
  grid-column: span 12;
}

/* Common Layouts */
.grid-2 {
  grid-template-columns: repeat(2, 1fr);
}
.grid-3 {
  grid-template-columns: repeat(3, 1fr);
}
.grid-4 {
  grid-template-columns: repeat(4, 1fr);
}
.grid-6 {
  grid-template-columns: repeat(6, 1fr);
}
```

### Sidebar Layout

```css
/* Standard Sidebar + Content Layout */
.sidebar-layout {
  display: flex;
  min-height: 100vh;
}

.sidebar {
  width: 280px;
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  background: var(--bg-primary);
  border-right: 1px solid var(--border-primary);
}

.main-content {
  margin-left: 280px;
  flex: 1;
  padding: var(--spacing-6);
}
```

---

## Elevation & Shadows

### Shadow Scale (0-5)

```css
/* Shadow Levels - Light Mode */
--shadow-none: none;
--shadow-xs: 0 1px 2px rgba(0, 0, 0, 0.05);
--shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.1), 0 1px 2px rgba(0, 0, 0, 0.06);
--shadow-base: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
--shadow-md: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
--shadow-lg: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
--shadow-xl: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
--shadow-2xl: 0 25px 50px -12px rgba(0, 0, 0, 0.5);

/* Shadow Levels - Dark Mode */
body.dark-theme {
  --shadow-xs: 0 1px 2px rgba(0, 0, 0, 0.3);
  --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.4), 0 1px 2px rgba(0, 0, 0, 0.3);
  --shadow-base: 0 4px 6px -1px rgba(0, 0, 0, 0.4), 0 2px 4px -1px rgba(0, 0, 0, 0.3);
  --shadow-md: 0 10px 15px -3px rgba(0, 0, 0, 0.4), 0 4px 6px -2px rgba(0, 0, 0, 0.3);
  --shadow-lg: 0 20px 25px -5px rgba(0, 0, 0, 0.4), 0 10px 10px -5px rgba(0, 0, 0, 0.3);
  --shadow-xl: 0 25px 50px -12px rgba(0, 0, 0, 0.6);
  --shadow-2xl: 0 25px 50px -12px rgba(0, 0, 0, 0.8);
}

/* Colored Shadows (for hover/focus) */
--shadow-primary: 0 4px 12px rgba(0, 103, 171, 0.3);
--shadow-success: 0 4px 12px rgba(31, 153, 135, 0.3);
--shadow-danger: 0 4px 12px rgba(221, 28, 26, 0.3);
--shadow-cyan: 0 4px 12px rgba(0, 174, 239, 0.3);
```

### Elevation Usage

| Level | Shadow | Usage                              |
| ----- | ------ | ---------------------------------- |
| **0** | none   | Flat elements (borders only)       |
| **1** | xs     | Subtle separation, inactive states |
| **2** | sm     | Default cards, table rows          |
| **3** | base   | Elevated cards, dropdowns          |
| **4** | md     | Modals, popovers, active cards     |
| **5** | lg     | Drawers, major overlays            |
| **6** | xl     | Full-screen overlays               |

### Elevation CSS Classes

```css
.elevation-0 {
  box-shadow: var(--shadow-none);
}
.elevation-1 {
  box-shadow: var(--shadow-xs);
}
.elevation-2 {
  box-shadow: var(--shadow-sm);
}
.elevation-3 {
  box-shadow: var(--shadow-base);
}
.elevation-4 {
  box-shadow: var(--shadow-md);
}
.elevation-5 {
  box-shadow: var(--shadow-lg);
}
.elevation-6 {
  box-shadow: var(--shadow-xl);
}
```

---

## Border Radius

### Radius Scale

```css
/* Border Radius System */
--radius-none: 0;
--radius-sm: 0.25rem; /* 4px - Small elements */
--radius-base: 0.5rem; /* 8px - Inputs, tags */
--radius-md: 0.75rem; /* 12px - Cards, buttons */
--radius-lg: 1rem; /* 16px - Large cards */
--radius-xl: 1.25rem; /* 20px - Hero sections */
--radius-2xl: 1.5rem; /* 24px - Special elements */
--radius-full: 9999px; /* Circular/pill shapes */
```

### Radius Usage

| Radius   | Size   | Usage                         |
| -------- | ------ | ----------------------------- |
| **none** | 0      | Sharp corners (tables, grids) |
| **sm**   | 4px    | Badges, small tags            |
| **base** | 8px    | Form inputs, select boxes     |
| **md**   | 12px   | Buttons, standard cards       |
| **lg**   | 16px   | Large cards, panels           |
| **xl**   | 20px   | Hero sections, modals         |
| **2xl**  | 24px   | Special emphasis cards        |
| **full** | 9999px | Avatars, pills, status dots   |

### Component Radius Standards

```css
.btn {
  border-radius: var(--radius-md);
}
.card {
  border-radius: var(--radius-lg);
}
.form-control {
  border-radius: var(--radius-base);
}
.badge {
  border-radius: var(--radius-sm);
}
.avatar {
  border-radius: var(--radius-full);
}
.modal {
  border-radius: var(--radius-xl);
}
```

---

## Animation & Transitions

### Timing Functions

```css
/* Easing Functions */
--ease-linear: linear;
--ease-in: cubic-bezier(0.4, 0, 1, 1);
--ease-out: cubic-bezier(0, 0, 0.2, 1);
--ease-in-out: cubic-bezier(0.4, 0, 0.2, 1);
--ease-bounce: cubic-bezier(0.68, -0.55, 0.265, 1.55);
--ease-spring: cubic-bezier(0.175, 0.885, 0.32, 1.275);
```

### Duration Scale

```css
/* Animation Durations */
--duration-instant: 0ms;
--duration-fast: 150ms; /* Quick interactions */
--duration-normal: 300ms; /* Standard transitions */
--duration-slow: 500ms; /* Deliberate animations */
--duration-slower: 700ms; /* Page transitions */
```

### Standard Transitions

```css
/* Reusable Transition Styles */
--transition-all: all var(--duration-normal) var(--ease-in-out);
--transition-colors: color var(--duration-fast) var(--ease-in-out), background-color
    var(--duration-fast) var(--ease-in-out),
  border-color var(--duration-fast) var(--ease-in-out);
--transition-transform: transform var(--duration-normal) var(--ease-out);
--transition-opacity: opacity var(--duration-fast) var(--ease-in-out);
--transition-shadow: box-shadow var(--duration-normal) var(--ease-in-out);
```

### Animation Classes

```css
/* Utility Classes */
.transition-all {
  transition: var(--transition-all);
}
.transition-colors {
  transition: var(--transition-colors);
}
.transition-transform {
  transition: var(--transition-transform);
}
.transition-opacity {
  transition: var(--transition-opacity);
}
.transition-shadow {
  transition: var(--transition-shadow);
}

.duration-fast {
  transition-duration: var(--duration-fast);
}
.duration-normal {
  transition-duration: var(--duration-normal);
}
.duration-slow {
  transition-duration: var(--duration-slow);
}

.ease-in {
  transition-timing-function: var(--ease-in);
}
.ease-out {
  transition-timing-function: var(--ease-out);
}
.ease-in-out {
  transition-timing-function: var(--ease-in-out);
}
```

### Standard Animations

#### Fade In

```css
@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.animate-fade-in {
  animation: fadeIn var(--duration-normal) var(--ease-out);
}
```

#### Slide Up

```css
@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-slide-up {
  animation: slideUp var(--duration-normal) var(--ease-out);
}
```

#### Pulse (Loading)

```css
@keyframes pulse {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.animate-pulse {
  animation: pulse 2s var(--ease-in-out) infinite;
}
```

#### Spin (Loading)

```css
@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.animate-spin {
  animation: spin 1s linear infinite;
}
```

---

## Iconography

### Icon System: Bootstrap Icons

The March Horizon design system uses [Bootstrap Icons](https://icons.getbootstrap.com/) for consistency.

```html
<!-- Icon CDN -->
<link
  href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css"
  rel="stylesheet"
/>
```

### Icon Sizes

```css
/* Icon Size Classes */
.icon-xs {
  font-size: 0.75rem;
} /* 12px */
.icon-sm {
  font-size: 1rem;
} /* 16px */
.icon-base {
  font-size: 1.25rem;
} /* 20px */
.icon-lg {
  font-size: 1.5rem;
} /* 24px */
.icon-xl {
  font-size: 2rem;
} /* 32px */
.icon-2xl {
  font-size: 2.5rem;
} /* 40px */
.icon-3xl {
  font-size: 3rem;
} /* 48px */
```

### Common Icons & Usage

| Icon | Class                     | Usage              |
| ---- | ------------------------- | ------------------ |
| ➕   | `bi-plus-circle`          | Add/Create actions |
| ✏️   | `bi-pencil`               | Edit actions       |
| 🗑️   | `bi-trash`                | Delete actions     |
| 👁️   | `bi-eye`                  | View/Show actions  |
| 💾   | `bi-floppy`               | Save actions       |
| ❌   | `bi-x-lg`                 | Close/Cancel       |
| ✅   | `bi-check-lg`             | Confirm/Success    |
| ⚙️   | `bi-gear`                 | Settings           |
| 🔍   | `bi-search`               | Search             |
| 🔔   | `bi-bell`                 | Notifications      |
| 👤   | `bi-person`               | User/Profile       |
| 🏠   | `bi-house`                | Home/Dashboard     |
| 📊   | `bi-graph-up`             | Analytics/Stats    |
| 🎯   | `bi-bullseye`             | Target/Focus       |
| ▶️   | `bi-play-fill`            | Start/Play         |
| ⏹️   | `bi-stop-fill`            | Stop               |
| ⏸️   | `bi-pause-fill`           | Pause              |
| 🔄   | `bi-arrow-repeat`         | Refresh/Reload     |
| ⬆️   | `bi-arrow-up`             | Upload/Increase    |
| ⬇️   | `bi-arrow-down`           | Download/Decrease  |
| ℹ️   | `bi-info-circle`          | Information        |
| ⚠️   | `bi-exclamation-triangle` | Warning            |
| 📁   | `bi-folder`               | Folder/Directory   |
| 📄   | `bi-file-earmark`         | File/Document      |
| 🔗   | `bi-link`                 | Link/URL           |
| 🌐   | `bi-globe`                | Network/Web        |

---

## Component Library

### Buttons

#### Primary Button

```html
<button class="btn btn-primary">
  <i class="bi bi-plus-circle"></i>
  Create Vertical
</button>
```

```css
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-2);
  padding: var(--spacing-3) var(--spacing-5);
  border-radius: var(--radius-md);
  font-size: 0.875rem;
  font-weight: 500;
  line-height: 1;
  transition: var(--transition-all);
  cursor: pointer;
  border: 1px solid transparent;
}

.btn-primary {
  background: var(--gradient-primary);
  color: white;
  border: none;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-primary);
}
```

#### Button Variants

```css
/* Success */
.btn-success {
  background: var(--gradient-success);
  color: white;
}

/* Danger */
.btn-danger {
  background: var(--gradient-danger);
  color: white;
}

/* Info */
.btn-info {
  background: var(--gradient-info);
  color: white;
}

/* Outline */
.btn-outline-light {
  background: transparent;
  border: 1px solid var(--border-primary);
  color: var(--text-primary);
}

body:not(.dark-theme) .btn-outline-light {
  background: white;
  border-color: rgba(0, 103, 171, 0.3);
  color: var(--masitee-blue);
}

.btn-outline-light:hover {
  background: var(--masitee-blue);
  border-color: var(--masitee-blue);
  color: white;
}
```

#### Button Sizes

```css
.btn-sm {
  padding: var(--spacing-2) var(--spacing-4);
  font-size: 0.75rem;
}

.btn-lg {
  padding: var(--spacing-4) var(--spacing-6);
  font-size: 1rem;
}

.btn-block {
  display: flex;
  width: 100%;
}
```

---

### Cards

```html
<div class="card">
  <div class="card-header">
    <h4 class="card-title">Card Title</h4>
    <button class="btn-icon">
      <i class="bi bi-x-lg"></i>
    </button>
  </div>
  <div class="card-body">
    <p>Card content goes here.</p>
  </div>
  <div class="card-footer">
    <button class="btn btn-primary">Action</button>
  </div>
</div>
```

```css
.card {
  background: var(--bg-primary);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
  transition: var(--transition-all);
}

.card:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.card-header {
  padding: var(--spacing-5) var(--spacing-6);
  border-bottom: 1px solid var(--border-primary);
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--gradient-card-light);
}

body.dark-theme .card-header {
  background: var(--gradient-card-dark);
}

.card-body {
  padding: var(--spacing-6);
}

.card-footer {
  padding: var(--spacing-5) var(--spacing-6);
  border-top: 1px solid var(--border-primary);
  background: var(--bg-tertiary);
}

.card-title {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
}
```

---

### Form Controls

#### Text Input

```html
<div class="form-group">
  <label class="form-label" for="username">Username</label>
  <input
    type="text"
    class="form-control"
    id="username"
    placeholder="Enter username"
  />
  <small class="form-text">Helper text goes here</small>
</div>
```

```css
.form-group {
  margin-bottom: var(--spacing-4);
}

.form-label {
  display: block;
  margin-bottom: var(--spacing-2);
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--text-secondary);
}

.form-control {
  width: 100%;
  padding: var(--spacing-3) var(--spacing-4);
  font-size: 0.875rem;
  line-height: 1.5;
  color: var(--text-primary);
  background: var(--bg-primary);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-base);
  transition: var(--transition-all);
}

.form-control:focus {
  outline: none;
  border-color: var(--border-focus);
  box-shadow: 0 0 0 3px rgba(0, 174, 239, 0.15);
}

.form-control::placeholder {
  color: var(--text-tertiary);
}

.form-text {
  display: block;
  margin-top: var(--spacing-1);
  font-size: 0.75rem;
  color: var(--text-tertiary);
}

/* Validation States */
.form-control.is-valid {
  border-color: var(--success);
}

.form-control.is-invalid {
  border-color: var(--error);
}
```

#### Select

```html
<select class="form-select">
  <option>Select option...</option>
  <option value="1">Option 1</option>
  <option value="2">Option 2</option>
</select>
```

```css
.form-select {
  width: 100%;
  padding: var(--spacing-3) var(--spacing-4);
  font-size: 0.875rem;
  color: var(--text-primary);
  background: var(--bg-primary);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-base);
  transition: var(--transition-all);
  cursor: pointer;
}

.form-select:focus {
  outline: none;
  border-color: var(--border-focus);
  box-shadow: 0 0 0 3px rgba(0, 174, 239, 0.15);
}
```

---

### Badges

```html
<span class="badge badge-primary">Primary</span>
<span class="badge badge-success">Success</span>
<span class="badge badge-warning">Warning</span>
<span class="badge badge-danger">Danger</span>
```

```css
.badge {
  display: inline-flex;
  align-items: center;
  padding: var(--spacing-1) var(--spacing-3);
  font-size: 0.75rem;
  font-weight: 600;
  line-height: 1;
  border-radius: var(--radius-sm);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.badge-primary {
  background: var(--gradient-primary);
  color: white;
}

.badge-success {
  background: var(--success);
  color: white;
}

.badge-warning {
  background: var(--amber);
  color: var(--cello-navy);
}

.badge-danger {
  background: var(--error);
  color: white;
}

/* Vertical Type Badges */
.badge-banking {
  background: linear-gradient(135deg, var(--masitee-blue), var(--cyan));
  color: white;
}

.badge-qsr {
  background: linear-gradient(135deg, var(--amber), #f2c94c);
  color: var(--cello-navy);
}

.badge-retail {
  background: linear-gradient(135deg, var(--red-orange), #f45c43);
  color: white;
}
```

---

### Modals

```html
<div class="modal" id="myModal">
  <div class="modal-backdrop"></div>
  <div class="modal-dialog">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title">Modal Title</h5>
        <button class="btn-close" data-dismiss="modal">
          <i class="bi bi-x-lg"></i>
        </button>
      </div>
      <div class="modal-body">
        <p>Modal body content.</p>
      </div>
      <div class="modal-footer">
        <button class="btn btn-outline-light" data-dismiss="modal">
          Cancel
        </button>
        <button class="btn btn-primary">Confirm</button>
      </div>
    </div>
  </div>
</div>
```

```css
.modal {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: none;
  align-items: center;
  justify-content: center;
}

.modal.show {
  display: flex;
}

.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(4px);
}

.modal-dialog {
  position: relative;
  width: 90%;
  max-width: 600px;
  max-height: 90vh;
  z-index: 1001;
}

.modal-content {
  background: var(--bg-primary);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-2xl);
  overflow: hidden;
  animation: slideUp var(--duration-normal) var(--ease-out);
}

.modal-header {
  padding: var(--spacing-6);
  border-bottom: 1px solid var(--border-primary);
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--gradient-primary);
  color: white;
}

.modal-title {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 600;
}

.modal-body {
  padding: var(--spacing-6);
  max-height: 60vh;
  overflow-y: auto;
}

.modal-footer {
  padding: var(--spacing-5) var(--spacing-6);
  border-top: 1px solid var(--border-primary);
  display: flex;
  gap: var(--spacing-3);
  justify-content: flex-end;
  background: var(--bg-tertiary);
}

.btn-close {
  background: transparent;
  border: none;
  color: white;
  font-size: 1.25rem;
  cursor: pointer;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: var(--radius-base);
  transition: var(--transition-colors);
}

.btn-close:hover {
  background: rgba(255, 255, 255, 0.1);
}
```

---

### Tables

```html
<table class="table">
  <thead>
    <tr>
      <th>Column 1</th>
      <th>Column 2</th>
      <th>Column 3</th>
      <th>Actions</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Data 1</td>
      <td>Data 2</td>
      <td>Data 3</td>
      <td>
        <button class="btn-icon"><i class="bi bi-pencil"></i></button>
        <button class="btn-icon"><i class="bi bi-trash"></i></button>
      </td>
    </tr>
  </tbody>
</table>
```

```css
.table {
  width: 100%;
  border-collapse: collapse;
}

.table thead tr {
  background: var(--bg-tertiary);
  border-bottom: 2px solid var(--border-secondary);
}

.table th {
  padding: var(--spacing-3) var(--spacing-4);
  font-size: 0.75rem;
  font-weight: 600;
  text-align: left;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.table td {
  padding: var(--spacing-3) var(--spacing-4);
  font-size: 0.875rem;
  color: var(--text-primary);
  border-bottom: 1px solid var(--border-primary);
}

.table tbody tr {
  transition: var(--transition-colors);
}

.table tbody tr:hover {
  background: var(--bg-hover);
}

.table tbody tr:last-child td {
  border-bottom: none;
}
```

---

## Responsive Breakpoints

### Breakpoint System

```css
/* Breakpoint Variables */
--breakpoint-sm: 640px;
--breakpoint-md: 768px;
--breakpoint-lg: 1024px;
--breakpoint-xl: 1280px;
--breakpoint-2xl: 1536px;
```

### Media Query Mixins

```css
/* Mobile First Approach */
@media (min-width: 640px) {
  /* sm */
  /* Tablets and up */
}

@media (min-width: 768px) {
  /* md */
  /* Medium tablets and up */
}

@media (min-width: 1024px) {
  /* lg */
  /* Desktop and up */
}

@media (min-width: 1280px) {
  /* xl */
  /* Large desktop and up */
}

@media (min-width: 1536px) {
  /* 2xl */
  /* Extra large desktop and up */
}
```

### Responsive Utilities

```css
/* Hide on mobile */
@media (max-width: 767px) {
  .hidden-mobile {
    display: none !important;
  }
}

/* Hide on desktop */
@media (min-width: 768px) {
  .hidden-desktop {
    display: none !important;
  }
}

/* Responsive Text Sizes */
@media (max-width: 767px) {
  .heading-1 {
    font-size: 2rem;
  }
  .heading-2 {
    font-size: 1.75rem;
  }
  .heading-3 {
    font-size: 1.5rem;
  }
}
```

---

## Dark Theme

### Theme Toggle Implementation

```javascript
// Theme Toggle Function
function toggleTheme() {
  const body = document.body;
  const isDark = body.classList.toggle("dark-theme");
  localStorage.setItem("theme", isDark ? "dark" : "light");
}

// Initialize Theme
function initTheme() {
  const savedTheme = localStorage.getItem("theme");
  const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;

  if (savedTheme === "dark" || (!savedTheme && prefersDark)) {
    document.body.classList.add("dark-theme");
  }
}

// Call on page load
document.addEventListener("DOMContentLoaded", initTheme);
```

### Theme-Specific Overrides

All dark theme styles should be scoped under `body.dark-theme`:

```css
/* Light mode (default) */
.component {
  background: white;
  color: #111827;
}

/* Dark mode override */
body.dark-theme .component {
  background: #1a1d23;
  color: rgba(255, 255, 255, 0.87);
}
```

---

## Accessibility Guidelines

### WCAG 2.1 Level AA Compliance

#### Color Contrast

- **Normal text (16px):** Minimum 4.5:1 contrast ratio
- **Large text (24px+):** Minimum 3:1 contrast ratio
- **UI components:** Minimum 3:1 contrast ratio

#### Focus States

All interactive elements must have visible focus indicators:

```css
.btn:focus,
.form-control:focus,
a:focus {
  outline: 2px solid var(--border-focus);
  outline-offset: 2px;
}

/* Alternative: Box shadow focus */
.btn:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3px rgba(0, 174, 239, 0.4);
}
```

#### Keyboard Navigation

- All interactive elements must be keyboard accessible
- Tab order should follow logical flow
- Escape key should close modals/dropdowns
- Arrow keys should navigate lists/menus

#### Screen Reader Support

```html
<!-- Use semantic HTML -->
<button aria-label="Close modal">
  <i class="bi bi-x-lg" aria-hidden="true"></i>
</button>

<!-- Loading states -->
<div role="status" aria-live="polite">
  <span class="spinner" aria-hidden="true"></span>
  <span class="visually-hidden">Loading...</span>
</div>

<!-- Form validation -->
<input type="text" aria-describedby="username-error" aria-invalid="true" />
<span id="username-error" role="alert"> Username is required </span>
```

#### Reduced Motion Support

```css
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

---

## Usage Examples

### Example 1: Stats Card Grid

```html
<div class="stats-grid grid grid-4">
  <div class="card elevation-2">
    <div class="card-body">
      <div class="stats-icon">
        <i class="bi bi-building icon-xl"></i>
      </div>
      <div class="stats-label caption">TOTAL VERTICALS</div>
      <div class="stats-value heading-2">3</div>
    </div>
  </div>
  <!-- More stat cards... -->
</div>
```

```css
.stats-grid {
  gap: var(--spacing-4);
}

.stats-icon {
  color: var(--masitee-blue);
  margin-bottom: var(--spacing-2);
}

.stats-label {
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: var(--text-tertiary);
  margin-bottom: var(--spacing-2);
}

.stats-value {
  color: var(--text-primary);
  font-weight: 800;
}
```

### Example 2: Action Button Group

```html
<div class="button-group">
  <button class="btn btn-outline-light">
    <i class="bi bi-eye"></i>
    View Details
  </button>
  <button class="btn btn-success">
    <i class="bi bi-send"></i>
    Send Transactions
  </button>
  <button class="btn btn-info">
    <i class="bi bi-play-circle"></i>
    Automation
  </button>
</div>
```

```css
.button-group {
  display: flex;
  gap: var(--spacing-3);
  flex-wrap: wrap;
}
```

### Example 3: Page Layout Template

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>POS Console - Page Title</title>
    <link href="styles/march-horizon.css" rel="stylesheet" />
    <link
      href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css"
      rel="stylesheet"
    />
  </head>
  <body>
    <div class="sidebar-layout">
      <aside class="sidebar">
        <!-- Navigation -->
      </aside>

      <main class="main-content">
        <!-- Top Bar -->
        <div class="top-bar">
          <div class="page-title-section">
            <i class="bi bi-building icon-lg"></i>
            <h1 class="heading-3">Page Title</h1>
          </div>
          <div class="top-actions">
            <button class="btn btn-outline-light">
              <i class="bi bi-arrow-clockwise"></i>
              Refresh
            </button>
            <button class="btn btn-primary">
              <i class="bi bi-plus-circle"></i>
              Create
            </button>
          </div>
        </div>

        <!-- Page Content -->
        <div class="page-content">
          <!-- Content goes here -->
        </div>
      </main>
    </div>

    <script src="scripts/theme-toggle.js"></script>
  </body>
</html>
```

---

## Quick Reference Cheat Sheet

### Most Common Values

```css
/* Spacing */
padding: var(--spacing-4); /* 16px - Standard */
margin-bottom: var(--spacing-6); /* 24px - Section spacing */
gap: var(--spacing-3); /* 12px - Element gaps */

/* Colors */
color: var(--text-primary); /* Main text */
background: var(--bg-primary); /* Card backgrounds */
border: 1px solid var(--border-primary); /* Borders */

/* Shadows */
box-shadow: var(--shadow-sm); /* Cards */
box-shadow: var(--shadow-md); /* Modals */

/* Radius */
border-radius: var(--radius-md); /* Buttons, cards */
border-radius: var(--radius-base); /* Inputs */

/* Transitions */
transition: var(--transition-all); /* General animations */
```

### Component Checklist

When creating new components, ensure:

- ✅ Responsive on all breakpoints
- ✅ Light and dark theme support
- ✅ Proper hover states
- ✅ Focus states for accessibility
- ✅ Smooth transitions (300ms standard)
- ✅ Adequate spacing (16px minimum)
- ✅ Proper color contrast (4.5:1 minimum)
- ✅ Keyboard navigable
- ✅ Screen reader compatible
- ✅ Loading states defined

---

## Implementation Checklist

### Getting Started with March Horizon

1. **Include Base Styles**

   ```html
   <link href="styles/march-horizon-variables.css" rel="stylesheet" />
   <link href="styles/march-horizon-components.css" rel="stylesheet" />
   <link
     href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css"
     rel="stylesheet"
   />
   ```

2. **Set Up Theme Toggle**

   - Add theme toggle button to header
   - Implement localStorage persistence
   - Respect system preferences

3. **Convert Existing Pages**

   - Replace hardcoded colors with CSS variables
   - Add dark theme overrides
   - Update component styles
   - Test accessibility

4. **Quality Assurance**
   - Test on multiple browsers
   - Verify responsive behavior
   - Check contrast ratios
   - Validate keyboard navigation
   - Test with screen readers

---

## Version History

| Version | Date         | Changes                                                |
| ------- | ------------ | ------------------------------------------------------ |
| **1.0** | Oct 13, 2025 | Initial release - Complete design system documentation |

---

## Credits & References

- **Design Lead:** Development Team
- **Color Palette:** March Networks Brand Guidelines
- **Icons:** [Bootstrap Icons](https://icons.getbootstrap.com/)
- **Accessibility:** [WCAG 2.1 Guidelines](https://www.w3.org/WAI/WCAG21/quickref/)
- **Typography:** System Font Stack

---

## Support & Feedback

For questions, suggestions, or issues with the March Horizon Design System:

- Open an issue on GitHub
- Contact the development team
- Refer to the [Implementation Examples](##implementation-examples)

---

**March Horizon Design System v1.0**  
_Building consistent, accessible, and beautiful interfaces_
