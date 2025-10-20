# March Horizon Design System - Quick Start Guide

**For Developers**: Get up and running with the March Horizon Design System in 5 minutes.

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Reference the Documentation

- **Full Design System**: `docs/MARCH_HORIZON_DESIGN_SYSTEM.md`
- **Light/Dark Mode Guide**: `docs/ISSUE_27_LIGHT_DARK_MODE_STYLING_GUIDE.md`

### Step 2: Copy These Snippets

#### Most Common CSS Variables

```css
/* Just memorize these - you'll use them constantly */
--masitee-blue: #0067ab; /* Primary blue */
--cyan: #00aeef; /* Accent */
--persian-green: #1f9987; /* Success */
--red-orange: #dd1c1a; /* Danger */

--spacing-4: 1rem; /* 16px - Standard padding */
--spacing-6: 1.5rem; /* 24px - Card padding */
--radius-md: 0.75rem; /* 12px - Buttons, cards */
--shadow-sm: 0 1px 3px...; /* Card shadows */
```

#### Standard Button

```html
<button class="btn btn-primary">
  <i class="bi bi-plus-circle"></i>
  Create
</button>
```

#### Standard Card

```html
<div class="card">
  <div class="card-header">
    <h4 class="card-title">Title</h4>
  </div>
  <div class="card-body">Content here</div>
</div>
```

#### Form Input

```html
<div class="form-group">
  <label class="form-label">Label</label>
  <input type="text" class="form-control" placeholder="Enter value" />
</div>
```

### Step 3: Light/Dark Mode Pattern

```css
/* Always follow this pattern */

/* Dark mode (default) */
.my-component {
  background: rgba(255, 255, 255, 0.03);
  color: #ffffff;
}

/* Light mode override */
body:not(.dark-theme) .my-component {
  background: white;
  color: var(--cello-navy);
}
```

---

## 📋 Cheat Sheet

### Spacing (4px base)

```
spacing-2: 8px   - Small gaps
spacing-4: 16px  - Standard padding
spacing-6: 24px  - Card padding
spacing-8: 32px  - Section spacing
```

### Colors

```
--masitee-blue   - Primary actions
--cyan           - Hover/accent
--persian-green  - Success
--red-orange     - Danger/delete
--amber          - Warning
--cello-navy     - Text (light mode)
```

### Shadows

```
--shadow-sm   - Cards (default)
--shadow-md   - Modals
--shadow-lg   - Drawers
```

### Border Radius

```
--radius-base: 8px   - Inputs
--radius-md: 12px    - Buttons, cards
--radius-lg: 16px    - Large cards
```

---

## 🎨 Common Patterns

### Button with Icon

```html
<button class="btn btn-success">
  <i class="bi bi-play-fill"></i>
  Start
</button>
```

### Stats Card

```html
<div class="card">
  <div class="card-body">
    <div class="stats-icon">
      <i class="bi bi-building icon-xl"></i>
    </div>
    <div class="stats-label caption">TOTAL VERTICALS</div>
    <div class="stats-value heading-2">3</div>
  </div>
</div>
```

### Modal

```html
<div class="modal show">
  <div class="modal-backdrop"></div>
  <div class="modal-dialog">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title">Title</h5>
        <button class="btn-close" data-dismiss="modal">
          <i class="bi bi-x-lg"></i>
        </button>
      </div>
      <div class="modal-body">Content</div>
      <div class="modal-footer">
        <button class="btn btn-outline-light">Cancel</button>
        <button class="btn btn-primary">Confirm</button>
      </div>
    </div>
  </div>
</div>
```

---

## ✅ Component Checklist

When creating ANY new component:

1. ✅ Does it work in dark mode?
2. ✅ Does it work in light mode?
3. ✅ Does it have hover states?
4. ✅ Does it have focus states?
5. ✅ Is it keyboard accessible?
6. ✅ Does it use CSS variables?
7. ✅ Is the spacing consistent (4px base)?
8. ✅ Are transitions smooth (300ms)?

---

## 🔗 Icon Quick Reference

```html
<!-- Common Icons (Bootstrap Icons) -->
<i class="bi bi-plus-circle"></i> ➕ Add/Create <i class="bi bi-pencil"></i> ✏️
Edit <i class="bi bi-trash"></i> 🗑️ Delete <i class="bi bi-eye"></i> 👁️ View
<i class="bi bi-floppy"></i> 💾 Save <i class="bi bi-x-lg"></i> ❌ Close
<i class="bi bi-check-lg"></i> ✅ Confirm <i class="bi bi-gear"></i> ⚙️ Settings
<i class="bi bi-search"></i> 🔍 Search <i class="bi bi-play-fill"></i> ▶️
Start/Play <i class="bi bi-stop-fill"></i> ⏹️ Stop
<i class="bi bi-arrow-repeat"></i> 🔄 Refresh
```

---

## 🎯 Most Common Mistakes to Avoid

### ❌ DON'T

```css
/* Hardcoded colors */
.btn {
  background: #0067ab;
}

/* No dark mode support */
.card {
  background: white;
}

/* Random spacing */
padding: 17px;

/* No transitions */
.btn:hover {
  color: blue;
}
```

### ✅ DO

```css
/* Use CSS variables */
.btn {
  background: var(--masitee-blue);
}

/* Include dark mode */
body.dark-theme .card {
  background: #1a1d23;
}

/* Use spacing scale */
padding: var(--spacing-4);

/* Add transitions */
.btn {
  transition: var(--transition-all);
}
.btn:hover {
  transform: translateY(-2px);
}
```

---

## 📱 Responsive Quick Tips

```css
/* Mobile First Approach */
.component {
  padding: var(--spacing-4);
}

/* Tablet and up */
@media (min-width: 768px) {
  .component {
    padding: var(--spacing-6);
  }
}

/* Desktop and up */
@media (min-width: 1024px) {
  .component {
    padding: var(--spacing-8);
  }
}
```

---

## 🎨 Color Contrast Checker

When in doubt:

- **White on Masitee Blue**: ✅ 4.6:1 (AA Large)
- **Cello Navy on White**: ✅ 11.5:1 (AAA)
- **White on Persian Green**: ✅ 4.1:1 (AA Large)

Use [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/) for custom combinations.

---

## 🚨 When You Get Stuck

1. **Check the full design system**: `docs/MARCH_HORIZON_DESIGN_SYSTEM.md`
2. **Look at existing pages**: Multi-Vertical Management is the reference
3. **Search for similar components**: Likely already documented
4. **Follow the patterns**: Light/dark mode, spacing, transitions

---

## 📚 Full Documentation Links

- **Complete Design System**: `docs/MARCH_HORIZON_DESIGN_SYSTEM.md`
- **Light/Dark Mode Guide**: `docs/ISSUE_27_LIGHT_DARK_MODE_STYLING_GUIDE.md`
- **Completion Summary**: `docs/ISSUE_27_COMPLETION_SUMMARY.md`
- **Issue Tracker**: `ISSUES_TRACKER.md`

---

## 💡 Pro Tips

1. **Use CSS Variables**: Never hardcode colors or spacing
2. **Test Both Themes**: Toggle with `document.body.classList.toggle('dark-theme')`
3. **Keep It Consistent**: Follow the established patterns
4. **Use the Spacing Scale**: Stick to multiples of 4px
5. **Add Transitions**: Makes everything feel smoother
6. **Think Mobile First**: Start small, enhance for larger screens

---

**You're now ready to build with March Horizon!** 🎉

Remember: When in doubt, check the full design system documentation. Every component, color, spacing, and pattern is documented there.
