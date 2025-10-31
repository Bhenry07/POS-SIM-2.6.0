# Analytics Feeds System - Complete Guide

## Overview
The Analytics Feeds system is a bridge between AI-generated video analytics and the Multi-Vertical Management streaming system. It allows you to:
1. Process videos with AI to detect people and objects
2. Generate transaction metadata from detections
3. Stream videos with synchronized transaction data to Searchlight recorders

## System Architecture

### Components:

1. **AI Analytics System** (`app/services/analytics/`)
   - `detection_engine.py` - YOLOv8 person/object detection
   - `zone_manager.py` - Define ROIs (ATMs, teller stations, POS terminals)
   - `transaction_detector.py` - Generate transactions from detected events
   - `batch_processor.py` - Process videos in batch mode

2. **Analytics Feeds (NEW Bridge System)** 
   - `analytics_feed_orchestrator.py` - Manages AI-driven feeds
   - `analytics_feeds.py` router - API endpoints
   - Database: Stores video metadata, detections, zones, transactions

3. **Multi-Vertical Management (Existing)**
   - Streams RTSP video
   - Sends transaction data to recorders
   - Uses random transaction generation

## Complete Workflow

### Step 1: Process Videos with AI

**Location:** `/analytics` page

1. Upload or register video files
2. Select vertical type (banking, retail, qsr)
3. Configure detection settings:
   - Person detection ✓
   - Object detection ✓
   - Frame skip (for performance)
   - Confidence threshold
4. **Process video** - AI analyzes video and:
   - Detects people and objects
   - Creates detection zones (ATMs, teller stations)
   - Generates transaction events when people interact with zones
   - Exports metadata as JSON

**Output:** JSON metadata file in `data/analytics_output/metadata/`
- Contains all detections
- Contains transaction events with timestamps
- Ready for Analytics Feeds system

### Step 2: Create Analytics Feed

**Location:** `/analytics-feeds` page

1. Click "Create Feed"
2. Configure feed:
   - **Feed Name**: Descriptive name
   - **Processed Video**: Select from videos with completed processing
   - **Vertical Type**: banking/retail/qsr
   - **Terminal ID** & **Site ID**: For transaction data
   - **RTSP URL**: Where to stream video (optional)
   - **Transaction Host/Port**: Searchlight recorder endpoint
   - **Protocol**: TCP/UDP

3. System loads the JSON metadata and creates feed configuration

### Step 3: Start Streaming Feed

1. Feed shows as "Configured"
2. Click "Start Feed"
3. System begins:
   - **Video Streaming** (if RTSP URL provided)
     - Loops video continuously
     - Streams to specified RTSP URL
   - **Transaction Delivery**
     - Reads transactions from JSON metadata
     - Sends transactions synchronized with video timestamps
     - Transactions sent in Searchlight .txt format
     - Continuously loops with video

### Step 4: Monitor Feed

- Feed status shows "Streaming"
- Stats display:
  - Total transactions in metadata
  - Transactions sent count
  - Feed uptime
- View real-time transaction delivery

### Step 5: Stop Feed

- Click "Stop Feed"
- System stops video stream and transaction delivery
- Feed returns to "Configured" state
- Can be restarted anytime

## Data Flow

```
Video File (.mp4)
    ↓
[AI Processing - YOLOv8]
    ↓
Detections (person, objects)
    ↓
[Transaction Generation]
    ↓
JSON Metadata Export
{
  "video_file": {...},
  "detections": [...],
  "zones": [...],
  "transactions": [
    {
      "transaction_id": "...",
      "timestamp": 10.5,
      "zone": "ATM_01",
      "searchlight_format": "BEGIN TRANSACTION\\n..."
    }
  ]
}
    ↓
[Analytics Feeds System]
    ↓
┌─────────────────┬────────────────────┐
│  RTSP Streaming │ Transaction Sender │
│  (Video Loop)   │ (Sync with video)  │
└─────────────────┴────────────────────┘
         ↓                  ↓
    Video Player      Searchlight Recorder
```

## Key Differences: Analytics Feeds vs Multi-Vertical Management

### Multi-Vertical Management (Existing):
- **Random Transactions**: Generates fake transactions on-the-fly
- **Purpose**: Testing/demo of Searchlight
- **Video**: Any video, transactions not related to video content
- **Location**: `data/verticals/` directory

### Analytics Feeds (NEW):
- **AI-Generated Transactions**: Based on actual detected events in video
- **Purpose**: Realistic transaction data for testing/training
- **Video**: Processed videos with AI analytics
- **Metadata**: Transactions synchronized with video timestamps
- **Location**: `data/analytics_feeds/` configurations

## File Structure

```
data/
├── analytics_output/          # AI processing output
│   └── metadata/              # JSON metadata files
│       ├── banking_video1_metadata.json
│       └── retail_video2_metadata.json
├── analytics_feeds/           # Feed configurations
│   ├── analytics_banking_1_1234567890.json
│   └── analytics_retail_2_1234567891.json
└── verticals/                 # Multi-Vertical system (existing)
    ├── banking/
    │   └── videos/
    ├── retail/
    │   └── videos/
    └── qsr/
        └── videos/
```

## Metadata JSON Format

```json
{
  "video_file": {
    "id": 1,
    "filename": "atm_lobby.mp4",
    "file_path": "/path/to/video.mp4",
    "duration": 120.5,
    "fps": 30.0,
    "vertical_type": "banking"
  },
  "detection_summary": {
    "total_detections": 450,
    "person_count": 180,
    "object_count": 270
  },
  "zones": [
    {
      "zone_id": 1,
      "zone_name": "ATM_01",
      "zone_type": "atm",
      "coordinates": {"x1": 100, "y1": 200, "x2": 300, "y2": 400}
    }
  ],
  "transactions": [
    {
      "transaction_id": "TXN_001",
      "timestamp": 10.5,
      "zone": "ATM_01",
      "event_type": "atm_transaction",
      "confidence": 0.85,
      "searchlight_format": "BEGIN TRANSACTION\nTIMESTAMP=2024-01-15T10:30:00\n..."
    }
  ]
}
```

## Configuration

### AI Detection Settings:
- **Model**: YOLOv8n (default, can use YOLOv8s/m/l/x for better accuracy)
- **Confidence Threshold**: 0.5 (adjust 0.0-1.0)
- **Frame Skip**: Process every Nth frame (1=all frames, 5=every 5th)
- **Person Detection**: Enable person tracking
- **Object Detection**: Enable object detection (products, ATMs, etc.)

### Zone Configuration:
- **Auto-create zones**: System creates default zones for vertical type
  - Banking: ATM zones, teller station zones
  - Retail: Checkout lanes, product areas
  - QSR: Order stations, pickup areas
- **Manual zones**: Define custom ROIs with coordinates

### Transaction Generation:
- **Dwell time**: Minimum time person must stay in zone (default: 3 seconds)
- **Trigger on enter/exit**: Generate transaction on zone entry or exit
- **Transaction format**: March Networks Searchlight format (.txt)

## API Endpoints

### Analytics Processing:
- `GET /api/analytics/videos` - List processed videos
- `POST /api/analytics/videos/register` - Register video file
- `POST /api/analytics/videos/{id}/process` - Start AI processing
- `GET /api/analytics/videos/{id}/status` - Get processing status
- `GET /api/analytics/videos/{id}/export` - Export metadata JSON

### Analytics Feeds:
- `GET /api/analytics-feeds` - List all feeds
- `POST /api/analytics-feeds` - Create new feed
- `POST /api/analytics-feeds/{id}/start` - Start streaming feed
- `POST /api/analytics-feeds/{id}/stop` - Stop feed
- `DELETE /api/analytics-feeds/{id}` - Delete feed
- `GET /api/analytics-feeds/{id}/status` - Get feed status

## Current Status

### ✅ Implemented:
1. AI video processing with YOLOv8
2. Person and object detection
3. Zone-based transaction generation
4. JSON metadata export with Searchlight format
5. Analytics Feeds system
6. RTSP streaming integration
7. Transaction synchronization with video
8. Feed management UI

### 🎯 Ready for Testing:
1. Process videos with AI
2. Create analytics feeds
3. Start/stop streaming
4. Monitor transaction delivery

### 📋 Next Steps:
1. **Test with your 100GB of videos**:
   - Place videos in `data/verticals/{vertical}/videos/`
   - Register and process each video
   - Review detection accuracy
   - Export metadata

2. **Fine-tune AI detection**:
   - Adjust confidence threshold
   - Define custom zones for your specific layout
   - Test different YOLO models if needed

3. **Create analytics feeds**:
   - Select processed videos
   - Configure terminal endpoints
   - Start streaming to Searchlight recorder

4. **Validate transaction data**:
   - Check transaction format matches Searchlight requirements
   - Verify timing synchronization
   - Test with Searchlight recorder

## Troubleshooting

### Video processing fails:
- Check video codec (MP4/H.264 recommended)
- Verify `ultralytics` and `lap` packages installed
- Check logs for detection errors

### No transactions generated:
- Verify zones are defined (check UI or metadata)
- Adjust dwell time if too strict
- Review detection confidence threshold

### Feed won't start:
- Verify video was processed successfully
- Check metadata JSON exists
- Verify RTSP/transaction endpoints are accessible

### Transactions not syncing with video:
- Check metadata timestamps are correct
- Verify video FPS is accurate
- Review feed logs for timing issues

## Support

- **Logs**: Check `logs/` directory for detailed error messages
- **Database**: SQLite database in `data/pos_sim.db`
- **Metadata**: Review exported JSON files for transaction data
- **UI**: Both `/analytics` and `/analytics-feeds` pages available

## Summary

You now have a complete system to:
1. **Process videos** with AI to detect people/objects
2. **Generate transactions** from detected events
3. **Create feeds** that stream video + synchronized transactions
4. **Send to Searchlight** in the correct format

The system keeps Multi-Vertical Management intact for random transaction testing while providing Analytics Feeds for realistic AI-driven transaction data.
