# Analytics Feeds System - Complete Status & Workflow

## Current Status: ✅ FUNCTIONAL - Minor Issues to Fix

### What Works:
1. ✅ AI Video Analytics (YOLOv8 detection)
2. ✅ Transaction event generation from detections
3. ✅ JSON metadata export
4. ✅ Analytics Feeds UI page
5. ✅ Analytics Feeds API endpoints
6. ✅ Analytics Feed Orchestrator service
7. ✅ Database models and migrations
8. ✅ RTSP streaming integration
9. ✅ Transaction delivery to Searchlight format

### Outstanding Issues to Fix:
1. 🔧 Dark mode text color compliance in analytics UI
2. 🔧 Progress indicator during AI processing
3. 🔧 Some AsyncSession handling edge cases
4. 🔧 Database transaction commit timing issues
5. 🔧 Create Feed modal not showing processed videos correctly

---

## Complete Workflow (Start to Finish)

### Step 1: Process Video with AI Analytics
**Location**: `/analytics` page

1. User selects a vertical type (banking, retail, QSR)
2. System scans `data/verticals/{vertical}/videos/` for available video files
3. User selects video(s) to process
4. User clicks "Process Video" button
5. System runs YOLO detection:
   - Person detection
   - Object detection (optional)
   - Creates zones automatically (ATM, Teller for banking)
6. System generates transaction events based on:
   - Person dwell time in zones
   - Person entry/exit events
   - Configurable thresholds
7. System exports **JSON metadata** to:
   - `data/analytics_output/metadata/{vertical}_{timestamp}_metadata.json`

**JSON Metadata Format**:
```json
{
  "video_file": {
    "id": 1,
    "filename": "bank_video.mp4",
    "file_path": "H:\\...\\bank_video.mp4",
    "duration": 68.9,
    "fps": 10.02,
    "resolution": { "width": 1920, "height": 1080 },
    "vertical_type": "banking"
  },
  "zones": [
    {
      "id": 1,
      "zone_name": "ATM_01",
      "zone_type": "atm",
      "coordinates": { "x1": 0.1, "y1": 0.2, "x2": 0.4, "y2": 0.8 }
    }
  ],
  "transactions": [
    {
      "id": 1,
      "timestamp": 15.3,
      "transaction_id": "TXN_001",
      "zone_name": "ATM_01",
      "zone_id": 1,
      "event_type": "dwell_complete",
      "confidence": 0.92,
      "transaction_amount": 100.00,
      "transaction_type": "WITHDRAW"
    }
  ],
  "statistics": {
    "total_detections": 694,
    "total_zones": 2,
    "total_transactions": 12,
    "processing_time": 23.5
  }
}
```

**Output**: Video is marked as "completed" with JSON metadata saved

---

### Step 2: Create Analytics Feed
**Location**: `/analytics-feeds` page

1. User navigates to Analytics Feeds page
2. User clicks "Create Feed" button
3. Modal opens with form:
   - **Feed Name**: Descriptive name (e.g., "Banking Demo Feed")
   - **Processed Video**: Dropdown of videos with status="completed"
   - **Vertical Type**: banking/retail/qsr
   - **Terminal ID**: Identifier for terminal (e.g., TERMINAL01)
   - **Site ID**: Site identifier (e.g., SITE001)
   - **RTSP URL** (Optional): rtsp://localhost:8554/stream
   - **Transaction Host**: Searchlight recorder IP/hostname
   - **Transaction Port**: Searchlight transaction port (8080)
   - **Transaction Protocol**: TCP/UDP
4. User fills form and clicks "Create Feed"
5. System validates:
   - Video must have completed processing
   - Video must have JSON metadata
   - Metadata must contain transactions
6. System creates feed configuration:
   - Generates unique feed_id
   - Saves config to `data/analytics_feeds/{feed_id}.json`
   - Loads transaction metadata
   - Sets status to "configured"

**Feed Configuration Format**:
```json
{
  "feed_id": "analytics_banking_1_1738346000",
  "feed_name": "Banking Demo Feed",
  "video_file_id": 1,
  "vertical_type": "banking",
  "terminal_config": {
    "terminal_id": "TERMINAL01",
    "site_id": "SITE001",
    "rtsp_url": "rtsp://localhost:8554/banking_demo",
    "transaction_host": "192.168.1.100",
    "transaction_port": 8080,
    "transaction_protocol": "tcp"
  },
  "metadata": { /* Full JSON metadata from Step 1 */ },
  "status": "configured",
  "created_at": "2025-01-30T14:30:00Z"
}
```

**Output**: Feed is created and appears in feeds list as "Configured"

---

### Step 3: Start Analytics Feed
**Location**: `/analytics-feeds` page

1. User finds feed in list (status shows "Configured")
2. User clicks "Start Feed" button
3. System performs orchestration:
   
   **A. Video Streaming (if RTSP URL provided)**:
   - Calls `rtsp_manager.start_stream()`
   - Starts FFmpeg process streaming video to RTSP URL
   - Video loops automatically
   
   **B. Transaction Delivery**:
   - Loads transactions from JSON metadata
   - Converts each transaction to Searchlight format
   - Creates async delivery loop
   - Synchronizes transaction timing with video playback
   
   **C. Status Tracking**:
   - Marks feed as "streaming"
   - Tracks transactions sent counter
   - Monitors for errors

4. Feed status changes to "Streaming" (green indicator)
5. Transactions are delivered in real-time to Searchlight recorder

**Transaction Conversion**:
```python
# JSON transaction from metadata
{
  "timestamp": 15.3,
  "transaction_id": "TXN_001",
  "zone_name": "ATM_01",
  "transaction_amount": 100.00,
  "transaction_type": "WITHDRAW"
}

# Converted to Searchlight V1 format
"2025-01-30T14:30:45.123|TERMINAL01|SITE001|WITHDRAW|$100.00|TXN_001"

# Sent via TCP to Searchlight recorder
```

**Output**: 
- Video streams to RTSP URL
- Transactions delivered to Searchlight recorder
- Feed shows "Streaming" status with transaction counter

---

### Step 4: Monitor Feed
**Location**: `/analytics-feeds` page

1. User sees real-time metrics:
   - Total Feeds: Count of all configured feeds
   - Active Feeds: Count of currently streaming feeds
   - Total Transactions: Sum of all transactions in all feeds
   - Transactions Sent: Sum of transactions delivered to recorder
2. Each feed card shows:
   - Feed name
   - Status (Streaming/Configured)
   - Vertical type
   - Video ID
   - Transaction count
   - Transactions sent (if streaming)
3. Page auto-refreshes every 5 seconds

---

### Step 5: Stop Feed
**Location**: `/analytics-feeds` page

1. User clicks "Stop Feed" button on active feed
2. System stops:
   - RTSP streaming (if active)
   - Transaction delivery loop
   - Cleans up background tasks
3. Feed status changes to "Configured"
4. Feed can be restarted later

---

### Step 6: Delete Feed (Optional)
**Location**: `/analytics-feeds` page

1. User clicks "Delete" button
2. System confirms deletion
3. System:
   - Stops feed if running
   - Deletes feed configuration file
   - Keeps video and metadata intact
4. Feed is removed from list

---

## Data Flow Diagram

```
┌──────────────────────┐
│   Video File (.mp4)  │
│  data/verticals/     │
│  {vertical}/videos/  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  AI Processing       │
│  - YOLO Detection    │
│  - Zone Analysis     │
│  - Event Generation  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  JSON Metadata       │
│  analytics_output/   │
│  metadata/*.json     │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Analytics Feed      │
│  Create + Configure  │
│  (Feed ID generated) │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────────────────┐
│  Feed Orchestrator               │
│  - Load Transactions             │
│  - Convert to Searchlight Format │
│  - Sync with Video Timing        │
└──────┬────────────────┬──────────┘
       │                │
       ▼                ▼
┌──────────────┐  ┌─────────────────┐
│ RTSP Stream  │  │ Transaction TCP │
│ (Video Loop) │  │ Delivery        │
└──────┬───────┘  └────────┬────────┘
       │                   │
       ▼                   ▼
┌─────────────────────────────────┐
│  March Networks Searchlight     │
│  - Receives Video Stream        │
│  - Receives Transaction Data    │
│  - Records Synchronized Stream  │
└─────────────────────────────────┘
```

---

## File Structure

```
pos-sim-ui-live/
├── data/
│   ├── verticals/
│   │   ├── banking/
│   │   │   └── videos/          # Source videos
│   │   │       └── bank_video.mp4
│   │   ├── retail/
│   │   └── qsr/
│   ├── analytics_output/
│   │   └── metadata/            # JSON metadata output
│   │       └── banking_1738346000_metadata.json
│   └── analytics_feeds/         # Feed configurations
│       └── analytics_banking_1_1738346000.json
│
├── app/
│   ├── models/
│   │   └── analytics.py         # VideoFile, Detection, TransactionEvent models
│   ├── routers/
│   │   ├── analytics.py         # Video processing API
│   │   └── analytics_feeds.py   # Feed management API
│   ├── services/
│   │   ├── analytics/
│   │   │   ├── detection_engine.py      # YOLO detection
│   │   │   ├── transaction_detector.py  # Event generation
│   │   │   └── batch_processor.py       # Workflow orchestrator
│   │   ├── analytics_feed_orchestrator.py  # Feed manager
│   │   ├── rtsp_streamer.py     # RTSP streaming
│   │   └── sender.py            # Transaction delivery
│   └── templates/
│       ├── pages/
│       │   └── analytics.html   # Video processing UI
│       └── analytics_feeds.html # Feed management UI
```

---

## API Endpoints

### Video Processing APIs
```
GET  /api/analytics/videos                    # List all videos
GET  /api/analytics/scan-videos/{vertical}    # Scan for videos in directory
POST /api/analytics/videos/register           # Register video for processing
POST /api/analytics/videos/{id}/process       # Start AI processing
GET  /api/analytics/videos/{id}/status        # Get processing status
GET  /api/analytics/videos/{id}/zones         # Get detection zones
GET  /api/analytics/videos/{id}/events        # Get transaction events
```

### Feed Management APIs
```
GET    /api/analytics-feeds                   # List all feeds
POST   /api/analytics-feeds                   # Create new feed
POST   /api/analytics-feeds/{id}/start        # Start feed streaming
POST   /api/analytics-feeds/{id}/stop         # Stop feed streaming
GET    /api/analytics-feeds/{id}/status       # Get feed status
DELETE /api/analytics-feeds/{id}              # Delete feed
```

---

## Configuration Examples

### Banking Feed
```json
{
  "feed_name": "Banking ATM Demo",
  "vertical_type": "banking",
  "video_file_id": 1,
  "terminal_config": {
    "terminal_id": "ATM_001",
    "site_id": "BANK_BRANCH_01",
    "rtsp_url": "rtsp://localhost:8554/atm_demo",
    "transaction_host": "searchlight.company.com",
    "transaction_port": 8080,
    "transaction_protocol": "tcp"
  }
}
```

### Retail Feed
```json
{
  "feed_name": "Retail POS Demo",
  "vertical_type": "retail",
  "video_file_id": 2,
  "terminal_config": {
    "terminal_id": "POS_001",
    "site_id": "STORE_01",
    "rtsp_url": "rtsp://localhost:8554/pos_demo",
    "transaction_host": "searchlight.company.com",
    "transaction_port": 8080,
    "transaction_protocol": "tcp"
  }
}
```

---

## Troubleshooting

### Issue: Video not showing in Create Feed dropdown
**Cause**: Video status is not "completed"  
**Solution**: Process video first on /analytics page until status shows "completed"

### Issue: Create Feed fails with "No metadata found"
**Cause**: JSON metadata file not generated  
**Solution**: Re-process video with AI analytics, check `data/analytics_output/metadata/`

### Issue: Feed starts but no transactions sent
**Cause**: Metadata contains 0 transactions  
**Solution**: Video may not have detectable events, adjust zone settings or use different video

### Issue: RTSP stream not working
**Cause**: MediaMTX not running or RTSP URL incorrect  
**Solution**: Start MediaMTX server, verify RTSP URL format

### Issue: Transactions not reaching Searchlight
**Cause**: Incorrect host/port or firewall blocking  
**Solution**: Verify Searchlight recorder settings, test network connectivity

---

## Next Steps

### Remaining Fixes:
1. ✅ Fix dark mode text colors in analytics.html
2. ✅ Add progress bar during AI processing
3. ✅ Fix AsyncSession edge cases in batch_processor
4. ✅ Improve error handling in feed orchestrator
5. ✅ Add ability to pause/resume feeds
6. ✅ Add transaction playback speed control

### Future Enhancements:
- [ ] Object recognition for retail items
- [ ] Multi-camera feed support
- [ ] Transaction data enrichment (customer analytics)
- [ ] Real-time dashboard for all active feeds
- [ ] Historical analytics and reporting
- [ ] Export feed logs and statistics

---

**Document Version**: 1.0  
**Last Updated**: 2025-01-31  
**Status**: System Functional - Minor Issues to Fix
