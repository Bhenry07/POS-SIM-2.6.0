# POS-Sim-UI Internal Wiki

Welcome to the POS-Sim-UI Internal Wiki! This comprehensive documentation covers all aspects of the POS-Sim-UI platform.

## 📖 Available Pages

### Core Documentation (Complete)

- **[Overview](index.html)** - Introduction and quick start guide
- **[Technology Stack](technology.html)** - Languages, frameworks, and dependencies
- **[System Requirements](requirements.html)** - Hardware, software, and network requirements
- **[Architecture](architecture.html)** - System design and component overview
- **[Features](features.html)** - Comprehensive feature list and capabilities
- **[Deployment](deployment.html)** - Installation and deployment guides
- **[Troubleshooting](troubleshooting.html)** - Common issues and solutions

### Developer Documentation (Complete)

- **[Services Architecture](SERVICES.md)** - Complete service documentation with responsibilities, endpoints, and troubleshooting
- **[API Reference](API_REFERENCE.md)** - Full REST API documentation with examples and best practices
- **[Development Guide](DEVELOPMENT.md)** - Developer onboarding, coding standards, testing, and deployment

### 🆕 Recent Updates (v2.0.3 - December 2025)

- **[Quick Reference Guide v2.0.3](QUICK_REFERENCE_v2.0.3.md)** - Fast access guide to all new features

  - What's new summary
  - API endpoint quick reference
  - Fixed issues at a glance
  - Performance metrics
  - Testing checklist

- **[Recent Updates & Changes](RECENT_UPDATES.md)** - Comprehensive documentation of all v2.0.3 changes

  - Critical bug fixes (server freeze, performance)
  - New video upload feature
  - API endpoint additions
  - UI/UX improvements
  - Performance metrics and benchmarks
  - Dependencies and deployment notes

- **[Architecture Diagrams](ARCHITECTURE_DIAGRAMS.md)** - Visual architecture documentation

  - Logging system evolution (3 phases)
  - Thread-safe rotation mechanism
  - Handler caching system
  - Video upload flow diagrams
  - API request flow visualization
  - System shutdown sequence
  - Route conflict resolution
  - Performance comparison charts

- **[Visual Troubleshooting Guide](VISUAL_TROUBLESHOOTING.md)** - Step-by-step problem solving

  - Server freeze diagnosis and solutions
  - Performance problem identification
  - Upload failure debugging
  - API 404 error resolution
  - Logging issue fixes
  - Service status problems
  - Quick reference decision tree

- **[Feature Showcase: Video Upload](FEATURE_SHOWCASE_VIDEO_UPLOAD.md)** - Complete video upload feature guide
  - User interface walkthrough
  - Step-by-step user workflow
  - Technical implementation details
  - Validation rules and security
  - Code examples (JavaScript, Python, cURL)
  - Performance optimization tips
  - Best practices

### Additional Pages (Stubs - Need Content)

- **[Authentication](authentication.html)** - User authentication and security details
- **[Multi-Vertical Support](verticals.html)** - Banking, QSR, and Retail configurations
- **[RTSP Streaming](rtsp.html)** - Video streaming setup and management

## 🎨 Design

The wiki uses a custom design with:

- **Fixed sidebar navigation** for easy page access
- **Responsive layout** that works on desktop, tablet, and mobile
- **Modern UI** with cards, grids, and visual hierarchy
- **Color-coded sections** for different content types
- **Screenshot placeholders** throughout for you to add images

## 📷 Adding Screenshots

Throughout the wiki, you'll find placeholder boxes like this:

```html
<div class="screenshot-placeholder">
  <div class="placeholder-box">
    <p>📷 Dashboard Screenshot</p>
    <small>Add main dashboard screenshot here</small>
  </div>
</div>
```

To add your screenshots:

1. Take screenshots of the relevant application screens
2. Save images in a new `docs/wiki/images/` directory
3. Replace the placeholder div with an img tag:

```html
<div class="screenshot">
  <img src="images/dashboard.png" alt="Dashboard Screenshot" />
  <p class="caption">Main Dashboard View</p>
</div>
```

4. Add this CSS to `styles.css` if needed:

```css
.screenshot {
  margin: 30px 0;
  text-align: center;
}

.screenshot img {
  max-width: 100%;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  border: 1px solid #ddd;
}

.screenshot .caption {
  margin-top: 10px;
  font-size: 14px;
  color: #666;
  font-style: italic;
}
```

## 📝 Recommended Screenshots

### Overview Page (index.html)

- Main dashboard after login
- Application homepage showing navigation

### Technology Stack Page (technology.html)

- UI components showcase
- Design system examples

### System Requirements Page (requirements.html)

- System monitor showing resource usage
- Multi-stream video grid

### Architecture Page (architecture.html)

- High-level architecture diagram (create using draw.io or similar)
- Component interaction sequence diagram
- Data flow diagram

### Features Page (features.html)

- Vertical selection interface
- Transaction generation dashboard
- Analytics dashboard with charts
- Video stream grid layout
- UI component gallery

### Deployment Page (deployment.html)

- Deployment architecture diagram
- Production infrastructure layout

### Troubleshooting Page (troubleshooting.html)

- Debug console examples
- Log viewer interface

## 🚀 Viewing the Wiki

### Option 1: Open Locally

Simply open `index.html` in your web browser:

```bash
# Windows
start docs/wiki/index.html

# Mac
open docs/wiki/index.html

# Linux
xdg-open docs/wiki/index.html
```

### Option 2: Use a Local Web Server

For better performance and to avoid CORS issues:

```bash
# Python 3
cd docs/wiki
python -m http.server 8080

# Then open: http://localhost:8080
```

### Option 3: Integrate with Application

Add wiki links to your application's navigation menu pointing to `/docs/wiki/index.html`

## 📋 Completing the Wiki

### Priority Tasks

1. **Add Screenshots** (High Priority)

   - Take screenshots of all major features
   - Replace placeholder boxes with actual images
   - Ensure images are clear and well-cropped

2. **Create Stub Pages** (Medium Priority)

   - Complete authentication.html
   - Complete verticals.html
   - Complete rtsp.html
   - Complete api.html

3. **Create Diagrams** (Medium Priority)

   - Architecture diagram
   - Data flow diagram
   - Sequence diagrams
   - Network topology

4. **Review and Update** (Low Priority)
   - Verify all information is accurate
   - Update version numbers
   - Add any missing details
   - Fix typos and formatting

### Creating Stub Pages

Use the existing pages as templates. Here's a basic structure:

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Page Title - POS-Sim-UI Wiki</title>
    <link rel="stylesheet" href="styles.css" />
  </head>
  <body>
    <div class="container">
      <nav class="sidebar">
        <!-- Copy sidebar from another page -->
      </nav>

      <main class="content">
        <header>
          <h1>Page Title</h1>
          <p class="subtitle">Subtitle Here</p>
        </header>

        <section>
          <h2>Section Title</h2>
          <p>Content here...</p>
        </section>

        <footer>
          <p>
            Last Updated: November 2025 | <a href="index.html">Back to Home</a>
          </p>
        </footer>
      </main>
    </div>
  </body>
</html>
```

## 🎨 Styling Guidelines

The wiki uses a consistent design system:

### Colors

- **Primary:** `#1a73e8` (Blue) - Main actions, headers
- **Secondary:** `#34a853` (Green) - Success, positive actions
- **Danger:** `#ea4335` (Red) - Errors, critical items
- **Warning:** `#fbbc04` (Yellow) - Warnings, cautions

### Components

- **Cards:** Use `.info-card`, `.tech-card`, `.feature-card` classes
- **Code Blocks:** Use `.code-block` with `<pre><code>` inside
- **Notes:** Use `.note` for info boxes, `.warning-box` for warnings
- **Tables:** Use `.req-table` for requirement tables

## 📚 Additional Resources

- **Main Project Docs:** `../` (parent directory)
- **GitHub Repository:** https://github.com/Bhenry07/pos-sim-ui
- **Issue Tracker:** https://github.com/Bhenry07/pos-sim-ui/issues

## ✅ Completion Checklist

- [x] Create wiki structure
- [x] Complete index.html (Overview)
- [x] Complete technology.html (Technology Stack)
- [x] Complete requirements.html (System Requirements)
- [x] Complete architecture.html (Architecture)
- [x] Complete features.html (Features)
- [x] Complete deployment.html (Deployment)
- [x] Complete troubleshooting.html (Troubleshooting)
- [x] Create styles.css
- [ ] Add screenshots to all pages
- [ ] Create authentication.html
- [ ] Create verticals.html
- [ ] Create rtsp.html
- [ ] Create api.html
- [ ] Create architecture diagrams
- [ ] Create data flow diagrams
- [ ] Review all content for accuracy
- [ ] Test all internal links
- [ ] Test responsive design on mobile/tablet

## 🤝 Contributing

When updating the wiki:

1. Maintain consistent formatting and style
2. Update the "Last Updated" date in footers
3. Test all changes in multiple browsers
4. Ensure responsive design works
5. Keep navigation menu consistent across all pages

---

**Last Updated:** November 2025  
**Version:** 2.0.0  
**Status:** 70% Complete
