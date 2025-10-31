# 📊 Video Analytics Workflow - Current Status

## ✅ What's Currently Built and Working

### 1. AI Video Analytics System
**Location:** `app/services/analytics/` & `app/routers/analytics.py`

**Features:**
- ✅ Video registration and scanning from vertical directories
- ✅ YOLOv8-based person and object detection
- ✅ Person tracking across frames (DeepSORT)
- ✅ Zone-based detection (ATM, Teller, POS areas)
- ✅ Automatic zone creation for different verticals
- ✅ Transaction event detection based on person dwell time in zones
- ✅ Database storage for detections, zones, and events
- ✅ JSON metadata export with full transaction data
- ✅ Progress tracking and status updates
- ✅ Batch processing support for 100GB+ of video

**Database Tables:**
- `video_files` - Registered videos with processing status
- `detections` - AI detection results (persons, objects)
- `detection_zones` - Defined areas where transactions occur
- `transaction_events` - Generated transaction events
- `analytics_jobs` - Batch processing job tracking

**Output Format:**
- JSON files saved to: `data/analytics_output/metadata/`
- Contains: video info, zones, transaction events, timestamps, detection stats

### 2. Multi-Vertical Management System
**Location:** `app/routers/vertical_control.py` & `app/services/vertical_feed_manager.py`

**Features:**
- ✅ RTSP video streaming via MediaMTX
- ✅ Random transaction generation and transmission
- ✅ Support for Banking, Retail, QSR verticals
- ✅ Per-terminal configuration
- ✅ Transaction transmission in Searchlight .txt format
- ✅ Independent start/stop for each vertical

**Current Transaction Mode:**
- Random transaction data generated in real-time
- No connection to AI-detected events

---

## ❌ What's Missing - The Integration Gap

### Missing Component: JSON Metadata Processor

**Purpose:** Connect AI Analytics output to Multi-Vertical Management system

**What It Needs to Do:**

#### 1. Load JSON Metadata
```
├── Read JSON file from data/analytics_output/metadata/
├── Parse video file path
├── Parse transaction events with timestamps
└── Validate data integrity
```

#### 2. Sync Video Playback with Transactions
```
├── Load video file referenced in metadata
├── Stream video via RTSP (MediaMTX)
├── Track video playback time
├── Send transactions at correct timestamps
└── Handle video loops/repeats
```

#### 3. Transaction Transmission
```
├── Convert JSON transaction to Searchlight .txt format
├── Send to recorder at exact video timestamp
├── Maintain frame-accurate synchronization
└── Handle network delays and buffering
```

#### 4. UI Controls
```
├── Browse and select JSON metadata files
├── Preview metadata content
├── Start/stop metadata-based playback
├── Monitor sync status and errors
└── View transaction history
```

---

## 🔄 Complete Workflow (End-to-End)

### Phase 1: Video Processing (✅ Complete)
```
1. User navigates to "AI Video Analytics" page
2. System scans data/verticals/{banking,retail,qsr}/videos/
3. User clicks "Process Video" on a video file
4. System runs AI detection:
   ├── Detects persons and objects
   ├── Creates detection zones
   ├── Generates transaction events
   └── Exports JSON metadata
5. Output: data/analytics_output/metadata/{vertical}_{timestamp}_metadata.json
```

### Phase 2: Metadata-Based Playback (❌ Not Built Yet)
```
1. User navigates to "Multi-Vertical Management" page
2. User selects transaction mode: "AI Sync" (metadata-based)
3. User browses and selects JSON metadata file
4. System loads metadata:
   ├── Reads video file path
   ├── Loads transaction events
   └── Validates timestamps
5. User clicks "Start Playback"
6. System streams video and sends transactions:
   ├── Starts RTSP stream
   ├── Tracks video playback time
   ├── Sends transactions at exact timestamps
   └── Maintains synchronization
7. User can stop/pause as needed
```

### Phase 3: Searchlight Integration (✅ Already Working)
```
1. Searchlight Recorder receives:
   ├── RTSP video stream
   └── Transaction .txt files
2. Associates transactions with video
3. Makes searchable in Searchlight
```

---

## 🎯 What Needs to Be Built

### 1. JSON Metadata Loader Service
**File:** `app/services/analytics/metadata_loader.py`

**Functions:**
- `load_metadata_file(filepath)` - Parse JSON metadata
- `validate_metadata(metadata)` - Check required fields
- `get_video_path(metadata)` - Extract video file path
- `get_transactions(metadata)` - Get transaction event list
- `get_transaction_at_time(metadata, video_time)` - Find transaction for timestamp

### 2. Metadata-Based Transaction Player
**File:** `app/services/analytics/metadata_player.py`

**Functions:**
- `start_metadata_playback(metadata_file, rtsp_url)` - Start synchronized playback
- `stop_playback()` - Stop playback
- `get_playback_status()` - Get current video time, transactions sent
- `_sync_thread()` - Background thread to send transactions at correct times

**Integration Points:**
- Use existing `rtsp_manager` to stream video
- Use existing transaction transmission code (from `vertical_feed_manager`)
- Track video playback time via RTSP stream or internal timer

### 3. UI Updates
**File:** `app/templates/pages/multi_vertical.html`

**New Sections:**
- Metadata file browser/selector
- Metadata preview panel showing:
  - Video file
  - Number of transactions
  - Duration
  - Zones
- Transaction mode selector:
  - 📍 **Random** (current behavior)
  - 🎯 **AI Sync** (metadata-based, new)
- Playback controls for metadata mode
- Real-time sync status display

### 4. API Endpoints
**File:** `app/routers/analytics.py`

**New Endpoints:**
- `GET /api/analytics/metadata/list` - List available metadata files
- `GET /api/analytics/metadata/{id}` - Get metadata file contents
- `POST /api/analytics/metadata/play` - Start metadata-based playback
- `POST /api/analytics/metadata/stop` - Stop playback
- `GET /api/analytics/metadata/status` - Get playback status

---

## 📋 Implementation Checklist

### Step 1: Core Services
- [ ] Create `metadata_loader.py` service
- [ ] Create `metadata_player.py` service
- [ ] Add metadata file scanning/indexing
- [ ] Test metadata loading and parsing

### Step 2: Playback Engine
- [ ] Implement video-transaction synchronization logic
- [ ] Handle video loops and repeats
- [ ] Add timestamp-based transaction triggering
- [ ] Test sync accuracy (frame-level precision)

### Step 3: API Layer
- [ ] Add metadata list endpoint
- [ ] Add metadata get endpoint
- [ ] Add playback control endpoints
- [ ] Add status/monitoring endpoints

### Step 4: UI Integration
- [ ] Add metadata file browser to Multi-Vertical page
- [ ] Add transaction mode selector (Random vs AI Sync)
- [ ] Add metadata preview panel
- [ ] Add playback controls
- [ ] Add sync status display

### Step 5: Testing & Polish
- [ ] Test end-to-end workflow with real video
- [ ] Verify Searchlight receives transactions correctly
- [ ] Test with 100GB+ of processed videos
- [ ] Add error handling and recovery
- [ ] Document workflow for users

---

## 🎬 User Journey (Complete Flow)

### Scenario: Bank wants to test Searchlight with realistic transaction data

1. **Prepare Videos**
   - Bank provides 100GB of ATM/teller video footage
   - Videos placed in: `data/verticals/banking/videos/`

2. **Process Videos (AI Analytics)**
   - Open "AI Video Analytics" page
   - Click "Scan Videos" - system finds all banking videos
   - Click "Process Video" for each video (or batch process)
   - Wait for AI processing (person detection, zone creation, transaction generation)
   - Result: JSON metadata files in `data/analytics_output/metadata/`

3. **Configure Vertical (Multi-Vertical Management)**
   - Open "Multi-Vertical Management" page
   - Select "Banking" vertical
   - Set Transaction Mode: "AI Sync (Metadata-Based)"
   - Browse and select generated metadata file
   - Preview shows: 50 transactions detected over 2 minutes

4. **Start Playback**
   - Click "Start Streams" - RTSP video begins streaming
   - System automatically sends transactions at correct timestamps
   - Searchlight receives video + synchronized transactions

5. **Verify in Searchlight**
   - Open Searchlight
   - Search for transactions by time/amount/terminal
   - Video shows person at ATM exactly when transaction occurred
   - Perfect synchronization achieved

---

## 🔑 Key Technical Decisions

### Why JSON Instead of Text Files?
- ✅ Structured data easier to parse programmatically
- ✅ Can store rich metadata (zones, confidence scores, detection stats)
- ✅ JSON parsed once, then converted to .txt when transmitting to Searchlight
- ✅ Allows future enhancements (editing transactions, manual corrections)

### Why Separate Processing from Playback?
- ✅ AI processing is slow (100GB takes hours)
- ✅ Playback needs to be real-time
- ✅ Process once, replay many times
- ✅ Can distribute processing across machines

### Why Not Embed Metadata in Video?
- ✅ Video re-encoding is expensive and lossy
- ✅ Separate files easier to edit/update
- ✅ Matches current Searchlight architecture (video + text transactions)
- ✅ Can process same video multiple times with different settings

---

## 📊 Current System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      POS-Sim-UI                              │
└─────────────────────────────────────────────────────────────┘
                            │
                            │
        ┌───────────────────┴───────────────────┐
        │                                       │
        ▼                                       ▼
┌───────────────────┐                 ┌────────────────────┐
│  AI Analytics     │                 │  Multi-Vertical    │
│  (Complete ✅)    │                 │  Management        │
└───────────────────┘                 └────────────────────┘
        │                                       │
        │ Generates                            │ Currently uses
        ▼                                       ▼
┌───────────────────┐                 ┌────────────────────┐
│ JSON Metadata     │   ❌ MISSING    │ Random             │
│ Files             │─────────────────│ Transactions       │
└───────────────────┘   INTEGRATION   └────────────────────┘
                                              │
                                              │ Transmits to
                                              ▼
                                      ┌────────────────────┐
                                      │ Searchlight        │
                                      │ Recorder           │
                                      └────────────────────┘
```

**What needs to be built:** The integration layer that connects JSON Metadata to Multi-Vertical Management, replacing random transactions with AI-detected ones.

---

## 🎯 Summary

**You have:**
- ✅ Complete AI detection and analytics system
- ✅ JSON metadata generation with transaction data
- ✅ Multi-Vertical Management system that streams video
- ✅ Random transaction generation that works with Searchlight

**You need:**
- ❌ Metadata file loader and parser
- ❌ Metadata-based transaction player with video sync
- ❌ UI to select and control metadata playback
- ❌ API endpoints to manage metadata operations

**Estimated Work:**
- Backend services: ~400 lines of Python code
- API endpoints: ~150 lines of code
- UI updates: ~300 lines of HTML/JavaScript
- Testing and polish: ~2-4 hours

**Result:**
A complete workflow where you process videos once with AI, then replay them indefinitely with accurate, synchronized transaction data sent to Searchlight.
