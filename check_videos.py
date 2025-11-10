import sqlite3

conn = sqlite3.connect('data/pos_sim.db')
cur = conn.cursor()

print("Checking video_files table...")
print("=" * 100)

cur.execute('SELECT id, filename, status, metadata_file_path FROM video_files LIMIT 10')
rows = cur.fetchall()

print(f"{'ID':<5} | {'Filename':<50} | {'Status':<12} | {'Metadata'}")
print("-" * 100)

for row in rows:
    filename = row[1][:47] + "..." if len(row[1]) > 50 else row[1]
    metadata = row[3][:30] + "..." if row[3] and len(row[3]) > 30 else (row[3] or "None")
    print(f"{row[0]:<5} | {filename:<50} | {row[2]:<12} | {metadata}")

print("\n")
print(f"Total videos: {len(rows)}")

# Check for completed videos
cur.execute("SELECT COUNT(*) FROM video_files WHERE status = 'completed'")
completed = cur.fetchone()[0]
print(f"Completed: {completed}")

# Check for videos with metadata
cur.execute("SELECT COUNT(*) FROM video_files WHERE metadata_file_path IS NOT NULL")
with_metadata = cur.fetchone()[0]
print(f"With metadata: {with_metadata}")

conn.close()
