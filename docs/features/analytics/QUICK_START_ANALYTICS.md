# Quick Start Guide - AI Video Analytics & Feeds

## 🚀 Getting Started in 5 Steps

### Step 1: Start the Server
```bash
cd "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8090
```

**Server URL:** http://localhost:8090

---

### Step 2: Process Videos with AI

1. Navigate to **AI Video Analytics** (`/analytics`)
2. Click "📁 Scan Videos" for your vertical (Banking, Retail, QSR)
3. Select a video from the list
4. Click "▶️ Process Video"
5. Wait for processing to complete (progress shown)

**What Happens:**
- YOLOv8 detects people and objects
- Zones auto-created (ATM, Teller, etc.)
- Transaction events generated
- Metadata saved as JSON

---

### Step 3: Create an Analytics Feed

1. Navigate to **Analytics Feeds** (`/analytics-feeds`)
2. Click "➕ Create Feed"
3. Fill in the form:
   - **Feed Name:** "Banking Demo Feed"
   - **Processed Video:** Select from dropdown
   - **Vertical Type:** Banking/Retail/QSR
   - **Terminal ID:** TERMINAL01
   - **Site ID:** SITE001
   - **Transaction Host:** localhost
   - **Transaction Port:** 8080
   - **Protocol:** TCP/UDP
4. Click "✅ Create Feed"

---

### Step 4: Start the Feed

1. Find your feed in the list
2. Click "▶️ Start Feed"
3. Feed begins streaming:
   - Transactions sent to recorder
   - Real-time stats updated
   - Status shows "Streaming"

---

### Step 5: Monitor & Manage

**Dashboard Stats:**
- Total Feeds
- Active Feeds  
- Total Transactions
- Transactions Sent

**Feed Controls:**
- ⏹️ Stop Feed
- 🗑️ Delete Feed
- View transaction count
- Monitor sent status

---

## 📂 Where Files Are Stored

### Video Files
```
data/verticals/{vertical_type}/videos/
  └── your_video.mp4
```

### Metadata (JSON)
```
data/verticals/{vertical_type}/metadata/
  └── your_video_metadata.json
```

### Transactions (TXT)
```
data/verticals/{vertical_type}/transactions/
  └── your_video_transactions.txt
```

---

## 🎯 Understanding Verticals

### Banking
- **Zones:** ATM, Teller Station
- **Detections:** Person at ATM/Teller
- **Transactions:** Withdrawals, deposits, inquiries

### Retail
- **Zones:** Checkout Counter
- **Detections:** People, products (milk, soda, etc.)
- **Transactions:** Item purchases with UPC codes

### QSR (Quick Service Restaurant)
- **Zones:** Counter, Drive-thru
- **Detections:** People, food items
- **Transactions:** Food orders

---

## 🔧 Configuration Options

### AI Detection Settings
Located in: `app/services/analytics/detection_engine.py`

```python
confidence_threshold = 0.5  # Detection confidence (0.0-1.0)
frame_skip = 2              # Process every Nth frame
model = "yolov8n.pt"        # Model size (n/s/m/l/x)
```

### Feed Settings
- **Loop Video:** Repeat video when finished
- **Transaction Protocol:** TCP or UDP
- **RTSP URL:** Optional video streaming
- **Rate Control:** Transaction timing

---

## 🎨 UI Features

### Theme Support
- Automatically adapts to day/night mode
- March Networks brand colors
- Smooth transitions

### Real-time Updates
- Feed statistics refresh every 5 seconds
- Progress indicators during processing
- Live status badges

### Responsive Design
- Works on desktop and mobile
- Sidebar navigation
- Modal dialogs

---

## ⚡ Performance Tips

### For Faster Processing
1. Use `yolov8n.pt` (nano model) - fastest
2. Increase `frame_skip` to 3 or 4
3. Lower `confidence_threshold` if too few detections
4. Process shorter videos first

### For Better Accuracy
1. Use `yolov8m.pt` (medium) or larger
2. Decrease `frame_skip` to 1 (process every frame)
3. Increase `confidence_threshold` to 0.6-0.7
4. Define custom zones for better targeting

---

## 🐛 Troubleshooting

### Video Not Processing
- Check video file is MP4 format
- Verify video is in correct vertical folder
- Check logs for error messages
- Ensure YOLOv8 model is downloaded

### No Transactions Generated
- Check zone definitions
- Lower confidence threshold
- Verify detections were found
- Check metadata JSON file exists

### Feed Won't Start
- Verify video processing is complete
- Check transaction host/port settings
- Ensure no other feed using same port
- Check network connectivity

### Template Errors
- All templates should extend `layouts/sidebar_layout.html`
- Clear browser cache
- Restart server with `--reload` flag

---

## 📊 Database Tables

### VideoFile
- Stores processed video information
- Status tracking (pending/processing/completed/failed)
- Duration, FPS, frame count

### Detection
- Individual AI detections
- Frame number, class, confidence
- Bounding box coordinates

### Zone
- Defined interaction areas
- Coordinates, zone type
- Associated with video

### TransactionEvent
- Generated transactions
- Timestamp, type, items
- Linked to video and zone

### AnalyticsFeed
- Feed configuration
- Active status, statistics
- Terminal/site settings

---

## 🔗 API Endpoints

### Analytics Video Management
```
GET  /api/analytics/videos              # List all videos
POST /api/analytics/videos/register     # Register new video
POST /api/analytics/videos/{id}/process # Start processing
GET  /api/analytics/scan-videos/{type}  # Scan directory
```

### Analytics Feeds
```
GET    /api/analytics-feeds              # List all feeds
POST   /api/analytics-feeds              # Create feed
POST   /api/analytics-feeds/{id}/start   # Start feed
POST   /api/analytics-feeds/{id}/stop    # Stop feed
DELETE /api/analytics-feeds/{id}         # Delete feed
```

---

## 💾 Backup & Export

### Export Transaction Data
Metadata JSON files contain all transaction information:
```json
{
  "video_id": 1,
  "video_filename": "banking_demo.mp4",
  "transactions": [
    {
      "timestamp": "2025-10-30T12:00:00",
      "type": "ATM_WITHDRAWAL",
      "zone": "ATM_01",
      "confidence": 0.85,
      "items": []
    }
  ]
}
```

### Backup Database
```bash
copy pos_sim.db pos_sim_backup.db
```

---

## 🎓 Best Practices

1. **Test with Short Videos First**
   - 30-60 seconds clips
   - Verify output before processing longer videos

2. **Define Clear Zones**
   - Mark ATM locations precisely
   - Define teller counter boundaries
   - Set checkout areas accurately

3. **Monitor Resource Usage**
   - GPU helps significantly if available
   - CPU processing is slower but works
   - Watch disk space for metadata

4. **Validate Transactions**
   - Review generated metadata
   - Check transaction timing
   - Verify item detection accuracy

5. **Keep Systems Separate**
   - Multi-Vertical Management = random data
   - Analytics Feeds = AI-detected data
   - Don't mix the two workflows

---

## 📱 Next Features (Planned)

- [ ] Batch queue processing
- [ ] Stop/pause detection mid-process
- [ ] Custom model training
- [ ] Transaction preview/editing
- [ ] Performance analytics
- [ ] Export to multiple formats
- [ ] Integration testing tools

---

## 🆘 Need Help?

1. Check logs in console
2. Review `PROJECT_STATUS_AND_UNDERSTANDING.md`
3. Check existing documentation in `/docs`
4. Review error messages carefully
5. Verify all dependencies installed

---

**Server Running:** ✅  
**Template Fixed:** ✅  
**Analytics Ready:** ✅  
**Ready to Process Videos:** ✅
