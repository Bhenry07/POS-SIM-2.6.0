# System Architecture Diagram

## Complete System Overview

```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                         POS-SIM-UI ARCHITECTURE                            ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┌───────────────────────────────────────────────────────────────────────────┐
│                          USER INTERFACE (Web UI)                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │  Analytics   │  │ Multi-Vertical│  │  Analytics   │  │ Timeline     │ │
│  │ Management   │  │ Management    │  │   Feeds      │  │   Player     │ │
│  │  (Current)   │  │   (Current)   │  │  (Future)    │  │  (Current)   │ │
│  └──────┬───────┘  └───────┬───────┘  └───────┬──────┘  └──────────────┘ │
└─────────┼───────────────────┼───────────────────┼─────────────────────────┘
          │                   │                   │
          │                   │                   │
┌─────────▼───────────────────▼───────────────────▼─────────────────────────┐
│                          FASTAPI BACKEND                                   │
│  ┌──────────────────────────────────────────────────────────────────────┐ │
│  │                        ROUTERS (API Layer)                           │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │ │
│  │  │ /analytics   │  │ /verticals   │  │ /analytics-  │             │ │
│  │  │              │  │              │  │  feeds       │             │ │
│  │  │  (Current)   │  │  (Current)   │  │  (Future)    │             │ │
│  │  └──────┬───────┘  └───────┬──────┘  └──────┬───────┘             │ │
│  └─────────┼───────────────────┼─────────────────┼──────────────────────┘ │
└───────────┼───────────────────┼─────────────────┼────────────────────────┘
            │                   │                 │
            │                   │                 │
┌───────────▼───────────────────▼─────────────────▼────────────────────────┐
│                        BUSINESS LOGIC LAYER                                │
│                                                                            │
│  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓  │
│  ┃ ✅ STAGE 1-3: AI VIDEO ANALYTICS (COMPLETE)                       ┃  │
│  ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛  │
│  ┌────────────────────────────────────────────────────────────────────┐  │
│  │  Analytics Services (/app/services/analytics/)                     │  │
│  │                                                                     │  │
│  │  ┌──────────────────┐   ┌──────────────────┐                      │  │
│  │  │ Detection Engine │   │ Transaction      │                      │  │
│  │  │                  │   │ Detector         │                      │  │
│  │  │ - YOLO Person    │   │                  │                      │  │
│  │  │ - YOLO Object    │   │ - Zone based     │                      │  │
│  │  │ - Tracking       │   │ - Dwell time     │                      │  │
│  │  │ - Frame process  │   │ - Event gen      │                      │  │
│  │  └────────┬─────────┘   └─────────┬────────┘                      │  │
│  │           │                       │                                │  │
│  │           └───────────┬───────────┘                                │  │
│  │                       │                                            │  │
│  │           ┌───────────▼────────────┐                               │  │
│  │           │  Batch Processor       │                               │  │
│  │           │                        │                               │  │
│  │           │  - Video registration  │                               │  │
│  │           │  - Process pipeline    │                               │  │
│  │           │  - JSON export ✅      │                               │  │
│  │           │  - DB storage          │                               │  │
│  │           └────────────┬───────────┘                               │  │
│  └────────────────────────┼─────────────────────────────────────────┘  │
│                            │                                            │
│                            ▼                                            │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │         JSON Metadata Output (Current Output)                   │   │
│  │  {                                                               │   │
│  │    "video_file": {...},                                          │   │
│  │    "zones": [...],                                               │   │
│  │    "transactions": [                                             │   │
│  │      {                                                           │   │
│  │        "timestamp": 15.3,                                        │   │
│  │        "transaction_id": "TXN_001",                              │   │
│  │        "zone_name": "ATM_01",                                    │   │
│  │        "confidence": 0.92                                        │   │
│  │      }                                                           │   │
│  │    ]                                                             │   │
│  │  }                                                               │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                            │                                            │
│                            │                                            │
│  ┏━━━━━━━━━━━━━━━━━━━━━━━━▼━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓  │
│  ┃ 🚧 STAGE 4-5: BRIDGE SYSTEM (TO BE BUILT)                      ┃  │
│  ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛  │
│  ┌────────────────────────────────────────────────────────────────────┐  │
│  │  Analytics Feed Manager (NEW)                                      │  │
│  │  /app/services/analytics_feed_manager.py                           │  │
│  │                                                                     │  │
│  │  ┌─────────────────────────────────────────────────────────────┐  │  │
│  │  │  1. Load JSON Metadata                                       │  │  │
│  │  │     └─ Read from: data/analytics_output/metadata/*.json      │  │  │
│  │  │                                                               │  │  │
│  │  │  2. Parse Transactions                                        │  │  │
│  │  │     └─ Extract: timestamp, zone, type, confidence            │  │  │
│  │  │                                                               │  │  │
│  │  │  3. Convert Format  ──────►  Searchlight Formatter           │  │  │
│  │  │                              (NEW Component)                  │  │  │
│  │  │                                                               │  │  │
│  │  │  4. Map to Terminals                                          │  │  │
│  │  │     └─ Config: terminal_id, rtsp_url, recorder_endpoint      │  │  │
│  │  │                                                               │  │  │
│  │  │  5. Register Feed                                             │  │  │
│  │  │     └─ Create: analytics_feeds record in DB                  │  │  │
│  │  └─────────────────────────────────────────────────────────────┘  │  │
│  └───────────────────────────────┬─────────────────────────────────────┘  │
│                                  │                                        │
│                                  ▼                                        │
│  ┌────────────────────────────────────────────────────────────────────┐  │
│  │  Searchlight Formatter (NEW)                                        │  │
│  │  /app/services/analytics/searchlight_formatter.py                  │  │
│  │                                                                     │  │
│  │  Input: JSON Transaction                                           │  │
│  │  {                                                                  │  │
│  │    "timestamp": 15.3,                                              │  │
│  │    "transaction_id": "TXN_001",                                    │  │
│  │    "zone_name": "ATM_01",                                          │  │
│  │    "metadata": {"amount": 100.00, "type": "WITHDRAW"}             │  │
│  │  }                                                                  │  │
│  │                                                                     │  │
│  │  ↓ CONVERSION ↓                                                    │  │
│  │                                                                     │  │
│  │  Output: Searchlight Text Format                                   │  │
│  │  "2025-01-30T14:30:45.123|ATM_001|SITE_001|WITHDRAW|$100.00|TXN_001" │
│  │                                                                     │  │
│  └───────────────────────────────┬─────────────────────────────────────┘  │
│                                  │                                        │
│                                  ▼                                        │
│  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓  │
│  ┃ ✅ EXISTING: MULTI-VERTICAL SYSTEM                                ┃  │
│  ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛  │
│  ┌────────────────────────────────────────────────────────────────────┐  │
│  │  Vertical Feed Manager                                              │  │
│  │  /app/services/vertical_feed_manager.py (MODIFY)                   │  │
│  │                                                                     │  │
│  │  Current Modes:                                                     │  │
│  │  ├─ "random"     → Random transaction generation                   │  │
│  │  └─ "ai_sync"    → Video cue synchronization                       │  │
│  │                                                                     │  │
│  │  New Mode (TO ADD):                                                 │  │
│  │  └─ "ai_analytics" → Use AI-generated metadata                     │  │
│  │                                                                     │  │
│  └───────────────────────────────┬─────────────────────────────────────┘  │
│                                  │                                        │
│          ┌───────────────────────┼────────────────────────┐              │
│          │                       │                        │              │
│          ▼                       ▼                        ▼              │
│  ┌──────────────┐     ┌──────────────────┐     ┌─────────────────┐     │
│  │  RTSP        │     │  Transaction     │     │  Video Sync     │     │
│  │  Streamer    │     │  Sender          │     │  Manager        │     │
│  │              │     │                  │     │                 │     │
│  │ - MediaMTX   │     │ - Format trans   │     │ - Cue system    │     │
│  │ - H.264      │     │ - HTTP delivery  │     │ - Timing sync   │     │
│  │ - Multiple   │     │ - Error retry    │     │ - Loop control  │     │
│  │   streams    │     │ - Logging        │     │                 │     │
│  └──────┬───────┘     └─────────┬────────┘     └────────┬────────┘     │
└─────────┼──────────────────────┼───────────────────────┼───────────────┘
          │                      │                       │
          │                      │                       │
┌─────────▼──────────────────────▼───────────────────────▼───────────────┐
│                      EXTERNAL SYSTEMS                                   │
│                                                                         │
│  ┌──────────────────┐              ┌────────────────────────────────┐  │
│  │  MediaMTX        │              │  March Networks Searchlight    │  │
│  │  RTSP Server     │              │  Recorder                      │  │
│  │                  │              │                                │  │
│  │  Input:          │              │  Input:                        │  │
│  │  - Video stream  │              │  - RTSP stream                 │  │
│  │  - 1920x1080     │              │  - Transaction data (.txt)     │  │
│  │  - 30fps         │              │                                │  │
│  │                  │              │  Processing:                   │  │
│  │  Output:         │              │  - Video indexing              │  │
│  │  - RTSP URL      │              │  - Transaction correlation     │  │
│  │  - Multiple      │              │  - Searchable archive          │  │
│  │    clients       │              │  - Real-time analytics         │  │
│  └──────────────────┘              └────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagram

### Complete Workflow from Video to Searchlight

```
┌─────────────────────────────────────────────────────────────────────────┐
│  STAGE 1: VIDEO UPLOAD                                                  │
└─────────────────────────────────────────────────────────────────────────┘
          │
          │  User uploads: banking_atm_001.mp4
          ▼
   data/verticals/banking/videos/banking_atm_001.mp4
          │
          │
┌─────────▼───────────────────────────────────────────────────────────────┐
│  STAGE 2: AI PROCESSING (✅ COMPLETE)                                   │
└─────────────────────────────────────────────────────────────────────────┘
          │
          ├─► Detection Engine
          │   └─► YOLO detects persons at frames: 45, 67, 89, ...
          │
          ├─► Zone Manager
          │   └─► Creates zones: ATM_01, TELLER_01
          │
          ├─► Transaction Detector
          │   └─► Generates events when person in zone > 5 seconds
          │
          └─► Batch Processor
              └─► Exports JSON metadata
          │
          ▼
   data/analytics_output/metadata/banking_20250130_143000_metadata.json
   {
     "video_file": {...},
     "zones": [
       {"zone_name": "ATM_01", "bbox": [0.1, 0.2, 0.45, 0.8]}
     ],
     "transactions": [
       {
         "timestamp": 15.3,
         "transaction_id": "TXN_001",
         "zone_name": "ATM_01",
         "metadata": {"amount": 100.00, "type": "WITHDRAW"}
       },
       {
         "timestamp": 42.7,
         "transaction_id": "TXN_002",
         "zone_name": "ATM_01",
         "metadata": {"amount": 200.00, "type": "DEPOSIT"}
       }
     ]
   }
          │
          │
┌─────────▼───────────────────────────────────────────────────────────────┐
│  STAGE 3: BRIDGE CONVERSION (🚧 TO BE BUILT)                           │
└─────────────────────────────────────────────────────────────────────────┘
          │
          ├─► Analytics Feed Manager
          │   └─► Loads JSON metadata
          │   └─► Validates video file exists
          │   └─► Creates feed configuration
          │
          ├─► Searchlight Formatter
          │   └─► Converts JSON transaction to text format
          │   └─► Input:  {"timestamp": 15.3, "type": "WITHDRAW", ...}
          │   └─► Output: "2025-01-30T14:30:45.123|ATM_001|SITE_001|WITHDRAW|$100.00|TXN_001"
          │
          └─► Exports to .txt file
          │
          ▼
   data/analytics_output/transactions/banking_20250130_143000_transactions.txt
   2025-01-30T14:30:15.300|ATM_001|SITE_001|WITHDRAW|$100.00|TXN_001
   2025-01-30T14:30:42.700|ATM_001|SITE_001|DEPOSIT|$200.00|TXN_002
          │
          │
┌─────────▼───────────────────────────────────────────────────────────────┐
│  STAGE 4: FEED REGISTRATION (🚧 TO BE BUILT)                           │
└─────────────────────────────────────────────────────────────────────────┘
          │
          │  User creates analytics feed:
          │  - Feed Name: "Banking ATM Demo"
          │  - Video: banking_atm_001.mp4
          │  - Terminal: ATM_001
          │  - RTSP URL: rtsp://localhost:8554/banking/atm_001
          │  - Recorder: http://recorder-ip:port/transactions
          │
          ├─► Database: INSERT INTO analytics_feeds ...
          │   └─► Stores feed configuration
          │
          └─► Database: INSERT INTO analytics_feed_mappings ...
              └─► Stores terminal mappings
          │
          │
┌─────────▼───────────────────────────────────────────────────────────────┐
│  STAGE 5: START STREAMING (🚧 TO BE BUILT)                             │
└─────────────────────────────────────────────────────────────────────────┘
          │
          │  User clicks "Start Feed"
          │
          ├──────────────────────────┬────────────────────────────────┐
          │                          │                                │
          ▼                          ▼                                ▼
   ┌──────────────┐         ┌─────────────────┐            ┌────────────────┐
   │  RTSP        │         │  Transaction    │            │  Sync          │
   │  Streamer    │         │  Sender         │            │  Manager       │
   │              │         │                 │            │                │
   │  Streams:    │         │  Loads .txt:    │            │  Timestamps:   │
   │  video.mp4   │         │  line 1: 15.3s  │            │  Video: 15.3s  │
   │  ──────────► │         │  line 2: 42.7s  │            │  Send TXN_001  │
   │  RTSP URL    │         │                 │            │                │
   │              │         │  Sends to:      │            │  Video: 42.7s  │
   │  Loop: Yes   │         │  Recorder       │            │  Send TXN_002  │
   │  Speed: 1.0x │         │                 │            │                │
   └──────┬───────┘         └────────┬────────┘            └────────┬───────┘
          │                          │                              │
          │                          │                              │
          └──────────────────────────┴──────────────────────────────┘
                                     │
                                     │
┌────────────────────────────────────▼─────────────────────────────────────┐
│  STAGE 6: DELIVERY TO SEARCHLIGHT (✅ EXISTING)                         │
└─────────────────────────────────────────────────────────────────────────┘
          │
          ├─► RTSP Stream: rtsp://localhost:8554/banking/atm_001
          │   └─► March Networks Recorder subscribes
          │   └─► Video displayed live and recorded
          │
          └─► Transaction Data: HTTP POST to recorder
              └─► "2025-01-30T14:30:15.300|ATM_001|SITE_001|WITHDRAW|$100.00|TXN_001"
              └─► Searchlight correlates transaction with video timestamp
              └─► Indexed and searchable in Searchlight UI
          │
          ▼
   ┌────────────────────────────────────────────────────────────┐
   │  March Networks Searchlight                                │
   │                                                            │
   │  ┌──────────────────────────────────────────────────────┐ │
   │  │  Live Video Playback                                 │ │
   │  │  ┌─────────────────────────────────────────────────┐ │ │
   │  │  │                                                  │ │ │
   │  │  │     [Video shows person at ATM]                 │ │ │
   │  │  │                                                  │ │ │
   │  │  └─────────────────────────────────────────────────┘ │ │
   │  │                                                       │ │
   │  │  Timeline with Transactions:                         │ │
   │  │  ├─► 00:15.3 - WITHDRAW $100.00 [TXN_001]           │ │
   │  │  └─► 00:42.7 - DEPOSIT  $200.00 [TXN_002]           │ │
   │  │                                                       │ │
   │  │  Search: "WITHDRAW" → Found 1 result at 00:15.3     │ │
   │  └──────────────────────────────────────────────────────┘ │
   └────────────────────────────────────────────────────────────┘
```

---

## Component Interaction Map

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    COMPONENT DEPENDENCIES                                │
└─────────────────────────────────────────────────────────────────────────┘

analytics.html                      analytics_feeds.html (NEW)
     │                                     │
     │ GET /api/analytics/videos           │ GET /api/analytics-feeds
     │ POST /api/analytics/videos/process  │ POST /api/analytics-feeds
     │                                     │ POST /api/analytics-feeds/{id}/start
     ▼                                     ▼
analytics.py (router)               analytics_feeds.py (router) (NEW)
     │                                     │
     │ calls                               │ calls
     ▼                                     ▼
batch_processor.py                  analytics_feed_manager.py (NEW)
     │                                     │
     ├─► detection_engine.py               ├─► searchlight_formatter.py (NEW)
     ├─► transaction_detector.py           ├─► vertical_feed_manager.py (modify)
     ├─► zone_manager.py                   └─► sender.py (modify)
     │
     │ exports
     ▼
JSON metadata file ──────────────────┬─► analytics_feed_manager.py (loads)
                                     │
                                     └─► searchlight_formatter.py (converts)
                                         │
                                         ▼
                                    .txt transactions ──┐
                                                        │
vertical_feed_manager.py                                │
     │                                                  │
     ├─► rtsp_streamer.py (streams video)              │
     ├─► sender.py (sends transactions) ◄──────────────┘
     └─► video_sync_manager.py (syncs timing)
              │
              ▼
      March Networks Searchlight
```

---

## Database Schema Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│  EXISTING TABLES (AI Analytics)                                         │
└─────────────────────────────────────────────────────────────────────────┘

video_files                          ┌─► detections
  ├─ id (PK)                         │     ├─ id (PK)
  ├─ filename                        │     ├─ video_file_id (FK)
  ├─ file_path                       │     ├─ frame_number
  ├─ vertical_type                   │     ├─ class_name (person, bottle, etc)
  ├─ status (pending/processing/...)─┤     ├─ bbox [x1,y1,x2,y2]
  ├─ fps                             │     ├─ confidence
  ├─ duration                        │     └─ track_id
  └─ resolution                      │
                                     ├─► detection_zones
                                     │     ├─ id (PK)
                                     │     ├─ video_file_id (FK)
                                     │     ├─ zone_name (ATM_01, TELLER_01)
                                     │     ├─ zone_type (atm, teller, checkout)
                                     │     ├─ bbox [x1,y1,x2,y2]
                                     │     └─ min_dwell_time
                                     │
                                     └─► transaction_events
                                           ├─ id (PK)
                                           ├─ video_file_id (FK)
                                           ├─ zone_id (FK)
                                           ├─ event_timestamp
                                           ├─ transaction_id
                                           ├─ person_track_id
                                           ├─ dwell_time
                                           └─ metadata (JSON)

┌─────────────────────────────────────────────────────────────────────────┐
│  NEW TABLES (Bridge System) - TO BE CREATED                             │
└─────────────────────────────────────────────────────────────────────────┘

analytics_feeds                      ┌─► analytics_feed_mappings
  ├─ id (PK)                         │     ├─ id (PK)
  ├─ feed_name                       │     ├─ analytics_feed_id (FK)
  ├─ vertical_type                   │     ├─ terminal_id
  ├─ video_file_id (FK) ─────────────┤     ├─ rtsp_url
  ├─ metadata_path                   │     ├─ transaction_endpoint
  ├─ is_active (bool)                │     ├─ sync_offset_ms
  ├─ created_at                      │     └─ is_streaming (bool)
  └─ updated_at                      │
                                     └─► Uses video_files, transaction_events
```

---

## File System Layout

```
H:\Coding_Projects\pos-sim-ui - Live\
│
├── app/
│   ├── services/
│   │   ├── analytics/              ✅ COMPLETE
│   │   │   ├── detection_engine.py
│   │   │   ├── transaction_detector.py
│   │   │   ├── batch_processor.py
│   │   │   ├── zone_manager.py
│   │   │   └── searchlight_formatter.py  🚧 TO BUILD
│   │   │
│   │   ├── analytics_feed_manager.py     🚧 TO BUILD
│   │   ├── vertical_feed_manager.py      ✅ EXISTS (modify)
│   │   ├── rtsp_streamer.py              ✅ COMPLETE
│   │   ├── sender.py                     ✅ EXISTS (modify)
│   │   └── video_sync_manager.py         ✅ COMPLETE
│   │
│   ├── routers/
│   │   ├── analytics.py                  ✅ COMPLETE
│   │   └── analytics_feeds.py            🚧 TO BUILD
│   │
│   └── templates/
│       ├── analytics.html                ✅ COMPLETE
│       └── analytics_feeds.html          🚧 TO BUILD
│
└── data/
    ├── verticals/
    │   └── banking/
    │       └── videos/                   📁 User uploads here
    │           └── banking_atm_001.mp4
    │
    ├── analytics_output/
    │   ├── metadata/                     ✅ AI exports here
    │   │   └── banking_20250130_metadata.json
    │   │
    │   └── transactions/                 🚧 Bridge exports here
    │       └── banking_20250130_transactions.txt
    │
    └── analytics_feeds/                  🚧 TO CREATE
        └── {feed_name}/
            └── config.json
```

---

## Summary

### ✅ Complete (Green)
- AI video processing pipeline
- Person/object detection
- Transaction event generation
- JSON metadata export
- Database storage
- RTSP streaming infrastructure
- Transaction delivery infrastructure

### 🚧 To Build (Orange)
- Analytics Feed Manager (bridge component)
- Searchlight Formatter (conversion)
- Analytics Feeds API
- Analytics Feeds UI
- Database tables for feeds
- Integration points

### 🎯 Integration Points
1. Load JSON → Feed Manager
2. Convert Format → Searchlight Formatter
3. Register Feed → Database
4. Start Stream → Vertical Feed Manager
5. Deliver Transactions → Sender
6. Sync Timing → Video Sync Manager

---

**Version**: 1.0  
**Created**: 2025-01-30  
**Purpose**: Visual guide to system architecture and data flow
