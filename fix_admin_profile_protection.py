"""
Fix Administrator Profile Protection - Issue #42

This script updates the Administrator Profile to set is_admin=True,
activating the built-in protection mechanisms in the backend API and frontend UI.

Date: October 19, 2025
"""

import sqlite3
import sys
from datetime import datetime

def fix_admin_profile_protection(db_path='data/pos_sim.db'):
    """
    Set is_admin=1 for the Administrator Profile to activate protection.
    
    Protection layers activated:
    1. Backend API: Returns 403 Forbidden on DELETE attempts
    2. Frontend UI: Shows "Protected" button instead of "Delete"
    """
    
    print("=" * 70)
    print("Administrator Profile Protection Fix - Issue #42")
    print("=" * 70)
    print()
    
    # Connect to database
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        print(f"✅ Connected to database: {db_path}")
    except Exception as e:
        print(f"❌ Failed to connect to database: {e}")
        return False
    
    try:
        # Find Administrator Profile
        print("\n📋 Checking current state...")
        cursor.execute("""
            SELECT id, name, is_admin, is_system 
            FROM profiles 
            WHERE name = 'Administrator Profile'
        """)
        profile = cursor.fetchone()
        
        if not profile:
            print("❌ Administrator Profile not found in database")
            conn.close()
            return False
        
        profile_id, name, is_admin, is_system = profile
        print(f"\nProfile Found:")
        print(f"  ID: {profile_id}")
        print(f"  Name: {name}")
        print(f"  is_admin: {is_admin} (Current)")
        print(f"  is_system: {is_system}")
        
        # Check if already protected
        if is_admin == 1:
            print("\n✅ Administrator Profile is already protected (is_admin=1)")
            print("   No changes needed.")
            conn.close()
            return True
        
        # Apply fix
        print(f"\n🔧 Applying fix: Setting is_admin=1 for profile ID {profile_id}")
        cursor.execute("""
            UPDATE profiles 
            SET is_admin = 1, updated_at = ? 
            WHERE id = ?
        """, (datetime.utcnow().isoformat(), profile_id))
        
        conn.commit()
        print("✅ Database updated successfully")
        
        # Verify fix
        print("\n🔍 Verifying fix...")
        cursor.execute("""
            SELECT id, name, is_admin, is_system 
            FROM profiles 
            WHERE id = ?
        """, (profile_id,))
        profile = cursor.fetchone()
        
        profile_id, name, is_admin, is_system = profile
        print(f"\nProfile After Fix:")
        print(f"  ID: {profile_id}")
        print(f"  Name: {name}")
        print(f"  is_admin: {is_admin} (Updated)")
        print(f"  is_system: {is_system}")
        
        if is_admin == 1:
            print("\n✅ FIX SUCCESSFUL!")
            print("\nProtection Activated:")
            print("  1. ✅ Backend API will reject DELETE requests with 403 Forbidden")
            print("  2. ✅ Frontend UI will show 'Protected' button instead of 'Delete'")
            print("  3. ✅ Profile cannot be deleted through API or UI")
            return True
        else:
            print("\n❌ FIX FAILED - is_admin is still 0")
            return False
            
    except Exception as e:
        print(f"\n❌ Error during fix: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()
        print()

if __name__ == "__main__":
    print()
    success = fix_admin_profile_protection()
    
    if success:
        print("=" * 70)
        print("✅ Administrator Profile is now protected from deletion")
        print("=" * 70)
        print()
        sys.exit(0)
    else:
        print("=" * 70)
        print("❌ Failed to protect Administrator Profile")
        print("=" * 70)
        print()
        sys.exit(1)
