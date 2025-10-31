# Analytics Workflow Guide

## Complete End-to-End Workflow

This guide explains the complete workflow from raw video files to streaming RTSP with AI-generated transactions.

---

## Overview

```
Raw Video Files → AI Processing → JSON Metadata → Analytics Feed → RTSP Stream + Transactions
```

---

## Step-by-Step Workflow

### Stage 1: Video Preparation

#### 1.1 Organize Video Files
Place your video files in the appropriate vertical directory:

```
data/verticals/
├── banking/videos/
│   ├── atm_video_001.mp4
│   ├── atm_video_002.mp4
│   └── teller_video_001.mp4
├── retail/videos/
│   └── checkout_video_001.mp4
└── qsr/videos/
    └── counter_video_001.mp4
```

**Supported formats**: MP4, AVI, MOV  
**Recommended**: 1920x1080, 30fps, H.264 codec

---

### Stage 2: AI Video Processing

#### 2.1 Access Analytics Management
1. Navigate to **Analytics** page in the UI
2. The system will automatically scan for videos in vertical directories

#### 2.2 Register Videos
1. Select vertical type (Banking, Retail, QSR)
2. Click **"Scan for Videos"**
3. Videos will appear in the list with status "Pending"
4. Select video(s) to process

#### 2.3 Configure Processing
Set processing parameters:
- **Detect Persons**: ✓ (required for transaction detection)
- **Detect Objects**: ✓ (optional, for retail product detection)
- **Auto-create Zones**: ✓ (recommended for first-time processing)
- **Frame Skip**: 2-5 (higher = faster but less accurate)
- **Confidence Threshold**: 0.5 (default)

#### 2.4 Start Processing
1. Click **"Process Video"** button
2. Processing will run in background
3. Monitor progress bar (percentage complete)
4. View real-time detection stats

**Processing Time**: ~2-5 minutes per minute of video (depends on hardware)

#### 2.5 Review Results
After processing completes:
- **Total Detections**: Number of objects/persons detected
- **Total Transactions**: Number of transaction events generated
- **Processing Time**: Duration of analysis
- **Export Path**: Location of JSON metadata file

---

### Stage 3: Review & Export

#### 3.1 View Detection Zones
- Review automatically created zones (ATM, Teller, Checkout, etc.)
- Verify zone placement and coverage
- Adjust zones if needed (future enhancement)

#### 3.2 Review Transactions
- Click on processed video to view transaction events
- Each event includes:
  - Timestamp (video time)
  - Zone name (ATM_01, TELLER_01, etc.)
  - Transaction type
  - Confidence score
  - Person track ID

#### 3.3 JSON Metadata Export
Processing automatically exports JSON metadata to:
```
data/analytics_output/metadata/{vertical}_{timestamp}_metadata.json
```

**JSON Structure**:
```json
{
  "video_file": {
    "filename": "atm_video_001.mp4",
    "vertical_type": "banking",
    "duration": 120.5,
    "fps": 30.0,
    "terminal_id": "ATM_001"
  },
  "zones": [
    {
      "zone_name": "ATM_01",
      "zone_type": "atm",
      "bbox": [0.1, 0.2, 0.45, 0.8]
    }
  ],
  "transactions": [
    {
      "timestamp": 15.3,
      "transaction_id": "TXN_001",
      "zone_name": "ATM_01",
      "person_track_id": 42,
      "confidence": 0.92
    }
  ]
}
```

---

### Stage 4: Analytics Feed Configuration (Future)

> **Note**: This stage is part of the bridge system currently in design phase.

#### 4.1 Create Analytics Feed
1. Navigate to **Analytics Feeds** page
2. Click **"Create New Feed"**
3. Configure feed:
   - Feed Name
   - Select processed video
   - Select vertical type
   - Choose terminals to stream to

#### 4.2 Configure Terminals
For each terminal:
- Terminal ID (e.g., "ATM_001")
- Site ID
- RTSP URL (e.g., "rtsp://localhost:8554/banking/atm_001")
- Transaction Endpoint (Searchlight recorder URL)

#### 4.3 Configure Sync Settings
- **Sync Mode**: Frame-perfect (recommended)
- **Sync Offset**: 0ms (adjust if needed)
- **Transaction Format**: Searchlight V1 or V2
- **Video Loop**: Enable for continuous playback
- **Playback Speed**: 1.0x (real-time)

---

### Stage 5: Start Streaming (Future)

#### 5.1 Validate Configuration
System validates:
- ✓ Video file exists
- ✓ Metadata file exists
- ✓ RTSP URL is available
- ✓ Transaction endpoint is reachable
- ✓ Terminal configuration is valid

#### 5.2 Start Feed
1. Click **"Start Feed"** button
2. System will:
   - Convert JSON transactions to Searchlight format
   - Start RTSP video stream
   - Begin synchronized transaction delivery

#### 5.3 Monitor Feed
View real-time metrics:
- **Stream Status**: Active / Inactive
- **Video Position**: Current playback time
- **Transactions Sent**: Count and rate
- **Sync Accuracy**: Timing drift
- **Errors**: Any delivery failures

---

## Current vs. Future State

### ✅ Currently Available

**Stage 1: Video Preparation**
- ✓ Video organization
- ✓ Format support

**Stage 2: AI Processing**
- ✓ Video registration
- ✓ Person detection (YOLO)
- ✓ Object detection (YOLO)
- ✓ Zone creation (auto)
- ✓ Transaction generation
- ✓ Progress monitoring

**Stage 3: Export**
- ✓ JSON metadata export
- ✓ Transaction data
- ✓ Detection statistics

### 🚧 In Development

**Stage 4: Analytics Feed (Bridge System)**
- ⏳ Feed configuration UI
- ⏳ Terminal mapping
- ⏳ Sync settings

**Stage 5: Streaming**
- ⏳ Searchlight format converter
- ⏳ RTSP integration
- ⏳ Transaction delivery
- ⏳ Real-time monitoring

---

## Comparison: Random vs. Analytics Mode

### Random Transaction Mode (Current Multi-Vertical)
```
Video File → RTSP Stream → Random Transaction Generator → Searchlight
```
**Pros**:
- Simple setup
- No processing required
- Works immediately

**Cons**:
- Transactions not tied to video content
- Not realistic for demos
- Limited scenario control

### Analytics Transaction Mode (New)
```
Video File → AI Processing → JSON Metadata → Analytics Feed → Searchlight
```
**Pros**:
- Transactions match video events
- Realistic scenarios
- Repeatable
- High accuracy

**Cons**:
- Requires video processing
- Additional setup steps
- Processing time

---

## Use Cases

### Banking
**Scenario**: ATM and Teller transactions
- Detect persons at ATM
- Generate withdraw/deposit transactions
- Detect persons at teller window
- Generate banking transactions

**Metadata Generated**:
- Transaction type (ATM/Teller)
- Amount (based on dwell time)
- Transaction ID
- Timestamp

### Retail
**Scenario**: Checkout transactions
- Detect persons at checkout
- Detect items on counter (optional)
- Generate POS transaction with line items

**Metadata Generated**:
- Items detected
- Quantities
- Prices
- Payment method

### QSR (Quick Service Restaurant)
**Scenario**: Counter service
- Detect persons at counter
- Detect menu board viewing
- Generate order transactions

**Metadata Generated**:
- Order items
- Order total
- Service time

---

## Best Practices

### Video Selection
✓ Choose videos with clear person visibility  
✓ Good lighting conditions  
✓ Stable camera angle  
✓ Representative scenarios  
✗ Avoid very long videos (>5 min) for initial testing  
✗ Avoid low resolution (<720p)  

### Zone Configuration
✓ Position zones to cover interaction areas  
✓ Set appropriate dwell times (ATM: 5s, Teller: 8s)  
✓ Avoid overlapping zones  
✓ Test with sample video first  

### Processing Settings
✓ Start with frame_skip=2 for balance  
✓ Use confidence=0.5 as baseline  
✓ Enable person detection always  
✓ Enable object detection for retail only  

### Feed Configuration
✓ Use descriptive feed names  
✓ Map one video per terminal initially  
✓ Enable looping for continuous demos  
✓ Monitor first few loops for accuracy  

---

## Troubleshooting

### Video Processing Issues

**Problem**: "No persons detected"
- **Solution**: Lower confidence threshold, reduce frame skip

**Problem**: "Processing very slow"
- **Solution**: Increase frame skip, use smaller video

**Problem**: "No transactions generated"
- **Solution**: Verify zones cover person movement areas, adjust dwell times

### Feed Issues (Future)

**Problem**: "Transactions out of sync with video"
- **Solution**: Adjust sync offset, verify frame rate

**Problem**: "RTSP stream not starting"
- **Solution**: Check MediaMTX is running, verify RTSP URL

**Problem**: "Transactions not reaching recorder"
- **Solution**: Verify recorder endpoint, check network connectivity

---

## Performance Considerations

### Processing Performance
- **CPU**: YOLO detection is CPU-intensive
- **RAM**: 4-8GB required for large videos
- **Storage**: Temporary files during processing

### Streaming Performance
- **Network**: ~5-10 Mbps per RTSP stream
- **CPU**: Minimal for playback
- **Concurrent Feeds**: Up to 10-20 per server (depends on hardware)

---

## Data Storage

### Locations

```
data/
├── analytics_output/
│   ├── metadata/              # JSON metadata files
│   │   └── banking_20250130_143000_metadata.json
│   └── transactions/          # Searchlight .txt files (future)
│       └── banking_20250130_143000_transactions.txt
├── verticals/
│   └── banking/
│       ├── videos/            # Source videos
│       └── video_metadata/    # Legacy metadata
└── database/
    └── pos_sim.db            # Video files, detections, events
```

### Cleanup
- **Processed Videos**: Keep originals, optionally compress
- **JSON Metadata**: Keep for reprocessing
- **Temporary Files**: Auto-deleted after processing
- **Database**: Grows with detections (plan for cleanup strategy)

---

## Next Steps

### Immediate (Current System)
1. Upload videos to vertical directories
2. Process videos with AI analytics
3. Review generated metadata

### Soon (Bridge System Implementation)
1. Create analytics feeds
2. Configure streaming
3. Start delivering to Searchlight

### Future Enhancements
1. Custom zone editor
2. Real-time analytics
3. Advanced object detection
4. Multi-camera correlation

---

## Support & Resources

### Documentation
- [AI Analytics Bridge Design](../technical/AI_ANALYTICS_BRIDGE_DESIGN.md)
- [Video Analytics Guide](../guides/VIDEO_ANALYTICS_GUIDE.md)
- [Multi-Vertical Guide](../guides/VERTICALS_WORKFLOW_GUIDE.md)

### Code References
- AI Processing: `app/services/analytics/`
- Multi-Vertical: `app/services/vertical_feed_manager.py`
- RTSP Streaming: `app/services/rtsp_streamer.py`
- Transaction Sender: `app/services/sender.py`

---

**Document Version**: 1.0  
**Created**: 2025-01-30  
**Last Updated**: 2025-01-30  
**Status**: Current (Stages 1-3), Proposed (Stages 4-5)
