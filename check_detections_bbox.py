import sqlite3

conn = sqlite3.connect('data/pos_sim.db')
cur = conn.cursor()

print("Checking detection bounding boxes...")
print("=" * 80)

cur.execute('''
    SELECT bbox_x1, bbox_y1, bbox_x2, bbox_y2, class_name 
    FROM detections 
    WHERE video_file_id = 1 AND class_name = "person" 
    LIMIT 10
''')

print(f"{'bbox_x1':<10} | {'bbox_y1':<10} | {'bbox_x2':<10} | {'bbox_y2':<10} | {'class'}")
print("-" * 80)

for row in cur.fetchall():
    print(f"{row[0]:<10.4f} | {row[1]:<10.4f} | {row[2]:<10.4f} | {row[3]:<10.4f} | {row[4]}")

# Check if coordinates are normalized (0-1) or pixel values
cur.execute('''
    SELECT MAX(bbox_x2), MAX(bbox_y2) 
    FROM detections 
    WHERE video_file_id = 1
''')
max_vals = cur.fetchone()
print(f"\nMax bbox_x2: {max_vals[0]:.2f}, Max bbox_y2: {max_vals[1]:.2f}")
print("(If < 1.0, coordinates are normalized; if > 1.0, they are pixel values)")

conn.close()
