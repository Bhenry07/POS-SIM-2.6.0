"""
Cleanup script to remove all profiles except Administrator and Standard User Profile
"""
import sqlite3
import os

def cleanup_profiles():
    # Connect to SQLite database
    db_path = "data/pos_sim.db"
    if not os.path.exists(db_path):
        print(f"❌ Database not found at {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Get all profiles
        cursor.execute("SELECT id, name, description, is_admin FROM profiles")
        all_profiles = cursor.fetchall()
        
        # Get user counts for each profile
        profile_info = []
        for profile in all_profiles:
            profile_id, name, description, is_admin = profile
            cursor.execute("SELECT COUNT(*) FROM user_profiles WHERE profile_id = ?", (profile_id,))
            user_count = cursor.fetchone()[0]
            profile_info.append({
                'id': profile_id,
                'name': name,
                'description': description,
                'is_admin': bool(is_admin),
                'user_count': user_count
            })
        
        print(f"Found {len(profile_info)} profiles:")
        for profile in profile_info:
            print(f"  - {profile['name']} (ID: {profile['id']}, Admin: {profile['is_admin']}, Users: {profile['user_count']})")
        
        # Find profiles to keep
        keep_profiles = ['Administrator Profile', 'Standard User Profile']
        profiles_to_delete = [p for p in profile_info if p['name'] not in keep_profiles]
        
        if not profiles_to_delete:
            print("\n✅ No profiles to delete. Only Administrator and Standard User profiles exist.")
            return
        
        print(f"\n🗑️  Profiles to delete ({len(profiles_to_delete)}):")
        for profile in profiles_to_delete:
            print(f"  - {profile['name']} (ID: {profile['id']})")
            if profile['user_count'] > 0:
                print(f"    ⚠️  Warning: {profile['user_count']} user(s) assigned to this profile!")
        
        # Confirm deletion
        response = input("\n❓ Delete these profiles? (yes/no): ")
        if response.lower() != 'yes':
            print("❌ Cancelled. No profiles deleted.")
            return
        
        # Get Standard User Profile ID for reassignment
        standard_profile_id = None
        for p in profile_info:
            if p['name'] == 'Standard User Profile':
                standard_profile_id = p['id']
                break
        
        # Delete profiles
        for profile in profiles_to_delete:
            # If profile has users, reassign them to Standard User Profile
            if profile['user_count'] > 0 and standard_profile_id:
                print(f"  ↪️  Reassigning {profile['user_count']} user(s) to Standard User Profile...")
                cursor.execute("UPDATE user_profiles SET profile_id = ? WHERE profile_id = ?", 
                             (standard_profile_id, profile['id']))
            
            # Delete profile permissions first (foreign key constraint)
            cursor.execute("DELETE FROM profile_permissions WHERE profile_id = ?", (profile['id'],))
            
            # Delete profile
            cursor.execute("DELETE FROM profiles WHERE id = ?", (profile['id'],))
            print(f"  ✅ Deleted: {profile['name']}")
        
        conn.commit()
        print(f"\n✅ Successfully deleted {len(profiles_to_delete)} profile(s)!")
        
        # Show remaining profiles
        cursor.execute("SELECT id, name FROM profiles")
        remaining = cursor.fetchall()
        print(f"\n📋 Remaining profiles ({len(remaining)}):")
        for profile_id, name in remaining:
            cursor.execute("SELECT COUNT(*) FROM user_profiles WHERE profile_id = ?", (profile_id,))
            user_count = cursor.fetchone()[0]
            print(f"  - {name} (ID: {profile_id}, Users: {user_count})")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == "__main__":
    print("=" * 60)
    print("Profile Cleanup Script")
    print("=" * 60)
    cleanup_profiles()
