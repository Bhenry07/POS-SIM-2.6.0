"""
Automated Screenshot Capture Script for POS-Sim-UI Wiki
Requires: pip install selenium pillow
Optional: pip install playwright (for better results)
"""

import os
import time
from pathlib import Path

# Method 1: Using Selenium (Chrome/Edge)
def capture_with_selenium():
    """Capture screenshots using Selenium WebDriver"""
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    
    # Setup
    options = Options()
    options.add_argument('--start-maximized')
    options.add_argument('--disable-notifications')
    
    # Create images directory
    images_dir = Path('images')
    images_dir.mkdir(exist_ok=True)
    
    # Initialize driver (Chrome or Edge)
    try:
        driver = webdriver.Chrome(options=options)
    except:
        driver = webdriver.Edge(options=options)
    
    # Base URL of your application
    BASE_URL = 'http://localhost:8090'
    
    screenshots = [
        {
            'name': 'login',
            'url': f'{BASE_URL}/login',
            'wait_for': 'body',
            'description': 'Login screen'
        },
        {
            'name': 'dashboard',
            'url': f'{BASE_URL}/dashboard',
            'wait_for': '.dashboard-container',
            'description': 'Main dashboard'
        },
        {
            'name': 'transactions',
            'url': f'{BASE_URL}/transactions',
            'wait_for': '.transaction-panel',
            'description': 'Transaction generation interface'
        },
        {
            'name': 'streams',
            'url': f'{BASE_URL}/rtsp',
            'wait_for': '.video-grid',
            'description': 'Video streaming interface'
        },
        {
            'name': 'analytics',
            'url': f'{BASE_URL}/analytics',
            'wait_for': '.analytics-dashboard',
            'description': 'Analytics dashboard'
        },
        {
            'name': 'settings',
            'url': f'{BASE_URL}/settings',
            'wait_for': '.settings-panel',
            'description': 'Settings page'
        },
        {
            'name': 'verticals',
            'url': f'{BASE_URL}/verticals',
            'wait_for': '.vertical-selector',
            'description': 'Vertical selection screen'
        },
        {
            'name': 'api-docs',
            'url': f'{BASE_URL}/docs',
            'wait_for': '.swagger-ui',
            'description': 'Swagger API documentation'
        },
    ]
    
    print("Starting automated screenshot capture...")
    print(f"Saving screenshots to: {images_dir.absolute()}\n")
    
    for shot in screenshots:
        try:
            print(f"Capturing: {shot['description']}...")
            driver.get(shot['url'])
            
            # Wait for page to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, shot['wait_for']))
            )
            
            # Additional wait for dynamic content
            time.sleep(2)
            
            # Capture screenshot
            screenshot_path = images_dir / f"{shot['name']}.png"
            driver.save_screenshot(str(screenshot_path))
            print(f"  ✓ Saved: {screenshot_path}")
            
        except Exception as e:
            print(f"  ✗ Failed: {e}")
    
    driver.quit()
    print("\n✅ Screenshot capture complete!")


# Method 2: Using Playwright (Better, but requires installation)
def capture_with_playwright():
    """Capture screenshots using Playwright (recommended)"""
    from playwright.sync_api import sync_playwright
    
    images_dir = Path('images')
    images_dir.mkdir(exist_ok=True)
    
    BASE_URL = 'http://localhost:8090'
    
    screenshots = [
        {'name': 'login', 'url': f'{BASE_URL}/login', 'full_page': False},
        {'name': 'dashboard', 'url': f'{BASE_URL}/dashboard', 'full_page': True},
        {'name': 'transactions', 'url': f'{BASE_URL}/transactions', 'full_page': True},
        {'name': 'streams', 'url': f'{BASE_URL}/rtsp', 'full_page': True},
        {'name': 'analytics', 'url': f'{BASE_URL}/analytics', 'full_page': True},
        {'name': 'settings', 'url': f'{BASE_URL}/settings', 'full_page': True},
        {'name': 'verticals', 'url': f'{BASE_URL}/verticals', 'full_page': False},
        {'name': 'api-docs', 'url': f'{BASE_URL}/docs', 'full_page': True},
    ]
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # Set True for headless
        page = browser.new_page(viewport={'width': 1920, 'height': 1080})
        
        print("Starting automated screenshot capture with Playwright...")
        print(f"Saving screenshots to: {images_dir.absolute()}\n")
        
        for shot in screenshots:
            try:
                print(f"Capturing: {shot['name']}...")
                page.goto(shot['url'], wait_until='networkidle')
                
                # Wait for content to render
                page.wait_for_timeout(2000)
                
                # Capture screenshot
                screenshot_path = images_dir / f"{shot['name']}.png"
                page.screenshot(
                    path=str(screenshot_path),
                    full_page=shot['full_page']
                )
                print(f"  ✓ Saved: {screenshot_path}")
                
            except Exception as e:
                print(f"  ✗ Failed: {e}")
        
        browser.close()
    
    print("\n✅ Screenshot capture complete!")


# Method 3: Manual screenshot helper with PIL
def manual_screenshot_helper():
    """Interactive tool to capture screenshots manually"""
    from PIL import ImageGrab
    import keyboard
    
    images_dir = Path('images')
    images_dir.mkdir(exist_ok=True)
    
    screenshots_needed = [
        'login', 'dashboard', 'transactions', 'streams',
        'analytics', 'settings', 'verticals', 'api-docs',
        'user-management', 'profile-config', 'system-monitor'
    ]
    
    print("=== Manual Screenshot Helper ===")
    print("\nInstructions:")
    print("1. Navigate to the page you want to capture")
    print("2. Press F12 to capture the screenshot")
    print("3. Press ESC to finish\n")
    
    for idx, name in enumerate(screenshots_needed, 1):
        print(f"{idx}. Next screenshot: {name}.png")
        print("   Press F12 when ready...")
        
        keyboard.wait('f12')
        time.sleep(0.5)
        
        # Capture screenshot
        screenshot = ImageGrab.grab()
        screenshot_path = images_dir / f"{name}.png"
        screenshot.save(screenshot_path)
        print(f"   ✓ Saved: {screenshot_path}\n")
        
        if keyboard.is_pressed('esc'):
            break
    
    print("\n✅ Screenshots saved!")


if __name__ == '__main__':
    print("POS-Sim-UI Screenshot Capture Tool")
    print("=" * 50)
    print("\nChoose a method:")
    print("1. Selenium (automated - requires Chrome/Edge)")
    print("2. Playwright (automated - best quality, requires installation)")
    print("3. Manual helper (press F12 to capture)")
    print("4. Exit")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    if choice == '1':
        print("\nInstalling requirements: pip install selenium")
        print("Starting in 3 seconds...\n")
        time.sleep(3)
        capture_with_selenium()
    
    elif choice == '2':
        print("\nMake sure Playwright is installed:")
        print("  pip install playwright")
        print("  playwright install chromium")
        print("\nStarting in 3 seconds...\n")
        time.sleep(3)
        capture_with_playwright()
    
    elif choice == '3':
        print("\nInstalling requirements: pip install pillow keyboard")
        print("Starting in 3 seconds...\n")
        time.sleep(3)
        manual_screenshot_helper()
    
    else:
        print("Exiting...")
