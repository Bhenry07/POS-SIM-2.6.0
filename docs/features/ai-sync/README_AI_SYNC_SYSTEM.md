# AI Sync Video Analytics System 🎬🤖

## Overview

A complete AI-powered video analytics system that generates realistic transaction data synchronized with video playback. Built for March Networks Searchlight and similar video surveillance/transaction systems.

**Generate transaction data from videos using AI, then stream both video + transactions perfectly synchronized.**

---

## What This System Does

```
📹 Your Videos  →  🤖 AI Analysis  →  📊 Transaction Data  →  🎬 Synchronized Streaming
```

1. **Process videos** with YOLO AI to detect people, objects, zones
2. **Generate transactions** based on person dwell time in zones (ATMs, tellers, registers)
3. **Export metadata** in JSON format with transaction details
4. **Stream video** via RTSP with synchronized transaction data
5. **Send to recorder** in Searchlight-compatible format

---

## Quick Start

### 1. Start the System
```bash
cd "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live"
python run_app.py
```

### 2. Process a Video
- Open http://localhost:8090
- Go to **Analytics** page
- Click **"Scan Videos"** → Select vertical (e.g., Banking)
- Click **"Register"** next to video
- Click **"Process"** → Wait for 100%
- ✅ Metadata generated!

### 3. Configure & Stream
- Go to **Multi-Vertical Management** page
- Select your vertical (e.g., Banking)
- Click **⚙️** on terminal → Select **"AI Sync"** mode
- Choose metadata file → **Save**
- Click **▶️** to start streaming
- ✅ Video + transactions now streaming!

---

## Key Features

### 🎯 AI Video Analytics
- **YOLOv8n** object detection (80 classes)
- **Person tracking** across frames
- **Zone detection** (ATMs, tellers, registers)
- **Dwell time** calculation
- **Confidence scoring**

### 💰 Transaction Generation
- **Automatic** transaction creation from video
- **Zone-based** detection (ATM withdrawals, teller deposits, etc.)
- **Realistic** amounts and types
- **Timestamp** accurate to frame level
- **Searchlight-compatible** format

### 🎬 Synchronized Streaming
- **RTSP video** streaming via MediaMTX
- **AI Sync mode** - transactions perfectly timed with video
- **Loop support** - video and transactions loop together
- **Multi-terminal** - run many streams simultaneously
- **Mixed modes** - AI Sync + Random on different terminals

### 📊 Metadata Export
- **JSON format** with all transaction details
- **Video information** (duration, FPS, resolution)
- **Zone definitions** (locations, types, thresholds)
- **Statistics** (detections, confidence, processing time)
- **Searchlight format** included for each transaction

---

## System Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                      VIDEO FILES (MP4)                        │
│           data/verticals/{vertical}/videos/                   │
└───────────────────────────┬──────────────────────────────────┘
                            │
                            ↓
┌──────────────────────────────────────────────────────────────┐
│               ANALYTICS PAGE (AI Processing)                  │
│  • YOLO Detection • Person Tracking • Zone Creation          │
│  • Transaction Generation • Metadata Export                   │
└───────────────────────────┬──────────────────────────────────┘
                            │
                            ↓
┌──────────────────────────────────────────────────────────────┐
│            METADATA FILES (Transaction Data)                  │
│         data/analytics_output/metadata/*.json                 │
│  • Video info • Zones • Transactions • Statistics            │
└───────────────────────────┬──────────────────────────────────┘
                            │
                            ↓
┌──────────────────────────────────────────────────────────────┐
│    MULTI-VERTICAL MANAGEMENT (Stream Configuration)          │
│  • Configure AI Sync mode • Select metadata • Set targets    │
└───────────────────────────┬──────────────────────────────────┘
                            │
                            ↓
┌──────────────────────────────────────────────────────────────┐
│          RUNTIME (Synchronized Streaming)                     │
│  ┌────────────────┐         ┌────────────────────┐          │
│  │ RTSP Video     │  SYNC   │ AI Transactions    │          │
│  │ MediaMTX       │◄───────►│ TCP/UDP/HTTP       │          │
│  └────────────────┘         └────────────────────┘          │
└───────────────────────────┬──────────────────────────────────┘
                            │
                            ↓
┌──────────────────────────────────────────────────────────────┐
│              YOUR RECORDER / SEARCHLIGHT                      │
│  • Receives video stream • Receives transactions             │
│  • Perfect synchronization • Search by transaction           │
└──────────────────────────────────────────────────────────────┘
```

---

## Documentation

### 📚 Start Here
- **START_HERE_COMPLETE_GUIDE.md** - Complete system overview ⭐ **START HERE**
- **QUICK_START_AI_SYNC.md** - 5-minute quick start guide
- **VISUAL_WALKTHROUGH.md** - Step-by-step visual guide
- **QUICK_REFERENCE_CARD.md** - Quick button/icon reference

### 📖 Detailed Guides
- **HOW_TO_START_STREAMS_AND_TRANSACTIONS.md** - Detailed streaming guide
- **AI_SYNC_MULTI_VERTICAL_COMPLETE.md** - Full technical documentation
- **QUICK_START_ANALYTICS_FEEDS.md** - Analytics feeds system
- **VIDEO_ANALYTICS_GUIDE.md** - Video processing details

### 📝 Reference
- **QUICK_REFERENCE_CARD.md** - Button/icon quick reference
- **ANALYTICS_FEEDS_COMPLETE_GUIDE.md** - Analytics feeds details
- **TRANSACTION_PARSER_README.md** - Transaction format details

---

## File Locations

| What | Where |
|------|-------|
| **Videos** | `data/verticals/{vertical}/videos/*.mp4` |
| **Metadata** | `data/analytics_output/metadata/*.json` |
| **Config** | `data/verticals/{vertical}/config.json` |
| **Database** | `data/app.db` |
| **Logs** | Server console output |

---

## Technology Stack

### Backend
- **Python 3.13** - Core application
- **FastAPI** - Web framework
- **SQLAlchemy** - Database ORM (async)
- **Ultralytics YOLO** - AI object detection
- **OpenCV** - Video processing
- **MediaMTX** - RTSP streaming server

### Frontend
- **HTML/CSS/JavaScript** - UI
- **Bootstrap 5** - UI framework
- **Font Awesome/Bootstrap Icons** - Icons
- **Jinja2** - Template engine

### AI/ML
- **YOLOv8n** - Lightweight object detection model
- **COCO dataset** - Pre-trained on 80 object classes
- **PyTorch** - ML framework (via Ultralytics)
- **GPU acceleration** - CUDA support (optional)

---

## Requirements

### Minimum
- Windows 10/11 or Linux
- Python 3.10+
- 4 CPU cores
- 8GB RAM
- 10GB free disk space

### Recommended
- Windows 11 or Ubuntu 22.04
- Python 3.13
- 8+ CPU cores
- 16GB+ RAM
- NVIDIA GPU with CUDA
- SSD storage

---

## Installation

### 1. Clone/Navigate to Project
```bash
cd "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live"
```

### 2. Create Virtual Environment
```bash
python -m venv .venv
.\.venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
pip install ultralytics lap
```

### 4. Initialize Database
```bash
alembic upgrade head
```

### 5. Start Application
```bash
python run_app.py
```

### 6. Access UI
```
http://localhost:8090
```

---

## Usage Examples

### Example 1: Banking ATM Video

**Video**: 60-second clip of ATM area with 3 transactions

**Processing:**
```bash
# 1. Place video in data/verticals/banking/videos/atm_video.mp4
# 2. Open Analytics page
# 3. Scan → Register → Process
# 4. Wait for completion
```

**Result:**
```json
{
  "zones": [
    {"zone_id": "zone_atm_1", "zone_name": "ATM_01"}
  ],
  "transactions": [
    {
      "timestamp": 12.5,
      "transaction_type": "atm_withdrawal",
      "amount": 100.00,
      "zone_name": "ATM_01"
    },
    {
      "timestamp": 28.3,
      "transaction_type": "atm_withdrawal",
      "amount": 200.00,
      "zone_name": "ATM_01"
    },
    {
      "timestamp": 47.8,
      "transaction_type": "atm_balance_inquiry",
      "amount": 0.00,
      "zone_name": "ATM_01"
    }
  ]
}
```

**Streaming:**
```bash
# Configure terminal for AI Sync → Select metadata → Start stream
# Transactions send at 12.5s, 28.3s, and 47.8s (synced with video)
```

### Example 2: Retail Store Video

**Video**: 90-second clip of checkout area with 5 purchases

**Processing:**
- Detects 2 registers
- Creates zones: REGISTER_01, REGISTER_02
- Generates 5 sale transactions
- Exports metadata

**Streaming:**
- Configure 2 terminals (one per register)
- Both use same video but different zones
- Each sends their register's transactions
- Perfect synchronization

### Example 3: Multi-Terminal Banking Branch

**Setup:**
- 2 Teller stations (AI Sync)
- 1 ATM (AI Sync)
- 1 Customer service desk (Random)

**Configuration:**
```
Terminal 1: Teller 1    → AI Sync → teller1_video_metadata.json → 8 txns
Terminal 2: Teller 2    → AI Sync → teller2_video_metadata.json → 12 txns
Terminal 3: ATM 1       → AI Sync → atm1_video_metadata.json → 6 txns
Terminal 4: Service Desk → Random → Every 10 minutes
```

**Result:** 4 simultaneous streams, realistic multi-location banking scenario

---

## Configuration

### Terminal Configuration (config.json)

```json
{
  "terminals": [
    {
      "terminal_id": "BA001_Register1",
      "terminal_name": "Register 1",
      "video_file": "banking_video.mp4",
      "rtsp_url": "stream001",
      "transaction_mode": "ai_sync",
      "ai_metadata_file": "banking_video_metadata.json",
      "transaction_control": {
        "target_host": "192.168.1.100",
        "target_port": 8080,
        "protocol": "tcp"
      }
    }
  ]
}
```

### Processing Configuration

```python
# In detection_engine.py
confidence_threshold = 0.5  # Detection confidence (0-1)
frame_skip = 2             # Process every 2nd frame
iou_threshold = 0.45       # Overlap threshold for NMS
```

### Zone Configuration

```python
# In zone_manager.py
dwell_threshold = 30.0     # Seconds to trigger transaction
amount_range = (50, 500)   # Transaction amount range
```

---

## API Endpoints

### Video Analytics
```bash
GET    /api/analytics/videos              # List all videos
POST   /api/analytics/videos/register     # Register new video
POST   /api/analytics/videos/{id}/process # Process with AI
GET    /api/analytics/scan-videos/{vert}  # Scan directory
DELETE /api/analytics/videos/{id}         # Delete video
```

### Multi-Vertical Management
```bash
GET  /api/verticals/{vert}/config                           # Get config
POST /api/verticals/{vert}/terminals/{term}/set-transaction-mode  # Set mode
GET  /api/verticals/{vert}/metadata-files                   # List metadata
POST /api/verticals/{vert}/terminals/{term}/start-transactions    # Start txns
POST /api/verticals/{vert}/terminals/{term}/stop-transactions     # Stop txns
```

### RTSP Streaming
```bash
POST /api/rtsp/start  # Start stream
POST /api/rtsp/stop   # Stop stream
GET  /api/rtsp/status # Get status
```

---

## Troubleshooting

### Issue: Module not found
```bash
# Install missing packages
pip install ultralytics lap opencv-python
```

### Issue: Processing is slow
```bash
# Increase frame skip in detection_engine.py
frame_skip = 5  # Process every 5th frame instead of 2nd
```

### Issue: No transactions generated
```bash
# Check dwell threshold and confidence
# Lower thresholds in zone_manager.py and detection_engine.py
```

### Issue: Stream won't start
```bash
# Check MediaMTX is running
http://localhost:8889

# Check video file exists
# Verify config.json paths
```

---

## Performance

### Processing Speed
- **CPU**: 1 minute of video = 30-60 seconds
- **GPU**: 1 minute of video = 10-20 seconds
- **Frame skip 2**: ~15 FPS processing
- **Frame skip 5**: ~30 FPS processing

### System Resources
- **RAM**: 2-4GB per video being processed
- **CPU**: 50-80% usage during processing
- **GPU**: 40-60% usage (if available)
- **Disk**: ~1MB metadata per minute of video

### Scalability
- **Concurrent processing**: 1-3 videos (depends on RAM)
- **Concurrent streaming**: 10+ terminals (depends on network)
- **Database**: Handles millions of detections
- **Metadata**: Thousands of JSON files

---

## Advanced Features

### Custom YOLO Models
```python
# In detection_engine.py
model_path = "path/to/custom_model.pt"
yolo_model = YOLO(model_path)
```

### Custom Zones
```json
{
  "zones": [
    {
      "zone_id": "custom_1",
      "zone_name": "VIP_Area",
      "zone_type": "custom",
      "bbox": [100, 200, 400, 600],
      "dwell_threshold": 20.0
    }
  ]
}
```

### Custom Transaction Logic
```python
# In transaction_detector.py
def _generate_custom_transaction(self, zone, dwell_time):
    # Your logic here
    return transaction
```

---

## Roadmap

### Planned Features
- ✨ UI for drawing zones on video
- ✨ Real-time video analytics (live streams)
- ✨ Product recognition (retail SKU detection)
- ✨ Face detection and anonymization
- ✨ Queue management analytics
- ✨ Heatmap generation
- ✨ Advanced reporting dashboards
- ✨ Cloud deployment support
- ✨ Mobile app for monitoring

---

## Support

### Documentation
- Read the markdown files in the project root
- Check inline code comments
- Review API endpoint descriptions

### Logs
- Server console output
- Browser console (F12)
- MediaMTX web interface

### Community
- GitHub Issues (if applicable)
- Internal support channels
- Email support

---

## License

Proprietary - March Networks Internal Use

---

## Credits

**Developed for**: March Networks  
**Purpose**: Searchlight testing and demonstration  
**Technology**: YOLO AI + FastAPI + MediaMTX  
**Version**: 1.0  
**Last Updated**: November 1, 2025

---

## Quick Links

- 🏠 **Main App**: http://localhost:8090
- 🎥 **MediaMTX**: http://localhost:8889
- 📊 **Analytics**: http://localhost:8090/analytics
- 🎬 **Multi-Vertical**: http://localhost:8090/multi-vertical-management
- 📡 **Analytics Feeds**: http://localhost:8090/analytics-feeds

---

**🎉 Everything you need to generate realistic transaction data from videos! 🎉**

**Read START_HERE_COMPLETE_GUIDE.md for detailed information.**
