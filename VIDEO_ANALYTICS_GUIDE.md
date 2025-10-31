# 🎥 Video Analytics System - Complete Guide

## Overview

The Video Analytics System provides **AI-powered person and object detection** with **automatic transaction generation** from video footage. This system allows you to:

1. **Detect people** at ATMs, teller stations, and POS terminals
2. **Define detection zones** to specify where transactions occur
3. **Automatically generate realistic transaction data** based on detected events
4. **Export transaction metadata** in Searchlight-compatible format (.txt files)
5. **Batch process large video collections** (e.g., 100GB of footage)

---

## 🚀 Quick Start

### Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

This will install:
- `opencv-python` - Video processing
- `ultralytics` - YOLOv8 AI detection
- `torch` & `torchvision` - Deep learning backend

2. **Run database migration:**
```bash
alembic upgrade head
```

3. **Start the application:**
```bash
uvicorn app.main:app --reload
```

4. **Access analytics dashboard:**
```
http://localhost:8000/analytics
```

---

## 🎯 Core Features

### 1. Person Detection

Uses YOLOv8 (state-of-the-art object detection) to detect people in video frames:

- **Real-time tracking** across frames
- **Configurable confidence threshold** (default: 0.5)
- **Efficient processing** with frame skipping
- **Automatic person tracking IDs**

### 2. Detection Zones

Define zones in videos where transactions occur:

- **Zone Types:**
  - ATM
  - Teller Station
  - POS Terminal
  
- **Zone Configuration:**
  - Normalized coordinates (0-1)
  - Minimum dwell time (seconds)
  - Trigger on person enter/exit
  - Custom transaction generation rules

### 3. Transaction Generation

Automatically generates realistic transaction data when persons interact with zones:

- **Banking Transactions:**
  - ATM: Withdrawals, deposits, balance inquiries, transfers
  - Teller: Cash deposits, withdrawals, check deposits
  
- **Retail Transactions:**
  - Multiple product items
  - Realistic prices and categories
  - Tax calculations
  
- **QSR Transactions:**
  - Meal combinations
  - Sides and beverages
  - Order numbers

### 4. Metadata Export

Exports transaction data in **Searchlight-compatible format**:

- Same .txt format as existing system
- Timestamped to video
- Ready for transmission to March Networks recorder
- Works with existing Multi-Vertical Management system

---

## 📖 Usage Guide

### Register a Video

#### Via UI:
1. Go to `/analytics`
2. Click **"Register Video"**
3. Enter video file path
4. Select vertical type (Banking, Retail, QSR)
5. Click **"Register"**

#### Via API:
```bash
curl -X POST http://localhost:8000/api/analytics/videos/register \
  -H "Content-Type: application/json" \
  -d '{
    "file_path": "H:\\Videos\\bank_atm_001.mp4",
    "vertical_type": "banking",
    "terminal_id": "ATM_001"
  }'
```

### Create Detection Zones

#### Manually via API:
```bash
curl -X POST http://localhost:8000/api/analytics/videos/1/zones \
  -H "Content-Type: application/json" \
  -d '{
    "zone_name": "ATM_01",
    "zone_type": "atm",
    "x1": 0.2,
    "y1": 0.3,
    "x2": 0.5,
    "y2": 0.7,
    "min_dwell_time": 5.0
  }'
```

#### Auto-create Default Zones:
Set `auto_create_zones: true` when processing. Creates default zones automatically:
- **Banking:** 2 ATMs (top half) + 2 Tellers (bottom half)

### Process a Video

#### Single Video:
```bash
curl -X POST http://localhost:8000/api/analytics/videos/1/process \
  -H "Content-Type: application/json" \
  -d '{
    "detect_persons": true,
    "detect_objects": false,
    "auto_create_zones": true,
    "frame_skip": 2,
    "confidence_threshold": 0.5
  }'
```

#### Batch Process Multiple Videos:
```bash
curl -X POST http://localhost:8000/api/analytics/batch-process \
  -H "Content-Type: application/json" \
  -d '{
    "video_paths": [
      "H:\\Videos\\banking\\atm_001.mp4",
      "H:\\Videos\\banking\\atm_002.mp4",
      "H:\\Videos\\banking\\teller_001.mp4"
    ],
    "vertical_type": "banking",
    "auto_create_zones": true,
    "frame_skip": 2,
    "confidence_threshold": 0.5
  }'
```

### Export Transaction Data

```bash
curl -X POST http://localhost:8000/api/analytics/videos/1/export
```

This creates a `.txt` file in `data/analytics_output/` with the same format as your existing transaction system.

**Example output:**
```
-------------- SALE ---------------
StartTime: 2025-10-30T14:23:15.234
Store: 1
Terminal: ATM_001
EmployeeName: Joe
EmployeeId: 1000
Id: 1001
* ATM Withdrawal	 1 $200.00
SubTotal: $200.00

Tax: $0.00
Total: $200.00
Cash: $200.00
EndTime: 2025-10-30T14:23:28.456
```

---

## 🔧 Configuration

### Detection Settings

| Setting | Description | Default | Range |
|---------|-------------|---------|-------|
| `confidence_threshold` | Minimum detection confidence | 0.5 | 0.0-1.0 |
| `frame_skip` | Process every Nth frame | 2 | 1-30 |
| `detect_persons` | Enable person detection | true | bool |
| `detect_objects` | Enable object detection | false | bool |

**Performance Tips:**
- **frame_skip=1**: Highest accuracy, slowest (30 FPS → 1 FPS processing)
- **frame_skip=2**: Good balance (recommended)
- **frame_skip=5**: Fast processing, may miss quick events

### Zone Settings

| Setting | Description | Default | Range |
|---------|-------------|---------|-------|
| `min_dwell_time` | Minimum time in zone to trigger | 3.0s | 0.5-60s |
| `trigger_on_person_enter` | Generate transaction on enter | true | bool |
| `trigger_on_person_exit` | Generate transaction on exit | false | bool |

---

## 📊 Database Schema

### Tables

#### `video_files`
- Registered videos for processing
- Metadata: duration, fps, resolution
- Processing status and progress

#### `detection_zones`
- Zone definitions (ATMs, tellers, POS)
- Bounding box coordinates (normalized)
- Trigger settings

#### `detections`
- Individual AI detections (persons, objects)
- Bounding boxes, confidence scores
- Tracking IDs for person tracking

#### `transaction_events`
- Generated transaction events
- Links to zones and person tracks
- Transaction data (JSON + text format)

#### `analytics_jobs`
- Batch processing jobs
- Progress tracking
- Statistics (detections, events)

---

## 🎬 Example Workflow

### Process 100GB of Banking Videos

1. **Organize videos:**
```
H:\Videos\banking\
  ├── site001_atm01_20251030_080000.mp4
  ├── site001_atm02_20251030_080000.mp4
  ├── site001_teller01_20251030_080000.mp4
  └── ... (more videos)
```

2. **Create batch processing script:**
```python
import glob
import requests

# Find all videos
video_paths = glob.glob("H:/Videos/banking/*.mp4")

# Batch process
response = requests.post(
    "http://localhost:8000/api/analytics/batch-process",
    json={
        "video_paths": video_paths,
        "vertical_type": "banking",
        "auto_create_zones": True,
        "frame_skip": 2,
        "confidence_threshold": 0.5
    }
)

print(f"Processing started: {len(video_paths)} videos")
```

3. **Monitor progress:**
```bash
# Check job status
curl http://localhost:8000/api/analytics/jobs

# Check individual video status
curl http://localhost:8000/api/analytics/videos/1/status
```

4. **Export results:**
```python
# Export all videos
for video_id in range(1, 101):
    requests.post(f"http://localhost:8000/api/analytics/videos/{video_id}/export")

print("Exported to data/analytics_output/")
```

5. **Use in Multi-Vertical Management:**
   - Transaction .txt files are in `data/analytics_output/`
   - Same format as random transaction generator
   - Use with existing vertical streaming system

---

## 🔌 Integration with Searchlight

The generated transaction files are compatible with March Networks Searchlight:

### Format Compatibility

✅ **Same .txt format** as existing system  
✅ **Timestamped transactions** synced to video  
✅ **Standard transaction fields** (StartTime, Store, Terminal, Items, etc.)  
✅ **Ready for transmission** to Command recorder

### Transmission Workflow

1. **Generate transactions** from video analytics
2. **Export to .txt files** in `data/analytics_output/`
3. **Use Multi-Vertical Management** to stream:
   - RTSP video stream (existing system)
   - Transaction data from analytics (new system)
4. **Transmit to recorder** (existing sender.py)
5. **View in Searchlight** with synchronized video + metadata

---

## 🎨 UI Features

### Analytics Dashboard (`/analytics`)

**Statistics Cards:**
- Total videos registered
- Total detections made
- Total transactions generated
- Currently processing

**Quick Actions:**
- Register single video
- Batch process multiple videos
- Refresh video list
- Configure settings

**Video List:**
- Registered videos with status
- Processing progress bars
- Quick actions (Process, View Details)
- Video metadata display

**Timeline Player Integration:**
- View video with detection overlays
- See transaction markers on timeline
- Visualize zones and bounding boxes

---

## 🐛 Troubleshooting

### YOLO Model Not Found

**Error:** `FileNotFoundError: yolov8n.pt not found`

**Solution:**
```python
from ultralytics import YOLO
# Downloads model automatically on first run
model = YOLO('yolov8n.pt')
```

### Low Detection Accuracy

**Problem:** Not detecting people reliably

**Solutions:**
- Lower `confidence_threshold` (try 0.3-0.4)
- Reduce `frame_skip` (try 1 for high accuracy)
- Check video quality and lighting
- Ensure people are visible and not occluded

### Memory Issues

**Problem:** Out of memory during processing

**Solutions:**
- Increase `frame_skip` (process fewer frames)
- Process videos individually instead of batch
- Close other applications
- Use smaller videos for testing

### Slow Processing

**Problem:** Videos take too long to process

**Solutions:**
- Increase `frame_skip` (recommended: 3-5)
- Use GPU acceleration (install `torch` with CUDA support)
- Process overnight for large batches
- Consider cloud processing for very large datasets

---

## 🔮 Future Enhancements

### Planned Features

- [ ] **GPU Acceleration** - CUDA support for faster processing
- [ ] **Custom Object Detection** - Train models on specific products
- [ ] **Facial Recognition** - Track specific individuals
- [ ] **Behavioral Analytics** - Detect unusual patterns
- [ ] **Cloud Integration** - Process videos in Azure/AWS
- [ ] **Real-time Processing** - Live RTSP stream analytics
- [ ] **Advanced Tracking** - Re-ID across multiple cameras
- [ ] **Zone Editor UI** - Visual zone creation tool

### Retail Enhancements

- [ ] **Product Recognition** - Detect specific retail products
- [ ] **Cart Analysis** - Track items in shopping cart
- [ ] **Checkout Automation** - Auto-generate checkout transactions
- [ ] **Self-Checkout Monitoring** - Detect suspicious behavior

---

## 📝 API Reference

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/analytics/videos/register` | Register video file |
| POST | `/api/analytics/videos/{id}/zones` | Create detection zone |
| GET | `/api/analytics/videos/{id}/zones` | Get zones for video |
| POST | `/api/analytics/videos/{id}/process` | Process single video |
| POST | `/api/analytics/batch-process` | Batch process videos |
| GET | `/api/analytics/videos/{id}/status` | Get processing status |
| GET | `/api/analytics/videos/{id}/events` | Get transaction events |
| POST | `/api/analytics/videos/{id}/export` | Export transactions |
| GET | `/api/analytics/videos` | List all videos |
| GET | `/api/analytics/jobs` | List processing jobs |

### Full API documentation available at:
```
http://localhost:8000/docs
```

---

## 💡 Tips & Best Practices

1. **Start small:** Test with 1-2 videos before batch processing
2. **Use appropriate frame_skip:** Balance speed vs accuracy
3. **Create good zones:** Accurate zone placement = better transactions
4. **Monitor progress:** Check `/api/analytics/jobs` regularly
5. **Validate results:** Review generated transactions before export
6. **Backup original videos:** Keep originals before processing
7. **Organize output:** Use descriptive names for export files

---

## 📚 Additional Resources

- [YOLOv8 Documentation](https://docs.ultralytics.com/)
- [OpenCV Python Tutorials](https://docs.opencv.org/master/d6/d00/tutorial_py_root.html)
- [March Networks Searchlight API](https://www.marchnetworks.com/)
- [POS-Sim-UI Main Documentation](./README.md)

---

## 🤝 Support

For questions or issues with the Video Analytics System:

1. Check this guide first
2. Review API documentation at `/docs`
3. Check application logs in `app/utils/logger.py`
4. Open an issue on GitHub with:
   - Video specifications
   - Processing settings used
   - Error messages
   - Expected vs actual behavior

---

**Version:** 1.0.0  
**Last Updated:** October 30, 2025  
**Author:** POS-Sim-UI Development Team
