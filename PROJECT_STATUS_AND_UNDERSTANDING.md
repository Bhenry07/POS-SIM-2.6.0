# Project Status & Understanding - POS SIM UI Live

**Date:** October 30, 2025  
**Status:** Analytics System Operational, Template Issues Resolved

## 🎯 Project Overview

This is a March Networks Searchlight/Searchlight Cloud POS simulation and analytics system. It's designed to:

1. **Generate realistic transaction data** from video using AI analytics
2. **Stream video feeds** with synchronized transaction metadata  
3. **Process batch video files** to create searchable transaction data
4. **Bridge AI analytics** with existing March Networks recorders

---

## 🏗️ Current System Architecture

### Two Parallel Systems

#### 1. **Multi-Vertical Management** (Original System)
- **Purpose:** Real-time RTSP streaming with random transaction generation
- **Location:** `/multi-vertical-management` page
- **Features:**
  - Manages multiple vertical types (Banking, Retail, QSR, etc.)
  - Streams RTSP video feeds
  - Generates **random** transaction data in .txt format
  - Sends transactions to recorders via TCP/UDP
- **Status:** ✅ Fully functional and production-ready

#### 2. **Analytics Feeds** (NEW - Bridge System)
- **Purpose:** AI-driven video feeds with real transaction detection
- **Location:** `/analytics-feeds` page  
- **Features:**
  - Uses processed videos from AI Video Analytics
  - Generates **real** transaction data from AI detections
  - Bridges AI system with existing transaction senders
  - Uses same .txt format as Multi-Vertical system
- **Status:** 🟡 Built, needs testing

---

## 📊 Complete Workflow - Start to Finish

### Phase 1: Video Processing & AI Analytics

1. **Upload Videos** (`/analytics` page)
   - Videos stored in `data/verticals/{vertical_type}/videos/`
   - System scans and registers video files
   - Displays available videos for processing

2. **Process Videos with AI**
   - User clicks "Process Video" button
   - YOLOv8 model detects:
     - People (for ATM/teller transactions)
     - Objects (for retail item detection)
     - Custom zones (ATM locations, teller stations, checkout counters)
   - Detection data saved to database
   - Progress shown with percentage indicator

3. **Generate Transaction Metadata**
   - AI detections converted to transaction events
   - Events include:
     - Timestamp
     - Transaction type
     - Items/actions detected
     - Zone information
   - Metadata saved as **JSON** files
   - Format: `{video_name}_metadata.json`
   - Location: `data/verticals/{vertical_type}/metadata/`

### Phase 2: Creating Analytics Feeds

4. **Create Feed** (`/analytics-feeds` page)
   - Select a processed video (status: completed)
   - Configure feed settings:
     - Feed name
     - Vertical type
     - Terminal ID / Site ID
     - Transaction host/port
     - Optional RTSP URL
   - System creates feed configuration

5. **Start Feed Streaming**
   - Click "Start Feed" button
   - Feed orchestrator:
     - Loads transaction metadata (JSON)
     - Converts to March Networks .txt format
     - Synchronizes with video playback
     - Sends transactions via TCP/UDP
   - Real-time stats updated:
     - Transactions sent
     - Feed status
     - Current position

### Phase 3: Data Flow to Recorder

6. **Transaction Transmission**
   - Format: March Networks standard .txt format
   - Protocol: TCP or UDP (configurable)
   - Includes:
     - Transaction header
     - Items with UPC codes
     - Timestamps
     - Terminal/site information
   
7. **Recorder Integration**
   - Recorder receives transaction stream
   - Associates transactions with video
   - Data becomes searchable in Searchlight

---

## 🔧 Technical Components

### AI Detection Engine
- **Model:** YOLOv8n (nano - fast, lightweight)
- **Location:** `app/services/analytics/detection_engine.py`
- **Capabilities:**
  - Person detection
  - Object detection (80+ COCO classes)
  - Custom zone definitions
  - Batch processing support
  - Configurable confidence threshold (default: 0.5)

### Batch Processor
- **Location:** `app/services/analytics/batch_processor.py`
- **Functions:**
  - Video registration
  - AI detection coordination
  - Zone management
  - Transaction event generation
  - Metadata export (JSON format)

### Analytics Feed Orchestrator
- **Location:** `app/services/analytics/feed_orchestrator.py`
- **Functions:**
  - Feed lifecycle management (start/stop)
  - JSON metadata loading
  - Transaction format conversion
  - Video/transaction synchronization
  - Network transmission (TCP/UDP)

### Database Models
- **VideoFile:** Tracks processed videos
- **Detection:** Stores AI detection results
- **Zone:** Defines interaction areas (ATM, teller, checkout)
- **TransactionEvent:** Generated transaction records
- **AnalyticsFeed:** Feed configuration and state

---

## 📁 File Structure

```
data/
  verticals/
    banking/
      videos/              # MP4 video files
      metadata/            # JSON transaction metadata
      transactions/        # Converted .txt files (for recorder)
    retail/
      videos/
      metadata/
      transactions/
    qsr/
      videos/
      metadata/
      transactions/
```

---

## 🎨 UI Components

### Analytics Page (`/analytics`)
- Video library with scan functionality
- Process video controls
- Real-time progress indicators
- Status badges (pending/processing/completed/failed)
- Dark/light theme support

### Analytics Feeds Page (`/analytics-feeds`)
- Feed management dashboard
- Create/start/stop/delete feeds
- Real-time statistics
- Feed status indicators
- Configuration modal

### Styling
- **Framework:** March Horizons theme with sidebar navigation
- **Layout:** `layouts/sidebar_layout.html`
- **Colors:** March Networks brand palette
  - Masitee Blue: #0067AB
  - Cyan: #00AEEF
  - Persian Green: #1F9987
  - Cello Navy: #283762
- **Theme:** Auto-adapts to day/night mode

---

## 🔄 Current Status

### ✅ Completed Features
- Video scanning and registration
- AI detection with YOLOv8
- Zone-based transaction detection
- JSON metadata generation
- Analytics feeds system
- Feed orchestration
- UI with theme support
- Database models and migrations

### 🟡 In Progress
- Transaction format conversion (JSON → .txt)
- Feed synchronization testing
- Bulk processing of 100GB video library

### ❌ Known Issues
1. **Async Session Issues:** Fixed - using proper SQLAlchemy async patterns
2. **Template Path:** Fixed - using `layouts/sidebar_layout.html`
3. **lap Package:** Installed - required for YOLOv8 tracking

---

## 🚀 Next Steps

1. **Test Analytics Feed Flow**
   - Process a test video
   - Create feed from processed video
   - Verify transaction transmission

2. **Bulk Processing**
   - Process 100GB video library
   - Generate metadata for all videos
   - Validate transaction accuracy

3. **Format Verification**
   - Ensure .txt format matches existing system
   - Test with actual March Networks recorder
   - Verify Searchlight integration

4. **Enhancements**
   - Add stop/pause processing controls
   - Improve progress reporting
   - Add batch processing queue
   - Add transaction preview/validation

---

## 📋 Dependencies

### Core
- Python 3.13
- FastAPI + Uvicorn
- SQLAlchemy (async)
- Alembic (migrations)

### AI/ML
- ultralytics (YOLOv8)
- torch (PyTorch)
- opencv-python (cv2)
- numpy
- lap (for tracking)

### Frontend
- Bootstrap 5.3.3
- Bootstrap Icons
- Jinja2 templates
- Custom CSS (March Horizons theme)

---

## 🔐 Security Notes

- User authentication system in place
- Permission-based access control
- Admin/user role separation
- API endpoint protection
- Session management

---

## 📞 Integration Points

### Inputs
- MP4 video files
- Zone configurations (JSON)
- Vertical type definitions

### Outputs
- JSON metadata files
- .txt transaction files (March Networks format)
- TCP/UDP transaction streams
- RTSP video streams (optional)

### External Systems
- March Networks recorders
- Searchlight/Searchlight Cloud
- MediaMTX (RTSP server)

---

## 💡 Key Design Decisions

1. **Separate Systems:** Keep Multi-Vertical Management intact, create new Analytics Feeds system
2. **JSON Intermediate:** Generate JSON metadata first, convert to .txt on-demand
3. **Batch Processing:** No real-time requirement allows for thorough processing
4. **Zone-Based Detection:** Define areas of interest for more accurate transactions
5. **Flexible Models:** Support for custom YOLO models while providing good defaults

---

## 📊 Performance Considerations

- **Video Processing:** ~14-15 FPS on typical hardware
- **Frame Skip:** Process every 2nd frame by default (configurable)
- **Batch Size:** 50 detections per database commit
- **Database:** SQLite with async support
- **Concurrent Feeds:** Multiple feeds can run simultaneously

---

## 🛠️ Configuration

### Environment Variables
```bash
DATABASE_URL=sqlite+aiosqlite:///./pos_sim.db
```

### Detection Settings
- Confidence threshold: 0.5
- Frame skip: 2
- Model: YOLOv8n (can be upgraded to m, l, x)

### Transaction Settings
- Protocol: TCP/UDP
- Format: March Networks standard
- Port: Configurable per feed

---

This document provides a complete understanding of the system as it currently stands. The template issue has been resolved, and the server is running successfully. The Analytics Feeds system is ready for testing.
