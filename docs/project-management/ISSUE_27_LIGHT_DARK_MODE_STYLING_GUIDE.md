# Issue #27: Light/Dark Mode Styling System Guide

**Created:** October 13, 2025  
**Component:** Multi-Vertical Management Page  
**Status:** ✅ Resolved

---

## Table of Contents

1. [Overview](#overview)
2. [Color Palette](#color-palette)
3. [Theme Architecture](#theme-architecture)
4. [Button Styling Guide](#button-styling-guide)
5. [Component Samples](#component-samples)
6. [Reusable CSS Patterns](#reusable-css-patterns)
7. [Implementation Examples](#implementation-examples)
8. [Best Practices](#best-practices)

---

## Overview

This document provides comprehensive styling guidelines for implementing consistent light and dark mode themes across the POS Console application, specifically addressing the Multi-Vertical Management page redesign.

### Problem Statement

The Multi-Vertical Management page had several light mode styling issues:

- ❌ Purple/dark backgrounds appearing in light mode
- ❌ Invisible button text (white on white)
- ❌ Poor contrast for form controls
- ❌ Individual stream control buttons not visible
- ❌ Inconsistent color usage across components

### Solution

Implemented comprehensive `body:not(.dark-theme)` CSS overrides to ensure proper styling in both themes while maintaining March Networks brand identity.

---

## Color Palette

### March Networks Brand Colors

```css
:root {
  --masitee-blue: #0067ab; /* Primary blue */
  --cello-navy: #283762; /* Dark navy for text */
  --charcoal-grey: #36393b; /* Neutral dark */
  --cyan: #00aeef; /* Accent cyan */
  --persian-green: #1f9987; /* Success/green */
  --amber: #ffc40c; /* Warning/yellow */
  --red-orange: #dd1c1a; /* Danger/red */
}
```

### Theme-Specific Color Usage

#### **Dark Mode** (Default)

- **Background:** `#0a0e27` (dark navy)
- **Cards:** `rgba(255, 255, 255, 0.03)` (translucent white)
- **Text:** `#ffffff` / `rgba(255, 255, 255, 0.87)`
- **Borders:** `rgba(255, 255, 255, 0.1)`

#### **Light Mode** (`body:not(.dark-theme)`)

- **Background:** `#f5f7fa` (light gray)
- **Cards:** `#ffffff` (white)
- **Text:** `var(--cello-navy)` (#283762)
- **Borders:** `rgba(0, 103, 171, 0.15)` (translucent blue)

---

## Theme Architecture

### Class-Based Theme Switching

The application uses a simple body class to control themes:

```html
<!-- Dark Mode (default) -->
<body class="dark-theme">
  <!-- Dark styling applied -->
</body>

<!-- Light Mode -->
<body>
  <!-- Light styling applied via body:not(.dark-theme) -->
</body>
```

### CSS Pattern

```css
/* Dark mode styles (default) */
.component {
  background: rgba(255, 255, 255, 0.03);
  color: #ffffff;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

/* Light mode overrides */
body:not(.dark-theme) .component {
  background: #ffffff;
  color: var(--cello-navy);
  border: 1px solid rgba(0, 103, 171, 0.15);
}
```

---

## Button Styling Guide

### Button Types & States

#### 1. **Primary Action Buttons**

**Dark Mode:**

```css
.btn-success {
  background: linear-gradient(135deg, #56ab2f, #a8e063);
  color: white;
  border: none;
}
```

**Light Mode:**

```css
body:not(.dark-theme) .btn-success {
  background: linear-gradient(135deg, var(--persian-green), #2ecc71);
  border-color: var(--persian-green);
  color: white;
}

body:not(.dark-theme) .btn-success:hover {
  background: linear-gradient(135deg, #1a8070, var(--persian-green));
  border-color: #1a8070;
  color: white;
}
```

**Visual Example:**

```
┌─────────────────────────┐
│  ▶ Start All Streams    │  ← Dark Mode: Green gradient
└─────────────────────────┘

┌─────────────────────────┐
│  ▶ Start All Streams    │  ← Light Mode: Persian Green gradient
└─────────────────────────┘
```

---

#### 2. **Danger/Stop Buttons**

**Dark Mode:**

```css
.btn-danger {
  background: linear-gradient(135deg, #eb3349, #f45c43);
  color: white;
  border: none;
}
```

**Light Mode:**

```css
body:not(.dark-theme) .btn-danger {
  background: linear-gradient(135deg, var(--red-orange), #e74c3c);
  border-color: var(--red-orange);
  color: white;
}

body:not(.dark-theme) .btn-danger:hover {
  background: linear-gradient(135deg, #c41513, var(--red-orange));
  border-color: #c41513;
  color: white;
}
```

**Visual Example:**

```
┌─────────────────────────┐
│  ⏹ Stop All Streams     │  ← Dark Mode: Red gradient
└─────────────────────────┘

┌─────────────────────────┐
│  ⏹ Stop All Streams     │  ← Light Mode: Red-orange gradient
└─────────────────────────┘
```

---

#### 3. **Info/Secondary Buttons**

**Dark Mode:**

```css
.btn-info {
  background: linear-gradient(135deg, #17a2b8, #20c997);
  color: white;
  border: none;
}
```

**Light Mode:**

```css
body:not(.dark-theme) .btn-info {
  background: linear-gradient(135deg, var(--cyan), #17a2b8);
  border-color: var(--cyan);
  color: white;
}

body:not(.dark-theme) .btn-info:hover {
  background: linear-gradient(135deg, #008fc4, var(--cyan));
  border-color: #008fc4;
  color: white;
}
```

**Visual Example:**

```
┌─────────────────────────┐
│  🤖 Automation          │  ← Dark Mode: Cyan gradient
└─────────────────────────┘

┌─────────────────────────┐
│  🤖 Automation          │  ← Light Mode: Brand cyan gradient
└─────────────────────────┘
```

---

#### 4. **Outline/Light Buttons**

**Dark Mode:**

```css
.btn-outline-light {
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: white;
}

.btn-outline-light:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.5);
  color: white;
}
```

**Light Mode:**

```css
body:not(.dark-theme) .btn-outline-light {
  background: white;
  border: 1px solid rgba(0, 103, 171, 0.3);
  color: var(--masitee-blue);
}

body:not(.dark-theme) .btn-outline-light:hover {
  background: var(--masitee-blue);
  border-color: var(--masitee-blue);
  color: white;
}
```

**Visual Example:**

```
DARK MODE:
┌─────────────────────────┐
│  👁 View Details        │  ← White text, transparent bg
└─────────────────────────┘

LIGHT MODE:
┌─────────────────────────┐
│  👁 View Details        │  ← Blue text, white bg
└─────────────────────────┘
    ↓ (hover)
┌─────────────────────────┐
│  👁 View Details        │  ← White text, blue bg
└─────────────────────────┘
```

---

#### 5. **Icon-Only Stream Control Buttons**

**Dark Mode:**

```css
.btn-stream-start,
.btn-stream-stop {
  background: none;
  border: none;
  font-size: 1.5rem;
  color: rgba(255, 255, 255, 0.4);
}

.btn-stream-start:hover {
  color: #56ab2f;
}

.btn-stream-stop:hover {
  color: #dc3545;
}
```

**Light Mode:**

```css
body:not(.dark-theme) .btn-stream-start {
  color: var(--persian-green);
  opacity: 0.7;
}

body:not(.dark-theme) .btn-stream-start:hover {
  color: var(--persian-green);
  opacity: 1;
  transform: scale(1.15);
}

body:not(.dark-theme) .btn-stream-stop {
  color: var(--red-orange);
  opacity: 0.7;
}

body:not(.dark-theme) .btn-stream-stop:hover {
  color: var(--red-orange);
  opacity: 1;
  transform: scale(1.15);
}
```

**Visual Example:**

```
DARK MODE:
Terminal Card:
┌─────────────────┐
│  FNB01_Teller1  │
│  ● Offline      │
│   ▶    ⏹       │  ← Faint white icons
└─────────────────┘

LIGHT MODE:
Terminal Card:
┌─────────────────┐
│  FNB01_Teller1  │
│  ● Offline      │
│   ▶    ⏹       │  ← Green start, red stop
└─────────────────┘
```

---

## Component Samples

### Stats Cards

#### **Dark Mode**

```css
.stats-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 1.5rem;
}

.stats-card-icon {
  color: rgba(255, 255, 255, 0.7);
  font-size: 0.875rem;
}

.stats-card-value {
  color: rgba(255, 255, 255, 0.87);
  font-size: 2rem;
  font-weight: 800;
}
```

#### **Light Mode**

```css
body:not(.dark-theme) .stats-card {
  background: white;
  border: 1px solid rgba(0, 103, 171, 0.1);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

body:not(.dark-theme) .stats-card:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  border-color: var(--cyan);
}

body:not(.dark-theme) .stats-card-icon {
  color: var(--masitee-blue);
  opacity: 1;
}

body:not(.dark-theme) .stats-card-value {
  color: var(--cello-navy);
}
```

**Visual Comparison:**

```
DARK MODE:                    LIGHT MODE:
┌──────────────────┐         ┌──────────────────┐
│ 📊 TOTAL VERTICALS│         │ 📊 TOTAL VERTICALS│
│                   │         │                   │
│        3          │         │        3          │
└──────────────────┘         └──────────────────┘
  Dark bg, white text          White bg, navy text
```

---

### List Items (Vertical Sidebar)

#### **Dark Mode**

```css
.vertical-list-item {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.vertical-list-item:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(0, 174, 239, 0.3);
  transform: translateX(4px);
}

.vertical-list-item.active {
  background: linear-gradient(
    135deg,
    rgba(0, 103, 171, 0.2),
    rgba(0, 174, 239, 0.2)
  );
  border-color: rgba(0, 174, 239, 0.5);
  box-shadow: 0 4px 12px rgba(0, 174, 239, 0.3);
}
```

#### **Light Mode**

```css
body:not(.dark-theme) .vertical-list-item {
  background: white;
  border: 1px solid rgba(0, 103, 171, 0.1);
}

body:not(.dark-theme) .vertical-list-item:hover {
  background: rgba(0, 174, 239, 0.05);
  border-color: var(--cyan);
}

body:not(.dark-theme) .vertical-list-item.active {
  background: linear-gradient(
    135deg,
    rgba(0, 103, 171, 0.1),
    rgba(0, 174, 239, 0.1)
  );
  border-color: var(--cyan);
  box-shadow: 0 2px 8px rgba(0, 174, 239, 0.2);
}

body:not(.dark-theme) .vertical-name {
  color: var(--cello-navy);
}

body:not(.dark-theme) .vertical-type {
  color: var(--masitee-blue);
  opacity: 0.8;
}
```

**Visual Example:**

```
DARK MODE:                          LIGHT MODE:
┌────────────────────────┐         ┌────────────────────────┐
│ [BANKING]              │         │ [BANKING]              │
│ FirstNational Bank     │         │ FirstNational Bank     │
│ 🏢 2  📺 4             │         │ 🏢 2  📺 4             │
└────────────────────────┘         └────────────────────────┘
  Dark translucent bg               White card with shadow
```

---

### Info Grid / Overview Section

#### **Dark Mode**

```css
.info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
}

.info-item {
  text-align: center;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.info-label {
  color: rgba(255, 255, 255, 0.7);
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.info-value {
  color: #ffffff;
  font-weight: 700;
  font-size: 1.25rem;
}
```

#### **Light Mode**

```css
body:not(.dark-theme) .info-grid {
  background: transparent;
  border: none;
}

body:not(.dark-theme) .info-item {
  background: #f8f9fa;
  border: 1px solid rgba(0, 103, 171, 0.15);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}

body:not(.dark-theme) .info-label {
  color: var(--masitee-blue);
  opacity: 0.9;
}

body:not(.dark-theme) .info-value {
  color: var(--cello-navy);
}
```

**Visual Example:**

```
DARK MODE:
┌──────────────────────────────────┐
│ 📊 Overview                       │
├─────────────────┬────────────────┤
│ 🏢 SITES        │ 📺 TERMINALS   │
│      2          │       6        │
├─────────────────┼────────────────┤
│ 🌐 RTSP PORT    │ 💰 AVG TRANS   │
│    8554         │     $850       │
└─────────────────┴────────────────┘
  Dark semi-transparent boxes

LIGHT MODE:
┌──────────────────────────────────┐
│ 📊 Overview                       │
├─────────────────┬────────────────┤
│ 🏢 SITES        │ 📺 TERMINALS   │
│      2          │       6        │
├─────────────────┼────────────────┤
│ 🌐 RTSP PORT    │ 💰 AVG TRANS   │
│    8554         │     $850       │
└─────────────────┴────────────────┘
  Light gray boxes with blue labels
```

---

### Terminal Stream Cards

#### **Dark Mode**

```css
.terminal-stream-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  padding: 0.75rem;
  text-align: center;
}

.terminal-stream-card .terminal-id {
  color: #ffffff;
  font-size: 0.8rem;
  font-weight: 600;
}

.terminal-stream-card .status-text {
  color: rgba(255, 255, 255, 0.6);
  font-size: 0.7rem;
}
```

#### **Light Mode**

```css
body:not(.dark-theme) .terminal-stream-card {
  background: white;
  border: 1px solid rgba(0, 103, 171, 0.15);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
}

body:not(.dark-theme) .terminal-stream-card:hover {
  background: #f8f9fa;
  border-color: var(--cyan);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

body:not(.dark-theme) .terminal-stream-card .terminal-id {
  color: var(--cello-navy);
}

body:not(.dark-theme) .terminal-stream-card .status-text {
  color: rgba(40, 55, 98, 0.6);
}
```

---

### Form Controls

#### **Dark Mode**

```css
.form-control,
.form-select {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: #ffffff;
}

.form-control:focus,
.form-select:focus {
  background: rgba(255, 255, 255, 0.08);
  border-color: var(--cyan);
  color: #ffffff;
}
```

#### **Light Mode**

```css
body:not(.dark-theme) .form-control,
body:not(.dark-theme) .form-select {
  background: white;
  border: 1px solid rgba(0, 103, 171, 0.2);
  color: var(--cello-navy);
}

body:not(.dark-theme) .form-control:focus,
body:not(.dark-theme) .form-select:focus {
  background: white;
  border-color: var(--cyan);
  box-shadow: 0 0 0 0.2rem rgba(0, 174, 239, 0.15);
  color: var(--cello-navy);
}

body:not(.dark-theme) .form-select option {
  background: white;
  color: var(--cello-navy);
}
```

---

### Badges

#### **Both Modes** (Remain vibrant)

```css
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

/* Light mode override to ensure white text */
body:not(.dark-theme) .badge-banking,
body:not(.dark-theme) .badge-qsr,
body:not(.dark-theme) .badge-retail {
  color: white;
}

body:not(.dark-theme) .badge-qsr {
  color: var(--cello-navy);
}
```

**Visual Example:**

```
BOTH MODES (same appearance):
[BANKING]  [QSR]  [RETAIL]
  Blue      Yellow   Red
```

---

## Reusable CSS Patterns

### Pattern 1: Basic Component Theme Override

```css
/* Dark mode (default) */
.my-component {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #ffffff;
}

/* Light mode override */
body:not(.dark-theme) .my-component {
  background: white;
  border: 1px solid rgba(0, 103, 171, 0.15);
  color: var(--cello-navy);
}
```

---

### Pattern 2: Gradient Backgrounds

```css
/* Dark mode */
.gradient-component {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
}

/* Light mode - use brand colors */
body:not(.dark-theme) .gradient-component {
  background: linear-gradient(
    135deg,
    var(--masitee-blue) 0%,
    var(--cyan) 50%,
    var(--persian-green) 100%
  );
}
```

---

### Pattern 3: Hover States

```css
/* Dark mode */
.interactive-item {
  background: rgba(255, 255, 255, 0.03);
  transition: all 0.3s ease;
}

.interactive-item:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(0, 174, 239, 0.3);
}

/* Light mode */
body:not(.dark-theme) .interactive-item {
  background: white;
}

body:not(.dark-theme) .interactive-item:hover {
  background: rgba(0, 174, 239, 0.05);
  border-color: var(--cyan);
}
```

---

### Pattern 4: Active/Selected States

```css
/* Dark mode */
.selectable-item.active {
  background: linear-gradient(
    135deg,
    rgba(0, 103, 171, 0.2),
    rgba(0, 174, 239, 0.2)
  );
  border-color: rgba(0, 174, 239, 0.5);
  box-shadow: 0 4px 12px rgba(0, 174, 239, 0.3);
}

/* Light mode */
body:not(.dark-theme) .selectable-item.active {
  background: linear-gradient(
    135deg,
    rgba(0, 103, 171, 0.1),
    rgba(0, 174, 239, 0.1)
  );
  border-color: var(--cyan);
  box-shadow: 0 2px 8px rgba(0, 174, 239, 0.2);
}
```

---

### Pattern 5: Text Color Overrides

```css
/* Override inline styled white text in light mode */
body:not(.dark-theme) [style*="color: #ffffff"],
body:not(.dark-theme) [style*="color: rgba(255, 255, 255"] {
  color: var(--cello-navy) !important;
}

/* Override semi-transparent white text */
body:not(.dark-theme) [style*="color: rgba(255,255,255,0.7)"] {
  color: rgba(40, 55, 98, 0.7) !important;
}
```

---

### Pattern 6: Section Headers

```css
/* Dark mode */
h5,
h6 {
  color: #ffffff;
  font-weight: 600;
}

/* Light mode */
body:not(.dark-theme) h5,
body:not(.dark-theme) h6 {
  color: var(--cello-navy) !important;
}

/* Detail panel specific */
body:not(.dark-theme) .details-panel h5,
body:not(.dark-theme) .details-panel h6 {
  color: var(--cello-navy) !important;
}
```

---

## Implementation Examples

### Example 1: Complete Card Component

```html
<div class="info-card">
  <h5 class="card-title">Overview</h5>
  <div class="card-content">
    <div class="info-item">
      <span class="info-label">Sites</span>
      <span class="info-value">3</span>
    </div>
  </div>
</div>
```

```css
/* Dark Mode Styles */
.info-card {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 1.5rem;
}

.card-title {
  color: #ffffff;
  font-weight: 600;
  margin-bottom: 1rem;
}

.info-label {
  color: rgba(255, 255, 255, 0.7);
  font-size: 0.875rem;
}

.info-value {
  color: #ffffff;
  font-weight: 700;
  font-size: 1.25rem;
}

/* Light Mode Overrides */
body:not(.dark-theme) .info-card {
  background: white;
  border: 1px solid rgba(0, 103, 171, 0.15);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

body:not(.dark-theme) .card-title {
  color: var(--cello-navy);
}

body:not(.dark-theme) .info-label {
  color: var(--masitee-blue);
  opacity: 0.9;
}

body:not(.dark-theme) .info-value {
  color: var(--cello-navy);
}
```

---

### Example 2: Button Group

```html
<div class="action-buttons">
  <button class="btn btn-outline-light">
    <i class="bi bi-eye"></i> View Details
  </button>
  <button class="btn btn-success">
    <i class="bi bi-send"></i> Send Transactions
  </button>
  <button class="btn btn-info">
    <i class="bi bi-play-circle"></i> Automation
  </button>
</div>
```

```css
/* Dark Mode */
.btn-outline-light {
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: white;
}

.btn-success {
  background: linear-gradient(135deg, #56ab2f, #a8e063);
  color: white;
}

.btn-info {
  background: linear-gradient(135deg, #17a2b8, #20c997);
  color: white;
}

/* Light Mode */
body:not(.dark-theme) .btn-outline-light {
  background: white;
  border: 1px solid rgba(0, 103, 171, 0.3);
  color: var(--masitee-blue);
}

body:not(.dark-theme) .btn-outline-light:hover {
  background: var(--masitee-blue);
  color: white;
}

body:not(.dark-theme) .btn-success {
  background: linear-gradient(135deg, var(--persian-green), #2ecc71);
  color: white;
}

body:not(.dark-theme) .btn-info {
  background: linear-gradient(135deg, var(--cyan), #17a2b8);
  color: white;
}
```

---

### Example 3: Stream Control Grid

```html
<div class="streams-grid">
  <div class="terminal-stream-card">
    <div class="terminal-id">FNB01_Teller1</div>
    <div class="terminal-status">
      <span class="status-dot"></span>
      <span class="status-text">Offline</span>
    </div>
    <div class="terminal-actions">
      <button class="btn-stream-start" title="Start Stream">
        <i class="bi bi-play-circle-fill"></i>
      </button>
      <button class="btn-stream-stop" title="Stop Stream">
        <i class="bi bi-stop-circle-fill"></i>
      </button>
    </div>
  </div>
</div>
```

```css
/* Dark Mode */
.terminal-stream-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  padding: 0.75rem;
}

.terminal-id {
  color: #ffffff;
  font-weight: 600;
}

.status-text {
  color: rgba(255, 255, 255, 0.6);
}

.btn-stream-start,
.btn-stream-stop {
  background: none;
  border: none;
  font-size: 1.5rem;
  color: rgba(255, 255, 255, 0.4);
}

.btn-stream-start:hover {
  color: #56ab2f;
}

.btn-stream-stop:hover {
  color: #dc3545;
}

/* Light Mode */
body:not(.dark-theme) .terminal-stream-card {
  background: white;
  border: 1px solid rgba(0, 103, 171, 0.15);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
}

body:not(.dark-theme) .terminal-id {
  color: var(--cello-navy);
}

body:not(.dark-theme) .status-text {
  color: rgba(40, 55, 98, 0.6);
}

body:not(.dark-theme) .btn-stream-start {
  color: var(--persian-green);
  opacity: 0.7;
}

body:not(.dark-theme) .btn-stream-start:hover {
  color: var(--persian-green);
  opacity: 1;
  transform: scale(1.15);
}

body:not(.dark-theme) .btn-stream-stop {
  color: var(--red-orange);
  opacity: 0.7;
}

body:not(.dark-theme) .btn-stream-stop:hover {
  color: var(--red-orange);
  opacity: 1;
  transform: scale(1.15);
}
```

---

## Best Practices

### 1. **Always Define Dark Mode First**

- Set default styles for dark mode (most common use case)
- Use `body:not(.dark-theme)` for light mode overrides

### 2. **Use CSS Variables for Brand Colors**

```css
/* Good ✅ */
body:not(.dark-theme) .component {
  color: var(--cello-navy);
  border-color: var(--cyan);
}

/* Avoid ❌ */
body:not(.dark-theme) .component {
  color: #283762;
  border-color: #00aeef;
}
```

### 3. **Maintain Sufficient Contrast**

- Dark mode: Light text on dark backgrounds
- Light mode: Dark text on light backgrounds
- Test with WCAG contrast checkers

### 4. **Override Inline Styles When Necessary**

```css
/* For JavaScript-generated content with inline styles */
body:not(.dark-theme) [style*="color: #ffffff"] {
  color: var(--cello-navy) !important;
}
```

### 5. **Use Consistent Opacity Values**

```css
/* Dark mode text opacity */
- Primary text: 0.87 or 1.0
- Secondary text: 0.7
- Disabled text: 0.4

/* Light mode - use actual colors instead */
- Primary text: var(--cello-navy)
- Secondary text: rgba(40, 55, 98, 0.7)
- Disabled text: rgba(40, 55, 98, 0.4)
```

### 6. **Shadow Consistency**

```css
/* Dark mode - subtle glows */
box-shadow: 0 4px 12px rgba(0, 174, 239, 0.3);

/* Light mode - soft shadows */
box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
```

### 7. **Gradient Usage**

- Dark mode: Can use creative gradients
- Light mode: Stick to brand color gradients for consistency

### 8. **Test Both Themes**

Always test components in both themes:

```javascript
// Toggle theme for testing
document.body.classList.toggle("dark-theme");
```

### 9. **Button Visibility Priority**

Ensure all interactive elements are clearly visible:

- Use opacity: 0.7 for inactive states
- Use opacity: 1 for hover/active states
- Add scale transforms for feedback

### 10. **Document Component Patterns**

When creating new components, document both theme variations:

```css
/* Component: MyNewComponent
 * Dark Mode: Translucent white background
 * Light Mode: White background with shadow
 */
```

---

## Testing Checklist

### Visual Testing

- [ ] All text is readable in both themes
- [ ] Buttons have sufficient contrast
- [ ] Hover states are visible
- [ ] Active/selected states are clear
- [ ] Form controls are usable
- [ ] Icons are visible
- [ ] Badges stand out
- [ ] Cards have proper elevation

### Interaction Testing

- [ ] All buttons are clickable
- [ ] Hover effects work smoothly
- [ ] Focus states are visible
- [ ] Transitions are smooth
- [ ] No flickering on theme switch

### Accessibility

- [ ] WCAG 2.1 AA contrast ratios met
- [ ] Keyboard navigation works
- [ ] Screen reader compatible
- [ ] Focus indicators visible

---

## Files Modified

### Multi-Vertical Management Page

**File:** `app/templates/pages/multi-vertical-management.html`

**Changes:**

- Added comprehensive `body:not(.dark-theme)` CSS overrides
- Fixed button text colors for light mode
- Updated card backgrounds and borders
- Corrected form control styling
- Made stream control buttons visible
- Override inline styles from JavaScript

**Lines Modified:** ~500+ lines of CSS additions

---

## Related Issues

- Issue #25: Multi-Vertical Management redesign
- Issue #26: Theme color consistency
- Issue #27: Light mode styling fixes ✅ **This document**

---

## Future Considerations

### Potential Improvements

1. **CSS Variables for Theming**

   - Define theme-specific CSS variables
   - Reduce duplication in overrides

2. **Shared Theme Stylesheet**

   - Extract common theme patterns
   - Create reusable theme mixins

3. **Component Library**

   - Build standardized components
   - Include theme variants by default

4. **Theme Builder Tool**
   - Visual tool for testing themes
   - Generate theme CSS automatically

---

## Conclusion

This guide provides a comprehensive reference for implementing consistent light/dark mode styling across the POS Console application. By following these patterns and examples, developers can ensure new components maintain visual consistency and usability in both themes while adhering to the March Networks brand identity.

**Key Takeaways:**
✅ Always define dark mode first, override for light mode  
✅ Use CSS variables for brand colors  
✅ Ensure sufficient contrast in both themes  
✅ Test all interactive elements thoroughly  
✅ Document theme variations for new components

---

**Document Version:** 1.0  
**Last Updated:** October 13, 2025  
**Author:** Development Team  
**Status:** Complete ✅
