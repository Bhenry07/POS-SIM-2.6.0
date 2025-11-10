# Complete System Summary - POS-Sim-UI Video Analytics

## ✅ What You Have - System Overview

You have a **March Networks Searchlight demo system** with two main components:

### 1. **Multi-Vertical Management** (EXISTING - FULLY WORKING)
This is your current live demo system that streams RTSP video and generates random transactions.

**Components:**
- **RTSP Video Streaming** via MediaMTX
- **Random Transaction Generator** - Creates fake transactions
- **Transaction Sender** - Transmits transactions to Searchlight in `.txt` format
- **Vertical Feed Manager** - Manages banking, retail, QSR feeds
- **Video-Transaction Sync** - Keeps video and transactions synchronized

**Location:** `app/services/vertical_feed_manager.py`, `sender.py`, `rtsp_streamer.py`

**What it does:**
```
Video File → RTSP Stream → Searchlight
           ↓
    Random Transactions → .txt format → TCP/UDP → Searchlight
```

---

### 2. **AI Video Analytics** (NEW - MOSTLY WORKING)
This is the new AI-powered system that analyzes videos to generate realistic transactions.

**Components:**
- ✅ **YOLOv8 Detection Engine** - Detects people and objects
- ✅ **Zone Manager** - Creates ATM/Teller/POS zones automatically
- ✅ **Transaction Detector** - Generates transactions when people dwell in zones
- ✅ **Batch Processor** - Processes videos and exports metadata
- ✅ **Database Models** - Stores detections, zones, events
- ✅ **Analytics UI** - Manage and process videos
- ⚠️ **Some async/database bugs** - Being fixed

**Location:** `app/services/analytics/`, `app/routers/analytics.py`

**What it does:**
```
Video File → AI Detection → Person Tracking → Zone Analysis → Transaction Events → JSON Metadata
```

---

## 🎯 Your Goal

You want to **replace random transactions with AI-generated transactions** while keeping everything else the same.

---

## 🌉 The Bridge System (WHAT YOU NEED)

The **Analytics Feed Manager** will bridge these two systems:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      ANALYTICS FEED WORKFLOW                             │
└─────────────────────────────────────────────────────────────────────────┘

1. STAGE 1: AI PROCESSING (Done via Analytics page)
   ┌──────────────┐
   │  Video.mp4   │
   └───────┬──────┘
           ↓
   ┌──────────────────────────────────┐
   │   AI Video Analytics Engine      │
   │   - Person Detection (YOLO)      │
   │   - Object Detection (YOLO)      │
   │   - Zone Creation                │
   │   - Transaction Generation       │
   └───────┬──────────────────────────┘
           ↓
   ┌──────────────────────────────┐
   │  metadata.json               │
   │  {                           │
   │    "video_path": "...",      │
   │    "transactions": [         │
   │      {                       │
   │        "timestamp": 10.5,    │
   │        "transaction_id":     │
   │        "data": {...}         │
   │      }                       │
   │    ]                         │
   │  }                           │
   └───────┬──────────────────────┘
           
2. STAGE 2: FEED CREATION (Analytics Feeds page - NEW)
   
   User creates "Analytics Feed":
   ┌────────────────────────────────┐
   │  Feed Configuration            │
   │  - Video File ID               │
   │  - Metadata File Path          │
   │  - Vertical Type               │
   │  - Terminal Config             │
   │  - RTSP URL                    │
   │  - Transaction Dest            │
   └───────┬────────────────────────┘
           
3. STAGE 3: STREAMING (When user starts feed)
   
   ┌──────────────────────────────────────────────┐
   │      Analytics Feed Orchestrator             │
   │                                              │
   │  ┌─────────────┐      ┌──────────────────┐  │
   │  │   Video     │      │   Metadata.json  │  │
   │  │   File      │      │   (transactions) │  │
   │  └──────┬──────┘      └────────┬─────────┘  │
   │         ↓                      ↓            │
   │  ┌─────────────┐      ┌──────────────────┐  │
   │  │ RTSP Stream │      │ JSON → .txt      │  │
   │  │ (MediaMTX)  │      │ Formatter        │  │
   │  └──────┬──────┘      └────────┬─────────┘  │
   │         ↓                      ↓            │
   └─────────┼──────────────────────┼────────────┘
           ↓                      ↓
      Searchlight            Searchlight
       Video                 Transactions
```

---

## 📁 Current File Structure

```
pos-sim-ui - Live/
├── app/
│   ├── services/
│   │   ├── analytics/                    ← ✅ AI Video Analytics (Complete)
│   │   │   ├── detection_engine.py       ← YOLO detection
│   │   │   ├── batch_processor.py        ← Video processing
│   │   │   ├── transaction_detector.py   ← Transaction generation
│   │   │   └── zone_manager.py           ← Zone management
│   │   │
│   │   ├── vertical_feed_manager.py      ← ✅ Multi-Vertical (Existing)
│   │   ├── rtsp_streamer.py              ← ✅ RTSP streaming
│   │   ├── sender.py                     ← ✅ Transaction sending
│   │   │
│   │   └── analytics_feed_orchestrator.py ← ⚠️ BRIDGE (Partially implemented)
│   │
│   ├── routers/
│   │   ├── analytics.py                  ← ✅ AI Analytics API
│   │   ├── analytics_feeds.py            ← ⚠️ Bridge API (Needs fixes)
│   │   └── vertical_feeds.py             ← ✅ Multi-Vertical API
│   │
│   ├── models/
│   │   ├── analytics.py                  ← ✅ AI models (VideoFile, Detection, etc.)
│   │   └── analytics_feed.py             ← ⚠️ Bridge models (AnalyticsFeed)
│   │
│   └── templates/
│       ├── pages/analytics.html          ← ✅ AI Analytics UI
│       └── analytics_feeds.html          ← ⚠️ Bridge UI (Just fixed template path)
│
└── data/
    ├── verticals/                        ← Video source files
    │   ├── banking/videos/
    │   ├── retail/videos/
    │   └── qsr/videos/
    │
    └── analytics_output/                 ← AI output
        └── metadata/                     ← JSON metadata files
```

---

## 🔧 What Still Needs to Be Done

### 1. **Fix Async/Database Issues** (HIGH PRIORITY)
The analytics system has some async/await and SQLAlchemy session issues that need fixing.

**Errors:**
- ❌ `'AsyncSession' object has no attribute 'query'` - Using sync methods on async session
- ❌ `'AsyncSession' object has no attribute 'bulk_save_objects'` - Using sync bulk methods
- ❌ `ProcessingStatus is not JSON serializable` - Enum serialization issue
- ❌ `cannot commit transaction - SQL statements in progress` - Transaction management

**Solution:** Convert all database operations to use async SQLAlchemy methods.

---

### 2. **Complete Analytics Feed Orchestrator** (MEDIUM PRIORITY)
The bridge system is partially implemented but needs completion.

**What exists:**
- ✅ Basic feed orchestrator structure
- ✅ Database models (AnalyticsFeed table)
- ✅ API endpoints structure
- ✅ UI page structure

**What's needed:**
- ⚠️ Load metadata from JSON files
- ⚠️ Parse transaction data from JSON
- ⚠️ Convert JSON transactions to Searchlight .txt format
- ⚠️ Synchronize transactions with video timing
- ⚠️ Integrate with existing RTSP streamer
- ⚠️ Integrate with existing transaction sender

---

### 3. **Metadata Format Standardization** (LOW PRIORITY)
Ensure the JSON metadata format matches what the bridge expects.

**Current JSON format:**
```json
{
  "video_file_id": 1,
  "video_path": "path/to/video.mp4",
  "fps": 10.02,
  "duration": 68.9,
  "transactions": [
    {
      "timestamp": 10.5,
      "transaction_id": "TXN-123",
      "zone_name": "ATM_01",
      "transaction_data": { ... },
      "transaction_text": "V2|..."
    }
  ],
  "statistics": {
    "total_detections": 694,
    "total_transactions": 12
  }
}
```

---

## 🚀 Implementation Plan

### Phase 1: Fix Critical Bugs (NOW)
- [x] Fix template path (`sidebar_layout.html` → `layouts/sidebar_layout.html`)
- [ ] Fix async database operations
- [ ] Fix enum serialization
- [ ] Fix transaction commit issues

### Phase 2: Complete Bridge System (NEXT)
- [ ] Implement JSON metadata loader
- [ ] Implement Searchlight formatter (JSON → .txt)
- [ ] Wire up RTSP streaming
- [ ] Wire up transaction sender
- [ ] Test end-to-end workflow

### Phase 3: Polish & Testing (FINAL)
- [ ] Add error handling
- [ ] Add progress monitoring
- [ ] Add feed status tracking
- [ ] Test all verticals
- [ ] User documentation

---

## 📝 Quick Start (Once Fixed)

### For AI Processing:
1. Navigate to **AI Video Analytics** page
2. Click "Scan Videos" to find videos in vertical directories
3. Select a video and click "Process Video"
4. Wait for AI processing to complete
5. Metadata JSON will be saved to `data/analytics_output/metadata/`

### For Streaming (After Bridge Complete):
1. Navigate to **Analytics Feeds** page
2. Click "Create Feed"
3. Select processed video from dropdown
4. Configure terminal settings
5. Click "Create Feed"
6. Click "Start Feed" to begin streaming
7. Video streams via RTSP + AI transactions sent to Searchlight

---

## 🎓 Key Concepts

### Vertical Types
- **Banking** - ATMs, Teller stations
- **Retail** - POS terminals, checkout lanes
- **QSR** - Quick Service Restaurant, order kiosks

### Detection Zones
Areas in video where transactions occur:
- **ATM Zone** - Person approaches ATM → ATM transaction
- **Teller Zone** - Person at counter → Teller transaction  
- **POS Zone** - Person at register → POS transaction

### Transaction Events
Generated when:
1. Person detected in zone
2. Person stays for minimum dwell time (e.g., 3 seconds)
3. Transaction data generated based on vertical type
4. Transaction linked to video timestamp

### Metadata Files
JSON files containing:
- Video information
- All transaction events with timestamps
- Can be used independently of database
- Portable across systems

---

## 🛠️ Technologies Used

- **AI Detection:** YOLOv8 (Ultralytics)
- **Person Tracking:** DeepSORT algorithm
- **Video Processing:** OpenCV (cv2)
- **Database:** SQLite (async via aiosqlite)
- **ORM:** SQLAlchemy 2.0 (async)
- **Web Framework:** FastAPI
- **RTSP Streaming:** MediaMTX
- **Transaction Format:** March Networks Searchlight V1/V2

---

## 📞 Support

For questions or issues:
1. Check `ANALYTICS_WORKFLOW_STATUS.md` for status
2. Check `BRIDGE_SYSTEM_README.md` for bridge details
3. Check logs in console for errors
4. Review database with `check_db.py` script

---

**Status:** System ~80% complete. AI analytics working, bridge system needs completion and bug fixes.
