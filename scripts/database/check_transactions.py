import sqlite3

conn = sqlite3.connect('data/pos_sim.db')
cur = conn.cursor()

print("Checking transaction_events for video ID 1...")
print("=" * 100)

cur.execute('SELECT COUNT(*) FROM transaction_events WHERE video_file_id = 1')
count = cur.fetchone()[0]
print(f"Transaction events for video 1: {count}")

if count > 0:
    cur.execute('SELECT id, event_timestamp, transaction_id, zone_id FROM transaction_events WHERE video_file_id = 1 LIMIT 10')
    rows = cur.fetchall()
    print(f"\n{'ID':<5} | {'Timestamp':<12} | {'Transaction ID':<20} | {'Zone ID'}")
    print("-" * 70)
    for row in rows:
        print(f"{row[0]:<5} | {row[1]:<12.2f} | {row[2]:<20} | {row[3]}")

print("\n")
print("Checking detection_zones for video ID 1...")
cur.execute('SELECT COUNT(*) FROM detection_zones WHERE video_file_id = 1')
zones_count = cur.fetchone()[0]
print(f"Detection zones for video 1: {zones_count}")

if zones_count > 0:
    cur.execute('SELECT id, zone_name, zone_type, x1, y1, x2, y2 FROM detection_zones WHERE video_file_id = 1')
    rows = cur.fetchall()
    print(f"\n{'ID':<5} | {'Zone Name':<20} | {'Type':<10} | {'BBox'}")
    print("-" * 70)
    for row in rows:
        bbox = f"({row[3]:.0f},{row[4]:.0f},{row[5]:.0f},{row[6]:.0f})"
        print(f"{row[0]:<5} | {row[1]:<20} | {row[2]:<10} | {bbox}")

print("\n")
print("Checking detections for video ID 1...")
cur.execute('SELECT COUNT(*) FROM detections WHERE video_file_id = 1')
det_count = cur.fetchone()[0]
print(f"Detections for video 1: {det_count}")

conn.close()
