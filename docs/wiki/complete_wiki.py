"""
One-Click Wiki Completion Script
Generates diagrams and provides instructions for screenshots
"""

import os
import subprocess
import sys
from pathlib import Path
import webbrowser

def print_banner(text):
    """Print a nice banner"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")

def check_dependencies():
    """Check if required tools are available"""
    print("Checking dependencies...")
    
    dependencies = {
        'python': True,
        'npm': False,
        'node': False
    }
    
    # Check Python
    try:
        import sys
        print(f"✓ Python {sys.version.split()[0]} found")
    except:
        print("✗ Python not found")
        dependencies['python'] = False
    
    # Check Node/npm for Mermaid CLI
    try:
        subprocess.run(['npm', '--version'], capture_output=True, check=True)
        print("✓ npm found")
        dependencies['npm'] = True
    except:
        print("⚠ npm not found (optional - needed for Mermaid CLI)")
    
    return dependencies

def setup_directories():
    """Create necessary directories"""
    print("Setting up directories...")
    
    dirs = [
        Path('images'),
        Path('images/diagrams'),
        Path('images/screenshots')
    ]
    
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        print(f"✓ Created: {d}")

def generate_diagrams():
    """Generate all diagrams"""
    print_banner("STEP 1: Generating Diagrams")
    
    try:
        import generate_diagrams
        generate_diagrams.generate_mermaid_diagrams()
        print()
        generate_diagrams.generate_html_with_mermaid()
        print()
        generate_diagrams.create_readme()
        print("\n✅ Diagrams generated successfully!")
        return True
    except Exception as e:
        print(f"✗ Error generating diagrams: {e}")
        return False

def open_diagram_viewers():
    """Open HTML diagram viewers in browser"""
    print_banner("STEP 2: Opening Diagram Viewers")
    
    diagram_dir = Path('images/diagrams')
    html_files = list(diagram_dir.glob('*.html'))
    
    if not html_files:
        print("✗ No diagram HTML files found")
        return False
    
    print(f"Found {len(html_files)} diagrams to view\n")
    print("Opening diagrams in browser...")
    print("ACTION REQUIRED:")
    print("  1. Each diagram will open in a new tab")
    print("  2. Right-click on each diagram")
    print("  3. Select 'Save Image As...'")
    print("  4. Save as PNG with the same name\n")
    
    input("Press Enter to open diagram viewers...")
    
    for html_file in html_files:
        try:
            webbrowser.open(html_file.absolute().as_uri())
            print(f"✓ Opened: {html_file.name}")
        except Exception as e:
            print(f"✗ Could not open {html_file.name}: {e}")
    
    print("\n✅ All diagram viewers opened!")
    return True

def check_app_running():
    """Check if the POS-Sim-UI app is running"""
    import socket
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 8090))
    sock.close()
    return result == 0

def capture_screenshots_instructions():
    """Provide instructions for capturing screenshots"""
    print_banner("STEP 3: Capturing Screenshots")
    
    if not check_app_running():
        print("⚠ WARNING: Application doesn't appear to be running on localhost:8090")
        print("\nPlease start your application first:")
        print("  1. Open a terminal")
        print("  2. Navigate to project directory")
        print("  3. Run: python launcher.py")
        print("  4. Wait for 'Application startup complete'")
        print("  5. Re-run this script\n")
        
        choice = input("Continue anyway? (y/n): ").lower()
        if choice != 'y':
            return False
    else:
        print("✓ Application is running on localhost:8090\n")
    
    print("Screenshot Options:\n")
    print("A) Automated (Recommended)")
    print("   - Requires: pip install selenium")
    print("   - Runs: python capture_screenshots.py")
    print("   - Fully automatic screenshot capture\n")
    
    print("B) Manual with Snipping Tool (Windows)")
    print("   - Press: Windows + Shift + S")
    print("   - Capture each page manually")
    print("   - Save to images/ directory\n")
    
    print("C) Skip for now")
    print("   - You can capture screenshots later\n")
    
    choice = input("Choose option (A/B/C): ").upper()
    
    if choice == 'A':
        print("\nAttempting automated screenshot capture...")
        try:
            import capture_screenshots
            # Run the selenium capture
            print("Starting automated capture in 3 seconds...")
            import time
            time.sleep(3)
            capture_screenshots.capture_with_selenium()
            return True
        except ImportError:
            print("\n✗ selenium not installed")
            print("Install with: pip install selenium")
            print("Then run: python capture_screenshots.py")
            return False
        except Exception as e:
            print(f"\n✗ Error: {e}")
            print("Try manual method or run: python capture_screenshots.py")
            return False
    
    elif choice == 'B':
        print("\nManual Screenshot Guide:")
        print("-" * 40)
        
        pages = [
            ('login', '/login', 'Login screen'),
            ('dashboard', '/dashboard', 'Main dashboard'),
            ('transactions', '/transactions', 'Transaction interface'),
            ('streams', '/rtsp', 'Video streams'),
            ('analytics', '/analytics', 'Analytics dashboard'),
            ('settings', '/settings', 'Settings page'),
            ('verticals', '/verticals', 'Vertical selection'),
            ('api-docs', '/docs', 'API documentation'),
        ]
        
        print("\nFor each page:")
        for name, url, desc in pages:
            print(f"\n{desc}:")
            print(f"  1. Visit: http://localhost:8090{url}")
            print(f"  2. Press: Windows + Shift + S")
            print(f"  3. Capture the page")
            print(f"  4. Save as: images/{name}.png")
        
        input("\nPress Enter when done capturing screenshots...")
        return True
    
    else:
        print("\nSkipping screenshots for now.")
        print("You can capture them later using:")
        print("  - python capture_screenshots.py")
        print("  - Windows Snipping Tool (Win + Shift + S)")
        return True

def update_wiki_instructions():
    """Provide instructions for updating wiki pages"""
    print_banner("STEP 4: Updating Wiki Pages")
    
    print("Now you need to replace placeholder boxes with actual images.\n")
    
    print("For Screenshots:")
    print("-" * 40)
    print("""
Replace this:
    <div class="screenshot-placeholder">
        <div class="placeholder-box">
            <p>📷 Dashboard</p>
        </div>
    </div>

With this:
    <img src="images/dashboard.png" 
         alt="Dashboard" 
         style="max-width: 100%; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
""")
    
    print("\nFor Diagrams:")
    print("-" * 40)
    print("""
Replace placeholder in architecture.html with:
    <h3>System Architecture</h3>
    <img src="images/diagrams/architecture.png" 
         alt="System Architecture" 
         style="max-width: 100%; border-radius: 8px;">
""")
    
    print("\nPages to Update:")
    pages = [
        'index.html',
        'technology.html',
        'requirements.html',
        'architecture.html',
        'features.html',
        'deployment.html',
        'authentication.html'
    ]
    
    for page in pages:
        print(f"  - {page}")
    
    print("\nDetailed instructions in: AI_AUTOMATION_GUIDE.md")

def verify_completion():
    """Check what has been completed"""
    print_banner("Verification")
    
    images_dir = Path('images')
    diagrams_dir = Path('images/diagrams')
    
    # Check diagrams
    mmd_files = list(diagrams_dir.glob('*.mmd'))
    png_files = list(diagrams_dir.glob('*.png'))
    
    print(f"Diagrams:")
    print(f"  ✓ {len(mmd_files)} Mermaid source files (.mmd)")
    print(f"  {'✓' if len(png_files) > 0 else '✗'} {len(png_files)} PNG exports")
    
    # Check screenshots
    screenshot_files = list(images_dir.glob('*.png'))
    required_screenshots = ['login', 'dashboard', 'transactions', 'streams', 
                          'analytics', 'settings', 'verticals', 'api-docs']
    
    found_screenshots = [f.stem for f in screenshot_files]
    missing = [s for s in required_screenshots if s not in found_screenshots]
    
    print(f"\nScreenshots:")
    print(f"  {'✓' if len(missing) == 0 else '⚠'} {len(found_screenshots)}/{len(required_screenshots)} captured")
    
    if missing:
        print(f"  Missing: {', '.join(missing)}")
    
    # Calculate completion
    total_tasks = len(required_screenshots) + 6  # 6 diagrams
    completed_tasks = len(found_screenshots) + len(png_files)
    completion = (completed_tasks / total_tasks) * 100
    
    print(f"\n📊 Overall Completion: {completion:.0f}%")
    
    if completion >= 80:
        print("🎉 Wiki is nearly complete!")
    elif completion >= 50:
        print("👍 Good progress! Keep going!")
    else:
        print("📝 More work needed")

def open_wiki():
    """Open the wiki in browser"""
    print_banner("Opening Wiki")
    
    wiki_index = Path('index.html')
    if wiki_index.exists():
        webbrowser.open(wiki_index.absolute().as_uri())
        print("✓ Wiki opened in browser")
    else:
        print("✗ index.html not found")

def main():
    """Main execution flow"""
    print("""
╔══════════════════════════════════════════════════════════╗
║     POS-SIM-UI WIKI COMPLETION AUTOMATION TOOL          ║
║                                                          ║
║  This script will help you complete the wiki by:        ║
║  1. Generating all diagrams                             ║
║  2. Opening diagram viewers for export                  ║
║  3. Capturing screenshots (automated or guided)         ║
║  4. Providing update instructions                       ║
╚══════════════════════════════════════════════════════════╝
""")
    
    input("Press Enter to begin...")
    
    # Setup
    check_dependencies()
    setup_directories()
    
    # Generate diagrams
    if not generate_diagrams():
        print("\n⚠ Warning: Diagram generation had issues")
        choice = input("Continue anyway? (y/n): ")
        if choice.lower() != 'y':
            return
    
    input("\nPress Enter to continue...")
    
    # Open diagram viewers
    if open_diagram_viewers():
        print("\n⏸ PAUSE: Export diagrams as PNG before continuing")
        print("Right-click each diagram → 'Save Image As...' → PNG format")
        input("Press Enter when all diagrams are exported...")
    
    # Capture screenshots
    capture_screenshots_instructions()
    
    # Update instructions
    update_wiki_instructions()
    
    # Verify
    verify_completion()
    
    # Open wiki
    print("\n")
    choice = input("Open wiki in browser now? (y/n): ")
    if choice.lower() == 'y':
        open_wiki()
    
    print_banner("COMPLETION SUMMARY")
    print("""
✅ Diagrams generated
✅ HTML viewers created
⏭  Export diagrams to PNG (if not done)
⏭  Capture screenshots (if not done)
⏭  Update wiki HTML files with images

📚 Next Steps:
   1. Check AI_AUTOMATION_GUIDE.md for detailed instructions
   2. Review images/ directory for all assets
   3. Update HTML files to replace placeholders
   4. Test wiki in browser

📞 Need Help?
   - See: AI_AUTOMATION_GUIDE.md
   - See: README.md
   - See: WIKI_SUMMARY.md
""")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠ Interrupted by user")
    except Exception as e:
        print(f"\n\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
