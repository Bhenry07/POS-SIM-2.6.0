import sqlite3

# Connect to the database
conn = sqlite3.connect('./data/pos_sim.db')
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print("Tables in database:")
print("=" * 60)
for table in tables:
    print(f"  - {table[0]}")
print("=" * 60)

# If users table exists, show its structure
if any('users' in str(table) for table in tables):
    print("\nUsers table structure:")
    cursor.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  {col[1]} ({col[2]})")

conn.close()
