import sqlite3

conn = sqlite3.connect('data/pos_simulator.db')
cursor = conn.cursor()

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print("Database Tables:")
print("="*50)
for table in tables:
    print(f"  • {table[0]}")
    
    # Get row count
    try:
        cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
        count = cursor.fetchone()[0]
        print(f"    Rows: {count}")
    except:
        pass
    
print("="*50)

conn.close()
