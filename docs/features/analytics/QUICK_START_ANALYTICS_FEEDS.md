# Quick Start: Analytics Feeds System 🚀

## What This System Does

**Input**: Video files (MP4) from banking/retail/QSR environments  
**Process**: AI detection (people, ATMs, teller stations, products)  
**Output**: JSON metadata with transaction data + timestamps  
**Result**: Feed that can stream video + transactions to Searchlight

---

## Quick Steps

### 1️⃣ Process a Video (5 minutes)

```bash
# Start the server
cd "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live"
.\.venv\Scripts\python.exe run_app.py

# Open browser to http://localhost:8090
```

1. Go to **Analytics** page (left sidebar)
2. Click **"Scan Videos"** → Select **"banking"**
3. Videos from `data/verticals/banking/videos/` will appear
4. Click **"Register"** next to a video
5. Click **"Process"** button
6. Wait for progress bar to reach 100%
7. ✅ Video is now processed!

**What Happened**:
- YOLO AI detected people, objects, ATMs
- Zones were auto-created (ATM_01, TELLER_01)
- Transactions were generated based on dwell time
- Metadata JSON file was created
- File path saved to database

---

### 2️⃣ Create an Analytics Feed (2 minutes)

1. Go to **Analytics Feeds** page (left sidebar)
2. Click **"Create Feed"** button
3. Modal opens - fill in:
   - **Feed Name**: "Banking Demo Feed"
   - **Processed Video**: Select your completed video
   - **Vertical Type**: banking
   - **Terminal ID**: TERMINAL01
   - **Site ID**: SITE001
   - **Transaction Host**: localhost
   - **Transaction Port**: 8080
4. Click **"Create Feed"**
5. ✅ Feed is created!

---

### 3️⃣ Access Metadata (1 minute)

```bash
# Navigate to metadata directory
cd data\analytics_output\metadata\

# You'll find files like:
# banking_20251031_013700_metadata.json

# Open in any text editor or JSON viewer
```

**Metadata Structure**:
```json
{
  "video_file": { ... },
  "zones": [ ... ],
  "transactions": [
    {
      "event_id": 1,
      "timestamp": 12.5,
      "transaction_id": "TXN-12345",
      "zone_name": "ATM_01",
      "dwell_time": 45.2,
      "searchlight_format": "..."
    }
  ]
}
```

---

## File Locations

```
H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live\
│
├── data/
│   ├── verticals/
│   │   └── banking/
│   │       └── videos/           ← Your video files here
│   │
│   ├── analytics_output/
│   │   └── metadata/              ← JSON metadata files here
│   │
│   └── app.db                     ← SQLite database
│
├── app/
│   ├── models/analytics.py        ← Database models
│   ├── services/
│   │   ├── analytics/
│   │   │   ├── batch_processor.py    ← Video processing
│   │   │   ├── detection_engine.py   ← AI detection (YOLO)
│   │   │   ├── transaction_detector.py
│   │   │   └── zone_manager.py
│   │   └── analytics_feed_orchestrator.py  ← Feed management
│   └── templates/
│       ├── analytics.html             ← Video processing UI
│       └── analytics_feeds.html       ← Feed management UI
```

---

## Common Issues & Fixes

### ❌ "No module named 'ultralytics'"
```bash
.\.venv\Scripts\python.exe -m pip install ultralytics
```

### ❌ "No metadata found for video"
- Make sure video processing completed (100%)
- Check `data/analytics_output/metadata/` directory exists
- Verify database has `metadata_file_path` populated

### ❌ Modal doesn't show
- Check browser console for errors
- Verify Bootstrap JS is loaded
- Hard refresh page (Ctrl+F5)

### ❌ "cannot commit transaction - SQL statements in progress"
- This is a timing issue with async operations
- Restart the server
- Process videos one at a time

---

## What's Working ✅

1. ✅ AI video processing with YOLO
2. ✅ Person detection and tracking
3. ✅ Zone creation (ATM, teller stations)
4. ✅ Transaction event generation
5. ✅ JSON metadata export
6. ✅ Database tracking
7. ✅ Feed configuration UI
8. ✅ Dark mode support

---

## What's Next ⏳

1. ⏳ Feed streaming (video + transactions)
2. ⏳ Real-time transaction sending
3. ⏳ Video looping
4. ⏳ RTSP streaming
5. ⏳ Live status updates

---

## Integration with Your Other System

### Option A: Use JSON Directly
```python
# In your other system:
import json

# Load metadata
with open('banking_20251031_013700_metadata.json') as f:
    metadata = json.load(f)

# Convert transactions to Searchlight .txt format
for txn in metadata['transactions']:
    searchlight_line = txn['searchlight_format']
    # Send to Searchlight recorder
```

### Option B: Use Analytics Feed API
```python
import requests

# Create feed
response = requests.post('http://localhost:8090/api/analytics-feeds/', json={
    'feed_name': 'Test Feed',
    'video_file_id': 1,
    'vertical_type': 'banking',
    'terminal_config': {
        'terminal_id': 'TERMINAL01',
        'site_id': 'SITE001',
        'transaction_host': 'your-recorder-ip',
        'transaction_port': 8080,
        'transaction_protocol': 'tcp'
    }
})

# When ready: Start feed
# requests.post(f'http://localhost:8090/api/analytics-feeds/{feed_id}/start')
```

---

## Testing Checklist

- [ ] Server starts without errors
- [ ] Can scan videos from vertical directory
- [ ] Can register videos
- [ ] Can process videos with AI
- [ ] Processing completes at 100%
- [ ] Metadata JSON file is created
- [ ] Can open Analytics Feeds page
- [ ] Modal opens when clicking "Create Feed"
- [ ] Can create feed with processed video
- [ ] Dark mode works throughout
- [ ] No console errors in browser

---

## Performance Notes

- **Video Processing**: ~30 seconds per minute of video (depends on hardware)
- **Frame Skip**: Default is 2 (processes every 2nd frame)
- **Detection Speed**: ~14-15 FPS on CPU, faster on GPU
- **Confidence Threshold**: 0.5 (adjustable)

---

## Database Schema Quick Reference

```sql
-- Check processed videos
SELECT id, filename, status, processing_progress 
FROM video_files 
WHERE status = 'completed';

-- Check metadata paths
SELECT id, filename, metadata_file_path 
FROM video_files 
WHERE metadata_file_path IS NOT NULL;

-- Check transactions
SELECT COUNT(*) as total_transactions,
       video_file_id,
       event_type
FROM transaction_events
GROUP BY video_file_id, event_type;
```

---

## Support Commands

```bash
# Check Python environment
.\.venv\Scripts\python.exe --version

# Check installed packages
.\.venv\Scripts\python.exe -m pip list | Select-String "ultralytics|opencv|torch"

# Run database migrations
.\.venv\Scripts\python.exe -m alembic upgrade head

# Check database tables
.\.venv\Scripts\python.exe check_tables.py

# View logs
# Server logs appear in console where you run run_app.py
```

---

## API Endpoints

### Video Analytics
- `GET /api/analytics/videos` - List all videos
- `POST /api/analytics/videos/register` - Register video
- `POST /api/analytics/videos/{id}/process` - Process with AI
- `GET /api/analytics/scan-videos/{vertical}` - Scan directory

### Analytics Feeds
- `GET /api/analytics-feeds/` - List feeds
- `POST /api/analytics-feeds/` - Create feed
- `POST /api/analytics-feeds/{id}/start` - Start feed (TODO)
- `POST /api/analytics-feeds/{id}/stop` - Stop feed (TODO)
- `DELETE /api/analytics-feeds/{id}` - Delete feed

---

## Need Help?

1. Check `ANALYTICS_FEEDS_FIXES_COMPLETE.md` for detailed info
2. Review server console logs
3. Check browser developer console (F12)
4. Verify all migrations are applied
5. Ensure metadata directory exists

---

**Last Updated**: October 31, 2025  
**Status**: ✅ Core functionality complete  
**Ready For**: Video processing + metadata generation
