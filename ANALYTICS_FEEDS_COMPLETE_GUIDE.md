# Analytics Feeds Complete Guide

## Overview

The Analytics Feeds system bridges AI-generated transaction metadata with the existing Multi-Vertical Management system. This allows you to:

1. Process videos with AI (person detection, object detection)
2. Generate transaction metadata from detected events
3. Stream that metadata to recorders in the March Networks Searchlight format

## Complete Workflow (End-to-End)

### Step 1: AI Video Analytics (Process Videos)
**Page:** `/analytics`

1. **Register Videos**
   - Click "Scan Videos" for a vertical (e.g., Banking)
   - System scans `data/verticals/{vertical}/videos/` directory
   - Videos are registered in the database

2. **Process Videos with AI**
   - Select a registered video
   - Click "Process" button
   - AI detection runs:
     - YOLOv8 person detection
     - Object detection (ATM, products, etc.)
     - Frame-by-frame analysis
   - Progress bar shows real-time status (% complete)
   - Detections saved to database

3. **Define Detection Zones** (Optional)
   - After processing, define zones (ATM area, teller stations, checkout)
   - System uses these zones to determine transactions
   - For banking: detects person near ATM zone = transaction
   - For retail: detects person at checkout with products = transaction

4. **Generate Transaction Events**
   - System analyzes detections within zones
   - Creates transaction events with timestamps
   - Generates transaction metadata (items, amounts, etc.)
   - **Saves to:** `data/analytics_metadata/{video_id}_transactions.json`

### Step 2: Analytics Feeds (Bridge System)
**Page:** `/analytics-feeds`

1. **Create Analytics Feed**
   - Click "Create Feed" button
   - Fill in feed configuration:
     - **Feed Name:** Descriptive name (e.g., "Banking Demo Feed")
     - **Processed Video:** Select video with completed AI processing
     - **Vertical Type:** Banking, Retail, or QSR
     - **Terminal ID:** e.g., TERMINAL01
     - **Site ID:** e.g., SITE001
     - **RTSP URL:** (Optional) For video streaming
     - **Transaction Host/Port:** Where to send transactions (e.g., localhost:8080)
     - **Protocol:** TCP or UDP

2. **Start Feed**
   - Click "Start Feed" button on a configured feed
   - System starts:
     - Loading transaction metadata from JSON
     - Streaming transactions in Searchlight .txt format
     - Syncing with video playback (if RTSP provided)
     - Looping continuously

3. **Monitor Feed**
   - View real-time stats:
     - Total transactions
     - Transactions sent
     - Feed status (streaming/configured/error)
   - Auto-refreshes every 5 seconds

4. **Stop Feed**
   - Click "Stop Feed" to pause streaming
   - Transactions stop being sent
   - Can restart later

### Step 3: Transaction Data Format

**JSON Metadata Format** (Saved by AI Analytics):
```json
{
  "video_id": 1,
  "video_filename": "banking_video.mp4",
  "vertical_type": "banking",
  "transactions": [
    {
      "transaction_id": "TXN_001",
      "timestamp": "2025-10-30T12:00:00Z",
      "zone_name": "ATM_01",
      "items": [
        {
          "sku": "WITHDRAWAL",
          "description": "Cash Withdrawal",
          "amount": 100.00
        }
      ],
      "total_amount": 100.00,
      "detection_confidence": 0.85
    }
  ]
}
```

**Searchlight .txt Format** (Sent to Recorder):
```
TERMINAL01^SITE001^TXN_001^2025-10-30 12:00:00^100.00^WITHDRAWAL^Cash Withdrawal
```

## System Architecture

### AI Analytics Components

1. **Detection Engine** (`app/services/analytics/detection_engine.py`)
   - YOLOv8 model for object/person detection
   - Configurable confidence threshold
   - Frame sampling for performance
   - Progress tracking

2. **Batch Processor** (`app/services/analytics/batch_processor.py`)
   - Video registration and management
   - Zone-based transaction detection
   - Metadata generation and saving
   - Database management

3. **Models** (`app/models/analytics.py`)
   - VideoFile: Stores video information
   - Detection: Individual object detections
   - DetectionZone: Area definitions for transactions
   - TransactionEvent: Generated transaction data

### Analytics Feeds Components

1. **Feed Orchestrator** (`app/services/analytics_feed_orchestrator.py`)
   - Feed lifecycle management
   - Transaction streaming
   - Video/transaction synchronization
   - Status monitoring

2. **Feed Router** (`app/routers/analytics_feeds.py`)
   - RESTful API endpoints
   - Create, start, stop, delete feeds
   - Status queries

3. **Feed Models**
   - Stored as JSON files in `data/analytics_feeds/`
   - Each feed has unique feed_id
   - Configuration persists across restarts

## Current Features

✅ **Video Processing**
- Automatic video scanning from vertical directories
- YOLOv8 person and object detection
- Progress tracking with percentage indicator
- Async processing (doesn't block UI)

✅ **Zone Management**
- Define detection zones (ATM, teller, checkout, etc.)
- Automatic zone creation for banking vertical
- Zone-based transaction detection

✅ **Transaction Generation**
- AI-driven transaction event detection
- JSON metadata output format
- Configurable items and amounts
- Confidence scoring

✅ **Feed Management**
- Create multiple feeds from processed videos
- Start/stop streaming independently
- Real-time status monitoring
- Automatic transaction synchronization

✅ **Searchlight Integration**
- Compatible with March Networks Searchlight
- .txt format output (as used in Multi-Vertical system)
- TCP/UDP protocol support
- Video + transaction synchronization

## Data Flow

```
Video File
    ↓
[1] AI Analytics (/analytics)
    ↓
Detections → Zones → Transaction Events
    ↓
JSON Metadata (saved to disk)
    ↓
[2] Analytics Feeds (/analytics-feeds)
    ↓
Load JSON → Convert to .txt format
    ↓
Stream to Recorder (TCP/UDP)
    ↓
March Networks Searchlight
```

## Directory Structure

```
data/
├── verticals/
│   ├── banking/
│   │   └── videos/
│   │       └── banking_video.mp4  # Source videos
│   ├── retail/
│   │   └── videos/
│   └── qsr/
│       └── videos/
├── analytics_metadata/
│   └── 1_transactions.json  # Generated transaction data
└── analytics_feeds/
    └── feed_12345.json  # Feed configurations
```

## API Endpoints

### AI Analytics
- `GET /api/analytics/scan-videos/{vertical}` - Scan videos in vertical directory
- `GET /api/analytics/videos` - List all registered videos
- `POST /api/analytics/videos/register` - Register a video manually
- `POST /api/analytics/videos/{id}/process` - Process video with AI
- `GET /api/analytics/videos/{id}/detections` - Get detection results

### Analytics Feeds
- `GET /api/analytics-feeds` - List all feeds
- `POST /api/analytics-feeds` - Create new feed
- `POST /api/analytics-feeds/{id}/start` - Start streaming feed
- `POST /api/analytics-feeds/{id}/stop` - Stop streaming feed
- `GET /api/analytics-feeds/{id}/status` - Get feed status
- `DELETE /api/analytics-feeds/{id}` - Delete feed

## Comparison with Multi-Vertical System

### Multi-Vertical Management (Original)
- **Purpose:** Simulate live POS/ATM environments
- **Data Source:** Random transaction generation
- **Use Case:** Testing, demos, development
- **Video:** Live RTSP streams
- **Transactions:** Generated on-the-fly

### Analytics Feeds (New Bridge System)
- **Purpose:** Use AI-analyzed videos with real transaction patterns
- **Data Source:** AI-generated metadata from video analysis
- **Use Case:** Realistic test data, ML training, system testing
- **Video:** Recorded videos (optionally streamed via RTSP)
- **Transactions:** Pre-generated from AI analysis, played back in sync

### Key Difference
- **Multi-Vertical:** Simulates a POS/ATM system
- **Analytics Feeds:** Replays analyzed transactions from real video footage

Both systems output the **same .txt format** for Searchlight compatibility!

## Configuration

### AI Detection Settings
Located in detection engine initialization:

```python
confidence_threshold = 0.5  # Detection confidence (0.0-1.0)
frame_skip = 2  # Process every Nth frame (1=all frames, 2=every other)
model = "yolov8n.pt"  # YOLOv8 nano model (fastest)
```

### Zone Configuration
Zones define where transactions occur:

```python
# Banking example
zones = [
    {
        "name": "ATM_01",
        "type": "atm",
        "bbox": [100, 100, 300, 400]  # [x, y, width, height]
    }
]
```

### Feed Configuration
Stored in `data/analytics_feeds/{feed_id}.json`:

```json
{
  "feed_id": "feed_12345",
  "feed_name": "Banking Demo Feed",
  "video_file_id": 1,
  "vertical_type": "banking",
  "terminal_config": {
    "terminal_id": "TERMINAL01",
    "site_id": "SITE001",
    "transaction_host": "localhost",
    "transaction_port": 8080,
    "transaction_protocol": "tcp"
  }
}
```

## Troubleshooting

### "No processed videos available"
- Go to `/analytics` page
- Scan videos for your vertical
- Process at least one video completely

### "Failed to create feed"
- Ensure video processing is complete (status = "completed")
- Check that transaction metadata JSON exists
- Verify terminal configuration is valid

### "Feed won't start"
- Check transaction host/port are accessible
- Verify JSON metadata file exists
- Look for errors in console logs

### "No transactions being sent"
- Ensure feed is in "streaming" status
- Check transaction metadata has events
- Verify network connectivity to recorder

## Next Steps

1. **Test the Complete Workflow**
   - Process a banking video
   - Create a feed
   - Start streaming
   - Verify transactions in Searchlight

2. **Extend Object Detection**
   - Train custom models for specific products
   - Add retail item recognition
   - Improve accuracy with zone tuning

3. **Advanced Features**
   - Real-time analytics (not just batch)
   - Multi-camera synchronization
   - Custom transaction rules

## Files Changed/Created

### Updated Files
- `app/templates/analytics_feeds.html` - Fixed template extends
- Added console logging for debugging

### Key Files to Reference
- `app/services/analytics/detection_engine.py` - AI detection logic
- `app/services/analytics/batch_processor.py` - Video processing
- `app/services/analytics_feed_orchestrator.py` - Feed management
- `app/routers/analytics.py` - AI analytics API
- `app/routers/analytics_feeds.py` - Feeds API
- `app/models/analytics.py` - Database models

## Questions Answered

**Q: What is the work flow process after video is processed?**
A: See "Complete Workflow" above - you create a feed from the processed video, then start streaming.

**Q: Why not generate .txt directly?**
A: JSON is more flexible for future use, editing, and debugging. The bridge system converts it to .txt when streaming.

**Q: How to keep data in sync with video?**
A: Each transaction event has a timestamp relative to video start. The feed orchestrator plays them back at the correct time.

**Q: Can this work with existing RTSP streams?**
A: Yes! You can optionally provide an RTSP URL when creating a feed to stream video alongside transactions.

**Q: How is this different from Multi-Vertical?**
A: Multi-Vertical generates random data live. Analytics Feeds replays AI-analyzed data from recorded videos. Both output the same format.

## Support

For issues or questions, check the application logs:
```
[2025-10-30 12:00:00] INFO analytics: Processing started for video 1
[2025-10-30 12:00:05] INFO detection_engine: Progress: 28.8% (199/690 frames)
[2025-10-30 12:00:15] INFO batch_processor: Generated 45 transaction events
[2025-10-30 12:00:20] INFO analytics_feeds: Feed feed_12345 started streaming
```

---

**Last Updated:** October 30, 2025
**Version:** 1.0
**Status:** ✅ Fully Functional
