"""
Interactive Screenshot Renaming Tool
Helps you rename screenshots to the correct names for the wiki
"""

import os
from pathlib import Path
import shutil

def main():
    screenshots_dir = Path('images/screenshots')
    images_dir = Path('images')
    
    # Get all PNG files
    screenshots = sorted(list(screenshots_dir.glob('*.png')))
    
    if not screenshots:
        print("❌ No screenshots found in images/screenshots/")
        return
    
    print("=" * 60)
    print("SCREENSHOT RENAMING TOOL")
    print("=" * 60)
    print(f"\nFound {len(screenshots)} screenshots\n")
    
    # Required names
    required_names = [
        ('login', 'Login screen'),
        ('dashboard', 'Main dashboard'),
        ('transactions', 'Transaction generation interface'),
        ('streams', 'Video streaming grid'),
        ('analytics', 'Analytics dashboard'),
        ('settings', 'Settings page'),
        ('verticals', 'Vertical selection screen'),
        ('api-docs', 'API documentation (Swagger)'),
    ]
    
    print("Available names:")
    for i, (name, desc) in enumerate(required_names, 1):
        print(f"  {i}. {name}.png - {desc}")
    
    print("\n" + "=" * 60)
    print("RENAMING PROCESS")
    print("=" * 60)
    
    renamed_files = []
    
    for screenshot in screenshots:
        print(f"\n📷 Current file: {screenshot.name}")
        print(f"   Size: {screenshot.stat().st_size / 1024:.2f} KB")
        
        # Try to open the file to display (Windows only)
        try:
            os.startfile(str(screenshot))
            print("   ✓ Opened in default image viewer")
        except:
            print("   (Could not open image - view manually)")
        
        print("\nWhat is this screenshot?")
        print("Enter number (1-8) or type name, or 's' to skip:")
        
        for i, (name, desc) in enumerate(required_names, 1):
            if name not in [n for n, _ in renamed_files]:
                print(f"  {i}. {name} - {desc}")
        
        choice = input("\nYour choice: ").strip().lower()
        
        if choice == 's':
            print("⏭ Skipped")
            continue
        
        # Get the name
        new_name = None
        if choice.isdigit() and 1 <= int(choice) <= len(required_names):
            new_name = required_names[int(choice) - 1][0]
        else:
            # Check if they typed the name directly
            for name, _ in required_names:
                if choice == name or choice == f"{name}.png":
                    new_name = name
                    break
        
        if new_name:
            # Check if already renamed
            if new_name in [n for n, _ in renamed_files]:
                print(f"⚠ Already have a file named {new_name}.png")
                continue
            
            # Move and rename
            target = images_dir / f"{new_name}.png"
            try:
                shutil.copy2(screenshot, target)
                renamed_files.append((new_name, screenshot.name))
                print(f"✓ Copied to: images/{new_name}.png")
            except Exception as e:
                print(f"✗ Error: {e}")
        else:
            print("✗ Invalid choice")
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    if renamed_files:
        print(f"\n✅ Successfully renamed {len(renamed_files)} screenshots:\n")
        for new_name, old_name in renamed_files:
            print(f"  {old_name} → {new_name}.png")
        
        print(f"\nFiles saved to: {images_dir.absolute()}")
    else:
        print("\n⚠ No files were renamed")
    
    # Show what's still needed
    renamed_names = [n for n, _ in renamed_files]
    missing = [name for name, _ in required_names if name not in renamed_names]
    
    if missing:
        print(f"\n📋 Still needed ({len(missing)}):")
        for name in missing:
            print(f"  □ {name}.png")
    else:
        print("\n🎉 All required screenshots are ready!")
    
    print("\n" + "=" * 60)
    input("\nPress Enter to exit...")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠ Cancelled by user")
    except Exception as e:
        print(f"\n\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
