# POS-Sim-UI Diagrams

This directory contains architecture and flow diagrams for the POS-Sim-UI project.

## Available Diagrams

1. **architecture.mmd** - High-level system architecture
2. **auth_flow.mmd** - Authentication flow sequence diagram
3. **transaction_flow.mmd** - Transaction generation data flow
4. **rtsp_architecture.mmd** - RTSP video streaming architecture
5. **system_components.mmd** - Internal component structure
6. **network_topology.mmd** - Network layout and connections

## Viewing Diagrams

### Option 1: Browser (Easiest)
Open the corresponding `.html` file in your browser:
- architecture.html
- auth_flow.html
- transaction_flow.html
- etc.

### Option 2: Mermaid Live Editor
1. Copy content from `.mmd` file
2. Paste into https://mermaid.live/
3. Export as PNG/SVG

### Option 3: Command Line
```bash
# Install Mermaid CLI
npm install -g @mermaid-js/mermaid-cli

# Convert to PNG
mmdc -i architecture.mmd -o architecture.png

# Convert all at once (PowerShell)
Get-ChildItem *.mmd | ForEach-Object { mmdc -i $_.Name -o "$($_.BaseName).png" }
```

### Option 4: VS Code Extension
1. Install "Markdown Preview Mermaid Support" extension
2. Create a markdown file with mermaid code block
3. Preview will render the diagram

## Embedding in Wiki

Once you have PNG files, use this HTML in your wiki pages:

```html
<img src="images/diagrams/architecture.png" 
     alt="System Architecture" 
     style="max-width: 100%; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
```

## Editing Diagrams

The `.mmd` files use Mermaid syntax. Edit them with any text editor.

### Mermaid Syntax Resources:
- Documentation: https://mermaid.js.org/
- Examples: https://mermaid.js.org/syntax/examples.html
- Live Editor: https://mermaid.live/

## File Formats

- `.mmd` - Mermaid source files (text-based, editable)
- `.html` - Standalone HTML viewers with embedded diagrams
- `.png` - Exported images (create these from .mmd files)
