"""
Test API Protection for Administrator Profile - Issue #42

This script tests the actual API endpoint to verify:
1. GET /api/profiles/5 returns Administrator Profile with is_admin=True
2. DELETE /api/profiles/5 returns 403 Forbidden with proper error message
"""

import requests
import json
import os

# Configuration - can be overridden via environment variables
BASE_URL = os.getenv("TEST_BASE_URL", "http://localhost:8000")
# Note: Default credentials are for local testing only. In production environments,
# use environment variables to provide secure test credentials:
#   export TEST_ADMIN_USERNAME="your_test_admin"
#   export TEST_ADMIN_PASSWORD="your_secure_password"
TEST_USERNAME = os.getenv("TEST_ADMIN_USERNAME", "admin")
TEST_PASSWORD = os.getenv("TEST_ADMIN_PASSWORD", "admin")

def login_as_admin():
    """Login as admin user to get authenticated session"""
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        data={
            "username": TEST_USERNAME,
            "password": TEST_PASSWORD
        }
    )
    if response.status_code == 200:
        print("✅ Logged in as admin")
        return response.cookies
    else:
        print(f"❌ Login failed: {response.status_code}")
        print(f"   Response: {response.text}")
        return None


def test_api_protection():
    """Test API DELETE endpoint protection"""
    print()
    print("=" * 70)
    print("API Protection Test - Issue #42")
    print("=" * 70)
    print()
    
    # Login first
    print("Step 1: Authenticate as admin user")
    cookies = login_as_admin()
    if not cookies:
        print("\n❌ Cannot proceed without authentication")
        return False
    print()
    
    # Get profile info
    print("Step 2: GET /api/profiles/5 (Administrator Profile)")
    response = requests.get(f"{BASE_URL}/api/profiles/5", cookies=cookies)
    print(f"  Status: {response.status_code}")
    
    if response.status_code == 200:
        profile = response.json()
        print(f"  Name: {profile['name']}")
        print(f"  is_admin: {profile['is_admin']}")
        print(f"  is_system: {profile['is_system']}")
        
        if not profile['is_admin']:
            print("\n  ❌ FAIL: is_admin is False (should be True)")
            return False
        else:
            print("\n  ✅ is_admin=True (protection flag set)")
    else:
        print(f"  ❌ Failed to get profile: {response.status_code}")
        print(f"     Response: {response.text}")
        return False
    
    print()
    
    # Attempt to delete
    print("Step 3: DELETE /api/profiles/5 (Should be blocked)")
    response = requests.delete(f"{BASE_URL}/api/profiles/5", cookies=cookies)
    print(f"  Status: {response.status_code}")
    
    if response.status_code == 403:
        error = response.json()
        error_msg = error.get("detail", "N/A")
        print(f"  Error: \"{error_msg}\"")
        
        # Check for expected protection messages (flexible matching)
        protection_keywords = ["administrator", "system", "cannot", "delete", "protected", "remove"]
        has_protection_keyword = any(keyword in error_msg.lower() for keyword in protection_keywords)
        
        if has_protection_keyword:
            print("\n  ✅ PASS: API correctly rejects deletion with 403 Forbidden")
            print(f"  ✅ Protection message indicates profile is protected")
            return True
        else:
            print(f"\n  ⚠️  Got 403 but unexpected error message")
            print(f"     Expected keywords: {', '.join(protection_keywords)}")
            return False
    elif response.status_code == 204:
        print("\n  ❌ FAIL: Deletion succeeded (should have been blocked!)")
        return False
    else:
        print(f"\n  ❌ FAIL: Unexpected status code {response.status_code}")
        print(f"     Response: {response.text}")
        return False


if __name__ == "__main__":
    try:
        success = test_api_protection()
        print()
        print("=" * 70)
        if success:
            print("✅ API PROTECTION TEST PASSED")
            print("=" * 70)
            print()
            print("Administrator Profile is protected:")
            print("  ✓ API returns 403 Forbidden on DELETE attempts")
            print("  ✓ Proper error message is returned")
            print()
        else:
            print("❌ API PROTECTION TEST FAILED")
            print("=" * 70)
            print()
    except requests.exceptions.ConnectionError:
        print()
        print("=" * 70)
        print("❌ Cannot connect to server")
        print("=" * 70)
        print()
        print("Please ensure the application is running:")
        print("  python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000")
        print()
    except Exception as e:
        print()
        print("=" * 70)
        print(f"❌ Test error: {e}")
        print("=" * 70)
        print()
