import sqlite3

# Connect to the database
conn = sqlite3.connect('./data/pos_sim.db')
cursor = conn.cursor()

print("Users in database:")
print("=" * 80)
cursor.execute("""
    SELECT u.id, u.username, u.email, u.full_name, u.is_admin, u.is_active, p.name as profile_name
    FROM users u
    LEFT JOIN user_profiles up ON u.id = up.user_id AND up.is_primary = 1
    LEFT JOIN profiles p ON up.profile_id = p.id
""")
users = cursor.fetchall()

for user in users:
    print(f"ID: {user[0]}")
    print(f"  Username: {user[1]}")
    print(f"  Email: {user[2]}")
    print(f"  Full Name: {user[3]}")
    print(f"  Is Admin: {user[4]}")
    print(f"  Is Active: {user[5]}")
    print(f"  Profile: {user[6]}")
    print("-" * 80)

print("\nProfiles in database:")
print("=" * 80)
cursor.execute("SELECT id, name, description, is_admin FROM profiles")
profiles = cursor.fetchall()

for profile in profiles:
    print(f"ID: {profile[0]} | Name: {profile[1]} | Admin: {profile[3]}")
    print(f"  Description: {profile[2]}")
    
    # Get permissions for this profile
    cursor.execute("""
        SELECT p.name 
        FROM permissions p
        JOIN profile_permissions pp ON p.id = pp.permission_id
        WHERE pp.profile_id = ?
        ORDER BY p.category, p.name
    """, (profile[0],))
    permissions = cursor.fetchall()
    print(f"  Permissions: {len(permissions)} total")
    print("-" * 80)

conn.close()
