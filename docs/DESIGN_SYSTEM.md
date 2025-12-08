# POS-Sim-UI Design System Documentation

**Version:** 1.0  
**Last Updated:** December 5, 2025  
**Brand:** March Networks/March Horizon

---

## Table of Contents

1. [Color Palette](#color-palette)
2. [Typography](#typography)
3. [Spacing & Layout](#spacing--layout)
4. [Components](#components)
5. [Animations & Transitions](#animations--transitions)
6. [Dark/Light Theme](#darklight-theme)
7. [Responsive Design](#responsive-design)

---

## Color Palette

### Primary Brand Colors (March Networks)

```css
--masitee-blue: #0067AB     /* Primary brand blue */
--cello-navy: #283762        /* Secondary brand navy */
--charcoal-grey: #36393B     /* Neutral charcoal */
--cyan: #00AEEF              /* Accent cyan/bright blue */
--persian-green: #1F9987     /* Accent teal/green */
--amber: #FFC40C             /* Warning/highlight amber */
--red-orange: #DD1C1A        /* Error/danger red */
```

### Semantic Colors

#### Success (Green)

- **Primary:** `#56ab2f` (Green base)
- **Light:** `#a8e063` (Light green)
- **Accent:** `#7dd956` (Medium green)
- **Gradient:** `linear-gradient(135deg, #56ab2f 0%, #a8e063 50%, #7dd956 100%)`

#### Danger (Red)

- **Primary:** `#eb3349` (Red base)
- **Light:** `#f45c43` (Orange-red)
- **Accent:** `#ff6b6b` (Light red)
- **Gradient:** `linear-gradient(135deg, #eb3349 0%, #f45c43 50%, #ff6b6b 100%)`

#### Warning (Yellow/Orange)

- **Primary:** `#f2994a` (Orange)
- **Light:** `#f2c94c` (Yellow-orange)
- **Accent:** `#ffd93d` (Bright yellow)
- **Gradient:** `linear-gradient(135deg, #f2994a 0%, #f2c94c 50%, #ffd93d 100%)`
- **Text on warning:** `#1a2a3a` (Dark text for contrast)

#### Info (Cyan/Blue)

- **Primary:** `#1fa2ff` (Bright blue)
- **Light:** `#12d8fa` (Cyan)
- **Accent:** `#a6ffff` (Light cyan)
- **Gradient:** `linear-gradient(135deg, #1fa2ff 0%, #12d8fa 50%, #a6ffff 100%)`

#### Secondary (Gray)

- **Primary:** `#3a3a3a` (Dark gray)
- **Medium:** `#5a5a5a` (Medium gray)
- **Light:** `#787878` (Light gray)
- **Gradient:** `linear-gradient(135deg, #3a3a3a 0%, #5a5a5a 50%, #787878 100%)`

### Background Colors

#### Dark Theme (Default)

- **Body Background:** `#0a0e27` (Deep navy/black)
- **Card Background:** `rgba(255, 255, 255, 0.03)` with `backdrop-filter: blur(20px)`
- **Navbar Background:** `rgba(15, 23, 42, 0.85)` with `backdrop-filter: blur(30px)`
- **Overlay Gradients:**
  - `radial-gradient(circle at 20% 50%, rgba(0, 103, 171, 0.2), transparent 50%)`
  - `radial-gradient(circle at 80% 80%, rgba(40, 55, 98, 0.3), transparent 50%)`
  - `radial-gradient(circle at 40% 20%, rgba(31, 153, 135, 0.2), transparent 50%)`

#### Light Theme (Sidebar Layout)

- **Body Background:** `#f5f7fa` (Light blue-gray)
- **Card Background:** `#ffffff` (White)
- **Sidebar Background:** `#ffffff` (White)
- **Border Color:** `#e5e7eb` (Light gray)
- **Hover Background:** `#f9fafb` (Very light gray)

### Text Colors

#### Dark Theme

- **Primary Text:** `#ffffff` (White)
- **Secondary Text:** `rgba(255, 255, 255, 0.9)` (90% white)
- **Tertiary Text:** `rgba(255, 255, 255, 0.8)` (80% white)
- **Muted Text:** `rgba(255, 255, 255, 0.7)` (70% white)

#### Light Theme

- **Primary Text:** `#2c3e50` (Dark blue-gray)
- **Secondary Text:** `#6b7280` (Medium gray)
- **Form Text:** `#1e293b` (Slate)
- **Placeholder:** `#64748b` (Gray-blue)
- **Label Text:** `#374151` (Dark gray)

### Border & Shadow Colors

- **Border Default:** `rgba(255, 255, 255, 0.1)` (Dark theme)
- **Border Light:** `#e2e8f0` (Light theme)
- **Border Hover:** `rgba(0, 103, 171, 0.4)`
- **Shadow Light:** `0 4px 24px rgba(0, 0, 0, 0.4)`
- **Shadow Heavy:** `0 8px 32px rgba(0, 0, 0, 0.3)`
- **Shadow Inset:** `inset 0 -2px 4px rgba(0, 0, 0, 0.2)`

---

## Typography

### Font Family

```css
Primary: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif
Import: @import url("https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap");
```

### Font Weights

- **Light:** 300
- **Regular:** 400
- **Medium:** 500
- **Semibold:** 600
- **Bold:** 700
- **Extra Bold:** 800

### Font Sizes

#### Headings

- **h1:** Varies by context, typically `2.5rem` - `3rem`
- **h2:** Typically `2rem` - `2.5rem`
- **h3:** Typically `1.5rem` - `2rem`
- **h4:** Typically `1.25rem` - `1.5rem`
- **h5:** Typically `1.125rem`
- **h6:** Typically `1rem`

#### Body Text

- **Base:** `0.95rem` (forms and inputs)
- **Regular:** `1rem` (standard body)
- **Small:** `0.875rem` (toast messages, secondary text)
- **Extra Small:** `0.75rem` (btn-xs, fine print)
- **Large:** `1.125rem` (emphasized content)

#### Brand/Logo

- **Navbar Brand:** `1.5rem`, weight `700`
- **Sidebar Brand:** `1.5rem`, weight `800`
- **Brand Icon:** `1.75rem`

### Letter Spacing

- **Default:** `0.02em` (buttons, some headings)
- **Tight:** `-0.5px` (navbar brand, large headings)
- **Normal:** default (body text)

### Line Height

- **Tight:** `1` (icons, buttons)
- **Normal:** `1.5` (body text)
- **Relaxed:** `1.75` (long-form content)

### Text Shadows

- **Navbar Brand:** `0 2px 4px rgba(0, 0, 0, 0.3)`
- **Stats Cards:** `0 2px 4px rgba(0, 0, 0, 0.3)`
- **Large Text:** `0 2px 8px rgba(0, 0, 0, 0.3)`

---

## Spacing & Layout

### Padding Scale

- **xs:** `0.35rem` (btn-xs)
- **sm:** `0.5rem` (btn-sm, compact elements)
- **md:** `0.75rem` (buttons, standard padding)
- **lg:** `1rem` (nav links, card sections)
- **xl:** `1.25rem` (card headers, forms)
- **2xl:** `1.5rem` (card body, nav sections)
- **3xl:** `1.75rem` (buttons, emphasized padding)
- **4xl:** `2rem` (main container, sidebar header)

### Margin Scale

- **sm:** `0.25rem` - `0.5rem` (tight spacing)
- **md:** `0.75rem` (card titles)
- **lg:** `2rem` (container margins, nav sections)

### Border Radius

- **Small:** `8px` (btn-xs, small elements)
- **Medium:** `12px` (buttons, inputs, dropdowns, toast close button)
- **Large:** `20px` (cards)
- **Circle:** `50%` (toast icons, round elements)

### Container Widths

- **Sidebar:** `280px` (fixed)
- **Toast Min Width:** `350px`
- **Toast Max Width:** `500px`

### Z-Index Layers

- **Base:** `0` (background overlays)
- **Content:** `1` (main container, cards)
- **Navbar:** `1000`
- **Sidebar:** `1000`
- **Dev Banner:** `9998`
- **Toast:** `9999` (highest)

---

## Components

### Buttons

#### Primary Button

```css
background: linear-gradient(135deg, #0067ab 0%, #00aeef 50%, #1f9987 100%);
background-size: 200% 100%;
background-position: 0% 0%;
color: #ffffff;
border: none;
border-radius: 12px;
font-weight: 600;
padding: 0.75rem 1.75rem;
box-shadow: 0 4px 20px rgba(0, 103, 171, 0.4), inset 0 -2px 4px rgba(0, 0, 0, 0.2);
transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
```

**Hover State:**

- `transform: translateY(-3px)`
- `box-shadow: 0 8px 28px rgba(0, 103, 171, 0.5)`
- `background-position: 100% 0%`

#### Button Sizes

- **Default:** `0.75rem 1.75rem`
- **Small (btn-sm):** `0.5rem 1.25rem`, font-size `0.875rem`
- **Extra Small (btn-xs):** `0.35rem 0.75rem`, font-size `0.75rem`, border-radius `8px`

#### Button States

- **Disabled:** `opacity: 0.5`, `cursor: not-allowed`
- **Active:** `transform: translateY(0)`

#### Outline Buttons

```css
background: rgba(255, 255, 255, 0.03);
backdrop-filter: blur(10px);
border: 2px solid [color];
box-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
```

### Cards

#### Default Card

```css
background: rgba(255, 255, 255, 0.03);
backdrop-filter: blur(20px);
border: 1px solid rgba(255, 255, 255, 0.1);
border-radius: 20px;
box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3), 0 0 0 1px rgba(255, 255, 255, 0.05),
  inset 0 0 0 1px rgba(255, 255, 255, 0.03);
color: #ffffff;
transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
```

**Hover State:**

- `transform: translateY(-6px)`
- `box-shadow: 0 16px 48px rgba(0, 0, 0, 0.4), 0 0 0 1px rgba(0, 103, 171, 0.3)`
- `border-color: rgba(0, 103, 171, 0.4)`
- Sliding light effect (shimmer)

#### Card Header

```css
background: linear-gradient(
  135deg,
  rgba(0, 103, 171, 0.1) 0%,
  rgba(40, 55, 98, 0.05) 100%
);
border-bottom: 1px solid rgba(255, 255, 255, 0.1);
font-weight: 600;
padding: 1.25rem 1.5rem;
border-radius: 20px 20px 0 0;
```

**Hover Effect:** Bottom gradient line appears

#### Card Body

```css
padding: 1.5rem;
```

### Forms

#### Input Fields (Light Theme)

```css
background: #ffffff;
border: 2px solid #e2e8f0;
border-radius: 12px;
color: #1e293b;
padding: 0.875rem 1.25rem;
font-size: 0.95rem;
box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
```

**Focus State:**

```css
border-color: #0067ab;
box-shadow: 0 0 0 4px rgba(0, 103, 171, 0.1), 0 1px 3px rgba(0, 0, 0, 0.1),
  0 4px 12px rgba(0, 103, 171, 0.2);
transform: translateY(-1px);
```

**Placeholder:**

- Color: `#64748b`
- Font-weight: `400`

#### Form Labels

```css
color: #374151;
font-weight: 500;
margin-bottom: 0.5rem;
```

### Toast Notifications

#### Container

```css
position: fixed;
top: -200px; /* hidden state */
left: 50%;
transform: translateX(-50%);
min-width: 350px;
max-width: 500px;
background: rgba(15, 23, 42, 0.95);
backdrop-filter: blur(20px);
border: 1px solid rgba(255, 255, 255, 0.2);
border-radius: 12px;
padding: 1rem 1.5rem;
box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5);
transition: top 0.4s cubic-bezier(0.4, 0, 0.2, 1);
z-index: 9999;
opacity: 0;
```

**Show State:**

- `top: 20px`
- `opacity: 1`

#### Toast Icon

```css
font-size: 1.5rem;
width: 32px;
height: 32px;
border-radius: 50%;
display: flex;
align-items: center;
justify-content: center;
```

**Success Icon:**
`background: linear-gradient(135deg, #56ab2f 0%, #a8e063 100%);`

**Error Icon:**
`background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);`

**Warning Icon:**
`background: linear-gradient(135deg, #f2994a 0%, #f2c94c 100%);`
`color: #1a2a3a;` (dark text)

**Info Icon:**
`background: linear-gradient(135deg, #1fa2ff 0%, #12d8fa 100%);`

#### Toast Content

- **Title:** font-weight `600`, font-size `1rem`, color `#ffffff`
- **Message:** font-size `0.875rem`, color `rgba(255, 255, 255, 0.9)`

#### Toast Close Button

```css
background: transparent;
border: none;
color: rgba(255, 255, 255, 0.7);
font-size: 1.5rem;
width: 24px;
height: 24px;
border-radius: 4px;
transition: all 0.2s ease;
```

**Hover:**

- `background: rgba(255, 255, 255, 0.1)`
- `color: #ffffff`

### Navbar

#### Main Navbar

```css
background: rgba(15, 23, 42, 0.85);
backdrop-filter: blur(30px);
border-bottom: 1px solid rgba(0, 103, 171, 0.2);
box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4), inset 0 -1px 0 rgba(255, 255, 255, 0.05);
z-index: 1000;
```

**Bottom Gradient Line:**
`background: linear-gradient(90deg, transparent 0%, rgba(0, 103, 171, 0.5) 50%, transparent 100%);`

#### Nav Links

```css
color: rgba(255, 255, 255, 0.8);
font-weight: 500;
padding: 0.5rem 1rem;
transition: all 0.3s ease;
```

**Hover:**

- `color: #ffffff`
- `transform: translateY(-2px)`

**Active:**

- `color: #ffffff`
- Bottom border: `2px` solid `linear-gradient(90deg, #0067AB, #00AEEF)`

#### Dropdown Menu (Light Theme)

```css
background: #ffffff;
border: 1px solid #e2e8f0;
border-radius: 12px;
box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
margin-top: 0.5rem;
```

**Dropdown Item:**

- Color: `#374151`
- Padding: `0.75rem 1.25rem`
- Hover: `background: rgba(0, 103, 171, 0.1)`, `color: #0067ab`, `transform: translateX(5px)`

#### Dropdown Menu (Dark Theme)

```css
background: rgba(15, 23, 42, 0.95);
backdrop-filter: blur(20px);
border: 1px solid rgba(0, 103, 171, 0.3);
box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
```

**Dropdown Item:**

- Color: `rgba(255, 255, 255, 0.8)`
- Hover: `background: rgba(0, 103, 171, 0.2)`, `color: #ffffff`

### Sidebar

#### Sidebar Container

```css
position: fixed;
left: 0;
top: 0;
bottom: 0;
width: 280px;
background: #ffffff;
box-shadow: 2px 0 10px rgba(0, 0, 0, 0.05);
z-index: 1000;
```

#### Sidebar Header

```css
padding: 2rem 1.5rem;
border-bottom: 1px solid #e5e7eb;
```

#### Sidebar Brand

```css
font-size: 1.5rem;
font-weight: 800;
color: #0067ab;
```

**Hover:**
`color: #00AEEF;`

#### Nav Sections

```css
margin-bottom: 2rem;
padding-bottom: 1.5rem;
border-bottom: 1px solid #e5e7eb;
```

### Development Mode Banner

```css
position: fixed;
top: 0;
left: 0;
right: 0;
background: linear-gradient(135deg, #ffc40c 0%, #ffd54f 100%);
color: #1a2a3a;
padding: 0.5rem 1rem;
text-align: center;
font-weight: 600;
font-size: 0.875rem;
z-index: 9998;
box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
display: none; /* shown when active */
```

**When Active:**

- `display: block`
- Body gets `padding-top: 40px`

---

## Animations & Transitions

### Timing Functions

- **Default:** `cubic-bezier(0.4, 0, 0.2, 1)` (ease-in-out)
- **Linear:** `linear`
- **Ease:** `ease`

### Common Transitions

- **All properties:** `all 0.3s ease` (links, hovers)
- **All properties (smooth):** `all 0.4s cubic-bezier(0.4, 0, 0.2, 1)` (buttons, cards)
- **Quick:** `all 0.2s ease` (toast close button)
- **Position:** `top 0.4s cubic-bezier(0.4, 0, 0.2, 1)` (toast)
- **Shimmer:** `left 0.6s ease` (card shimmer effect)

### Keyframe Animations

#### Gradient Pulse (Background)

```css
@keyframes gradientPulse {
  0%,
  100% {
    opacity: 1;
    transform: scale(1);
  }
  50% {
    opacity: 0.8;
    transform: scale(1.1);
  }
}
/* Duration: 15s, Timing: ease infinite */
```

#### Floating Particles (Background)

```css
@keyframes float {
  0% {
    transform: translate(0, 0);
  }
  100% {
    transform: translate(50px, 50px);
  }
}
/* Duration: 30s, Timing: linear infinite */
```

### Transform Effects

#### Hover Lifts

- **Buttons:** `translateY(-3px)`
- **Cards:** `translateY(-6px)`
- **Nav Links:** `translateY(-2px)`
- **Dropdown Items:** `translateX(5px)`
- **Inputs (focus):** `translateY(-1px)`

#### Ripple Effect (Buttons)

```css
/* Before pseudo-element expands from center on hover */
width: 0 → 300px;
height: 0 → 300px;
transition: width 0.6s ease, height 0.6s ease;
```

#### Card Shimmer (Hover)

```css
/* Before pseudo-element slides across card */
left: -100% → 100%;
transition: left 0.6s ease;
```

---

## Dark/Light Theme

### Theme Toggle Support

The application supports both dark and light themes with the following differences:

#### Dark Theme (Default - Main Pages)

- Body: `#0a0e27` (deep blue-black)
- Cards: Glass morphism with `rgba(255, 255, 255, 0.03)` and blur
- Text: White and off-white variants
- Animated gradient overlays
- Floating particle effects

#### Light Theme (Sidebar Layout Pages)

- Body: `#f5f7fa` (light blue-gray)
- Cards: Solid `#ffffff` (white)
- Text: Dark gray and blue-gray variants
- Minimal shadows
- Clean, professional appearance

#### Theme Variables (Sidebar Layout)

```css
:root {
  --text-primary: #2c3e50;
  --text-secondary: #6b7280;
  --card-bg: #ffffff;
  --border-color: #e5e7eb;
  --hover-bg: #f9fafb;
}
```

---

## Responsive Design

### Breakpoints

- **Mobile:** < 768px
- **Tablet:** 768px - 1024px
- **Desktop:** > 1024px

### Responsive Behaviors

- Sidebar: Fixed at `280px` on desktop, collapses to hamburger on mobile
- Toast: `min-width: 350px`, `max-width: 500px`, responsive to viewport
- Container: Fluid with `padding: 2rem`, adjusts on mobile
- Typography: Scales down on smaller screens

### Viewport Considerations

- `overflow-x: hidden` on body
- Fixed positioning for navbar, sidebar, toast, dev banner
- Z-index layering ensures proper stacking

---

## Icon System

### Icon Library

- **Bootstrap Icons:** v1.11.1
- **CDN:** `https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css`

### Common Icons

- **Success:** `bi-check-circle-fill`
- **Error:** `bi-exclamation-triangle-fill`
- **Warning:** Similar to error
- **Info:** Info circle variants
- **Brand:** `bi-[specific-icon]` (e.g., `bi-box`, `bi-gear`)
- **Development:** `bi-exclamation-triangle-fill`, `bi-unlock-fill`

---

## Backdrop Effects

### Glass Morphism

```css
backdrop-filter: blur(20px); /* Cards, toast */
backdrop-filter: blur(30px); /* Navbar */
backdrop-filter: blur(10px); /* Outline buttons */
```

### Usage

- Creates frosted glass effect
- Combines with semi-transparent backgrounds
- Adds depth and modern aesthetic

---

## Box Shadows

### Shadow Hierarchy

#### Light (Subtle)

```css
box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
```

#### Medium (Default Cards)

```css
box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3), 0 0 0 1px rgba(255, 255, 255, 0.05),
  inset 0 0 0 1px rgba(255, 255, 255, 0.03);
```

#### Heavy (Hover States)

```css
box-shadow: 0 16px 48px rgba(0, 0, 0, 0.4), 0 0 0 1px rgba(0, 103, 171, 0.3),
  inset 0 0 0 1px rgba(255, 255, 255, 0.05);
```

#### Button Shadows

```css
/* Default */
box-shadow: 0 4px 20px rgba(0, 103, 171, 0.4), inset 0 -2px 4px rgba(0, 0, 0, 0.2);

/* Hover */
box-shadow: 0 8px 28px rgba(0, 103, 171, 0.5), inset 0 -2px 4px rgba(0, 0, 0, 0.2);
```

#### Focus Shadows (Inputs)

```css
box-shadow: 0 0 0 4px rgba(0, 103, 171, 0.1), 0 1px 3px rgba(0, 0, 0, 0.1),
  0 4px 12px rgba(0, 103, 171, 0.2);
```

---

## Best Practices

### Color Usage

1. **Primary brand colors** for CTAs and key interactions
2. **Semantic colors** for status indicators (success, error, warning, info)
3. **Gradients** for visual interest on buttons and key elements
4. **Transparency** with backdrop blur for modern glass effects
5. **Consistent alpha values** for depth perception

### Typography Guidelines

1. Use **Inter font family** consistently
2. **Font weights:** 500-600 for emphasis, 400 for body, 700-800 for headings
3. Maintain **sufficient contrast** (especially in light theme)
4. **Text shadows** only on dark backgrounds for depth
5. **Letter spacing** for readability on larger text

### Component Design

1. **Border radius:** Larger (20px) for cards, medium (12px) for buttons/inputs
2. **Hover states:** Always include visual feedback (lift, color shift, shadow)
3. **Transitions:** Smooth (0.3-0.4s) with cubic-bezier for polish
4. **Consistent spacing:** Use padding scale for predictable layouts
5. **Glass morphism:** Use sparingly for premium feel

### Animation Principles

1. **Subtle movements:** Small transforms (3-6px) feel natural
2. **Performance:** Use transform/opacity for GPU acceleration
3. **Duration:** 0.2-0.4s for interactions, longer for ambiance
4. **Easing:** Cubic-bezier for smooth, professional feel
5. **Purpose:** Every animation should enhance UX, not distract

### Accessibility

1. **Color contrast:** Ensure WCAG AA compliance (especially light theme)
2. **Focus indicators:** Clear, visible focus states on all interactive elements
3. **Text size:** Minimum 0.875rem (14px) for body text
4. **Touch targets:** Minimum 44x44px for mobile interactions
5. **Semantic HTML:** Use proper headings, labels, and ARIA attributes

---

## Implementation Notes

### CSS Organization

1. Global variables defined in `:root`
2. Global styles and resets
3. Component-specific styles grouped together
4. Responsive overrides at bottom
5. Utility classes for common patterns

### File Structure

- **app.css:** Main stylesheet with all global styles and components
- **custom-scrollbar.css:** Custom scrollbar styling
- **video-analytics\*.css:** Specialized styles for video analytics features
- **base.html:** Global toast and dev banner styles
- **sidebar_layout.html:** Light theme and sidebar-specific styles

### Dependencies

- **Bootstrap 5.3.3:** Base framework
- **Bootstrap Icons 1.11.1:** Icon system
- **Google Fonts (Inter):** Primary typeface

---

## Version History

**v1.0 (December 5, 2025)**

- Initial design system documentation
- Captured March Networks brand colors
- Documented all component styles
- Defined animation and transition standards
- Established light/dark theme specifications
