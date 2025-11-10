# 🚀 Video Analytics Quick Start

## Installation (5 minutes)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run database migration
alembic upgrade head

# 3. Start application
uvicorn app.main:app --reload

# 4. Open dashboard
# http://localhost:8000/analytics
```

---

## Process Your First Video (2 minutes)

### Via Web UI:
1. Go to http://localhost:8000/analytics
2. Click **"Register Video"**
3. Enter video path: `H:\Videos\your_video.mp4`
4. Select vertical type: **Banking**
5. Click **"Register"**
6. Click **"Process"** on the video
7. Wait for completion (progress bar shows status)
8. Exported .txt file will be in `data/analytics_output/`

### Via Command Line:
```bash
python batch_process_videos.py H:\Videos\banking\ banking
```

---

## Batch Process 100GB of Videos

```bash
# Process all .mp4 files in directory
python batch_process_videos.py H:\Videos\banking\ banking --frame-skip 2

# Monitor progress at:
# http://localhost:8000/analytics

# Results exported to:
# data/analytics_output/
```

---

## API Examples

### Register Video
```bash
curl -X POST http://localhost:8000/api/analytics/videos/register \
  -H "Content-Type: application/json" \
  -d '{"file_path":"H:\\Videos\\video.mp4","vertical_type":"banking"}'
```

### Create Zone
```bash
curl -X POST http://localhost:8000/api/analytics/videos/1/zones \
  -H "Content-Type: application/json" \
  -d '{"zone_name":"ATM_01","zone_type":"atm","x1":0.2,"y1":0.3,"x2":0.5,"y2":0.7}'
```

### Process Video
```bash
curl -X POST http://localhost:8000/api/analytics/videos/1/process \
  -H "Content-Type: application/json" \
  -d '{"detect_persons":true,"auto_create_zones":true,"frame_skip":2}'
```

### Export Transactions
```bash
curl -X POST http://localhost:8000/api/analytics/videos/1/export
```

---

## Settings

| Setting | Recommended | Range | Notes |
|---------|-------------|-------|-------|
| frame_skip | 2 | 1-30 | Higher = faster, less accurate |
| confidence | 0.5 | 0.1-0.9 | Lower = more detections |
| min_dwell_time | 3.0s | 0.5-60s | Time before triggering transaction |

---

## Output

Transaction files in `data/analytics_output/`:
- Format: `{TERMINAL_ID}_{TIMESTAMP}_A.txt`
- Same format as existing random transactions
- Compatible with Searchlight
- Ready for Multi-Vertical Management

---

## Troubleshooting

**Issue:** YOLO model not found  
**Fix:** Model downloads automatically on first run

**Issue:** Low accuracy  
**Fix:** Lower `confidence_threshold` to 0.3-0.4

**Issue:** Too slow  
**Fix:** Increase `frame_skip` to 3-5

**Issue:** Out of memory  
**Fix:** Process videos one at a time, increase frame_skip

---

## Need Help?

- **Full Guide:** `VIDEO_ANALYTICS_GUIDE.md`
- **API Docs:** http://localhost:8000/docs
- **Dashboard:** http://localhost:8000/analytics
- **CLI Help:** `python batch_process_videos.py --help`

---

## What Gets Detected?

- ✅ **Persons** - People at ATMs, tellers, POS
- ✅ **ATM Transactions** - Withdrawals, deposits, transfers
- ✅ **Teller Transactions** - Cash/check deposits, withdrawals
- ✅ **POS Transactions** - Multi-item purchases
- ✅ **Products** - Retail items (milk, Red Bull, bread, etc.)

---

## Performance

**Processing Speed:**
- 1080p video @ 30 FPS
- frame_skip=2: ~10-15 FPS processing
- 10 min video = ~30-60 min processing

**100GB Dataset:**
- ~500 videos (10 min each)
- ~30-50 hours total processing
- Run overnight recommended

---

🎉 **You're ready to process videos!**
