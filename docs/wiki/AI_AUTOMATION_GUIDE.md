# AI & Automation Guide for Wiki Completion

This guide explains how to use AI tools and automation to complete the POS-Sim-UI wiki with screenshots and diagrams.

---

## 📸 Part 1: Automated Screenshots

I've created a Python script that can automatically capture screenshots of your running application.

### Method A: Fully Automated (Recommended)

**Prerequisites:**
```bash
# Install required packages
pip install selenium
pip install playwright
playwright install chromium  # For Playwright option
```

**Usage:**
```bash
cd docs/wiki
python capture_screenshots.py
```

**What it does:**
- Automatically opens your application in a browser
- Navigates to each page
- Captures high-quality screenshots
- Saves them to `images/` directory
- Names them appropriately for the wiki

**Pages it captures:**
1. login.png - Login screen
2. dashboard.png - Main dashboard
3. transactions.png - Transaction generation interface
4. streams.png - Video streaming grid
5. analytics.png - Analytics dashboard
6. settings.png - Settings page
7. verticals.png - Vertical selection
8. api-docs.png - Swagger API documentation

### Method B: Semi-Automated (If Method A has issues)

The script includes a manual helper mode:
```bash
python capture_screenshots.py
# Choose option 3 (Manual helper)
```

- Navigate to each page manually
- Press F12 to capture
- Script automatically saves with correct names

### Method C: Windows Built-in Tools

**Snipping Tool (Windows 11):**
```bash
# Press: Windows Key + Shift + S
# Or: Launch "Snipping Tool" app
```
Features:
- Rectangular snip
- Window snip
- Full-screen snip
- Automatic save to clipboard

**Game Bar (for video captures):**
```bash
# Press: Windows Key + G
# Click camera icon for screenshot
```

---

## 📐 Part 2: AI-Generated Diagrams

I've created a script that generates professional diagrams using Mermaid (AI-friendly diagram language).

### Quick Start:

```bash
cd docs/wiki
python generate_diagrams.py
```

**What it creates:**
- Architecture diagram
- Authentication flow (sequence diagram)
- Transaction data flow
- RTSP streaming architecture  
- System components diagram
- Network topology

### Output Formats:

1. **`.mmd` files** - Mermaid source (text-based, editable)
2. **`.html` files** - Instant browser viewers
3. **`.png` files** - Export from HTML or use CLI

### Converting to Images:

**Option 1: Browser Export (Easiest)**
```bash
# Open the HTML file
start images/diagrams/architecture.html

# Right-click on diagram → Save Image As...
# Save as: architecture.png
```

**Option 2: Online Converter (No Installation)**
1. Open https://mermaid.live/
2. Copy content from `.mmd` file
3. Paste into editor
4. Click "Export" → PNG/SVG
5. Download and save to `images/diagrams/`

**Option 3: Command Line (Professional)**
```bash
# Install Mermaid CLI
npm install -g @mermaid-js/mermaid-cli

# Convert single diagram
mmdc -i images/diagrams/architecture.mmd -o images/diagrams/architecture.png

# Convert all diagrams (PowerShell)
cd images/diagrams
Get-ChildItem *.mmd | ForEach-Object { mmdc -i $_.Name -o "$($_.BaseName).png" }
```

**Option 4: VS Code Extension**
1. Install extension: "Markdown Preview Mermaid Support"
2. Create test.md file with:
   ```markdown
   ```mermaid
   [paste diagram content here]
   ```
   ```
3. Preview will show rendered diagram
4. Right-click → Copy Image

---

## 🤖 Part 3: AI Tools for Diagram Creation

### Tool 1: ChatGPT / Claude (Text → Mermaid)

**Prompt Template:**
```
Create a Mermaid diagram for [description].

Context: POS-Sim-UI is a FastAPI application that...
[paste relevant context]

Please create a [flowchart/sequence/architecture] diagram showing:
1. [Component 1]
2. [Component 2]
3. [Data flow]

Format: Mermaid syntax
```

**Example:**
```
Create a Mermaid sequence diagram showing the authentication flow for POS-Sim-UI:
1. User enters credentials
2. Server validates with database
3. JWT token is generated
4. Token stored in httpOnly cookie
5. User redirected to dashboard
```

ChatGPT will output valid Mermaid code you can paste into a `.mmd` file.

### Tool 2: Eraser.io (AI Diagram Generator)

**Website:** https://www.eraser.io/

**Features:**
- Type in plain English
- AI generates diagrams
- Export as PNG/SVG/PDF
- Free tier available

**Example prompt:**
```
Create an architecture diagram for a Python FastAPI application with:
- Frontend: HTML/JavaScript
- Backend: FastAPI REST API
- Database: SQLite/PostgreSQL
- External: MediaMTX RTSP server
Show the data flow and connections
```

### Tool 3: Diagrams.net (draw.io)

**Website:** https://app.diagrams.net/

**Features:**
- Free, web-based
- Massive template library
- Professional-looking diagrams
- Export as PNG/SVG/PDF

**Quick start:**
1. Visit https://app.diagrams.net/
2. Choose "Create New Diagram"
3. Select template (Network, Cloud Architecture, etc.)
4. Drag and drop components
5. Export as PNG

### Tool 4: Miro AI (Collaborative)

**Website:** https://miro.com/

**Features:**
- AI-powered diagramming
- Team collaboration
- Templates for architecture diagrams
- Free tier available

### Tool 5: Lucidchart

**Website:** https://www.lucidchart.com/

**Features:**
- Professional diagram tool
- AI suggestions
- Cloud architecture templates
- Export to PNG/PDF

---

## 🎨 Part 4: Enhancing Screenshots with AI

### Tool 1: Remove.bg (Background Removal)

**Website:** https://www.remove.bg/

**Use case:** Clean up screenshots by removing backgrounds
```
1. Upload screenshot
2. AI removes background
3. Download cleaned image
```

### Tool 2: Canva (Image Enhancement)

**Website:** https://www.canva.com/

**Use case:** Add annotations, arrows, highlights to screenshots
- Free account
- Drag-and-drop interface
- Add text, shapes, highlights
- Export as PNG

### Tool 3: Figma (Design Tool)

**Website:** https://www.figma.com/

**Use case:** Create mockups or enhance existing screenshots
- Free for personal use
- Professional design tools
- Export at any resolution

---

## 📝 Part 5: Using the Generated Content

### Step 1: Run the Scripts

```bash
cd "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live\docs\wiki"

# Generate diagrams
python generate_diagrams.py

# Capture screenshots (make sure app is running on localhost:8090)
python capture_screenshots.py
```

### Step 2: Convert Diagrams to PNG

Choose one method:

**A. Browser Export:**
```bash
# Open HTML files
start images/diagrams/architecture.html
start images/diagrams/auth_flow.html
# etc...

# Right-click each diagram → Save Image As... → PNG
```

**B. Mermaid CLI:**
```bash
npm install -g @mermaid-js/mermaid-cli
cd images/diagrams
mmdc -i architecture.mmd -o architecture.png
mmdc -i auth_flow.mmd -o auth_flow.png
# ... repeat for each diagram
```

**C. Online Converter:**
1. Open https://mermaid.live/
2. Paste content from each `.mmd` file
3. Export as PNG
4. Save to `images/diagrams/`

### Step 3: Update Wiki Pages

Replace placeholder divs with actual images:

**Before (placeholder):**
```html
<div class="screenshot-placeholder">
    <div class="placeholder-box">
        <p>📷 Dashboard Screenshot</p>
        <small>Add main dashboard screenshot here</small>
    </div>
</div>
```

**After (real image):**
```html
<div class="screenshot">
    <img src="images/dashboard.png" 
         alt="Main Dashboard" 
         style="max-width: 100%; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
    <p style="text-align: center; margin-top: 10px; font-size: 14px; color: #666;">
        <em>Main Dashboard View</em>
    </p>
</div>
```

### Step 4: Add Diagrams to Architecture Page

In `architecture.html`, replace placeholder with:

```html
<h3>System Architecture Diagram</h3>
<img src="images/diagrams/architecture.png" 
     alt="System Architecture" 
     style="max-width: 100%; margin: 20px 0; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">

<h3>Authentication Flow</h3>
<img src="images/diagrams/auth_flow.png" 
     alt="Authentication Flow" 
     style="max-width: 100%; margin: 20px 0; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
```

---

## 🚀 Quick Win: 10-Minute Setup

**Fastest path to complete wiki:**

```bash
# 1. Generate diagrams (2 minutes)
cd docs/wiki
python generate_diagrams.py

# 2. Open HTML viewers and export (3 minutes)
start images/diagrams/architecture.html
# Right-click → Save Image As... → PNG
# Repeat for each diagram

# 3. Capture screenshots (5 minutes)
# Make sure app is running: http://localhost:8090
python capture_screenshots.py
# Choose option 1 or 2
```

**Result:** All screenshots and diagrams ready to embed!

---

## 📊 Diagram Specifications

### Recommended Sizes:
- **Architecture diagrams:** 1920x1080 or 1600x900
- **Flow diagrams:** 1400x800
- **Screenshots:** 1920x1080 (full screen)
- **UI screenshots:** 1600x900 (browser content area)

### File Formats:
- **PNG** - Best for screenshots (use for wiki)
- **SVG** - Best for diagrams (scalable, but larger file)
- **JPEG** - Use if file size is concern (lossy)

### Optimization:
```bash
# Install ImageMagick
# Then optimize PNGs:
mogrify -strip -resize 1920x1080 -quality 85 *.png
```

---

## 🎯 Completion Checklist

### Screenshots Needed (8):
- [ ] login.png
- [ ] dashboard.png
- [ ] transactions.png
- [ ] streams.png
- [ ] analytics.png
- [ ] settings.png
- [ ] verticals.png
- [ ] api-docs.png

### Diagrams Needed (6):
- [ ] architecture.png
- [ ] auth_flow.png
- [ ] transaction_flow.png
- [ ] rtsp_architecture.png
- [ ] system_components.png
- [ ] network_topology.png

### Wiki Pages to Update:
- [ ] index.html (add dashboard screenshot)
- [ ] technology.html (add UI components screenshot)
- [ ] requirements.html (add system monitor screenshot)
- [ ] architecture.html (add all diagrams)
- [ ] features.html (add feature screenshots)
- [ ] deployment.html (add deployment diagram)
- [ ] authentication.html (add login screen, auth flow)
- [ ] troubleshooting.html (add debug console)

---

## 💡 Pro Tips

1. **Consistent Resolution:** Take all screenshots at same resolution (1920x1080)

2. **Clean Browser:** Close unnecessary tabs, bookmarks bar for cleaner screenshots

3. **Zoom Level:** Use 100% browser zoom for accurate representation

4. **Timing:** Take screenshots during "golden state" (sample data loaded, no errors)

5. **Annotations:** Use Canva or Figma to add arrows/highlights if needed

6. **File Naming:** Use descriptive names matching placeholder locations

7. **Quality Check:** View wiki after adding images to ensure proper display

8. **Mobile Test:** Check how images look on mobile (responsive)

9. **File Size:** Keep images under 500KB for fast loading

10. **Alt Text:** Always add descriptive alt text for accessibility

---

## 🆘 Troubleshooting

### Issue: Screenshot script fails
**Solution:** 
- Make sure application is running on localhost:8090
- Install selenium/playwright correctly
- Try manual helper mode (option 3)
- Use Windows Snipping Tool as fallback

### Issue: Mermaid diagrams won't convert
**Solution:**
- Use browser export method (easiest)
- Try online converter at mermaid.live
- Check Node.js is installed for CLI method

### Issue: Images too large
**Solution:**
```bash
# Resize with PowerShell
Add-Type -AssemblyName System.Drawing
$img = [System.Drawing.Image]::FromFile("image.png")
$scaled = New-Object System.Drawing.Bitmap($img, 1600, 900)
$scaled.Save("image_resized.png")
```

### Issue: Need to edit diagrams
**Solution:**
- Edit `.mmd` files with any text editor
- Mermaid syntax guide: https://mermaid.js.org/
- Use mermaid.live for live preview while editing

---

## 📚 Additional Resources

### Mermaid Documentation:
- Official docs: https://mermaid.js.org/
- Examples: https://mermaid.js.org/syntax/examples.html
- Live editor: https://mermaid.live/

### Diagram Tools:
- Draw.io: https://app.diagrams.net/
- Eraser.io: https://www.eraser.io/
- Lucidchart: https://www.lucidchart.com/
- Miro: https://miro.com/

### Screenshot Tools:
- Selenium: https://www.selenium.dev/
- Playwright: https://playwright.dev/
- ShareX (Windows): https://getsharex.com/

### Image Editing:
- Canva: https://www.canva.com/
- Figma: https://www.figma.com/
- GIMP (free Photoshop): https://www.gimp.org/

---

**Created:** November 24, 2025  
**Status:** Ready to use  
**Support:** Check README.md for additional help
