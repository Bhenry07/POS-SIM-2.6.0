# AI Sync Transaction Bridge Design

## Overview

This document outlines the complete design for bridging the **AI Video Analytics** system with the **Multi-Vertical Management** system to enable AI-synchronized transactions.

---

## Current System State

### 1. AI Video Analytics System
**Location:** `/analytics` page
**Purpose:** Process videos with AI to detect persons/objects and generate transaction metadata

**Workflow:**
1. User places videos in `data/verticals/{vertical}/videos/`
2. System scans and registers videos
3. User clicks "Process" to run AI detection
4. System generates:
   - Person/object detections (stored in DB)
   - Detection zones (ATM areas, teller stations, POS terminals)
   - Transaction events with timestamps
   - **JSON metadata file** in `data/analytics_output/metadata/{vertical}_{timestamp}_metadata.json`

**Output Format (JSON):**
```json
{
  "video_file": {
    "id": 1,
    "filename": "banking_video.mp4",
    "file_path": "H:\\...\\banking\\videos\\banking_video.mp4",
    "vertical_type": "banking",
    "duration": 68.90,
    "fps": 10.02,
    "resolution": [1920, 1080],
    "terminal_id": "TERMINAL01"
  },
  "transactions": [
    {
      "event_id": 1,
      "timestamp": 12.5,
      "transaction_id": "TXN_001",
      "zone_name": "ATM_01",
      "transaction_data": {
        "transactionId": "TXN_001",
        "terminalId": "TERMINAL01",
        "amount": 100.00,
        "transactionType": "WITHDRAWAL",
        "items": [...],
        "payment": {...}
      },
      "searchlight_format": "[Searchlight .txt format string]"
    }
  ]
}
```

### 2. Multi-Vertical Management System
**Location:** `/multi-vertical-management` page
**Purpose:** Stream RTSP video and send transactions to Searchlight recorders

**Current Transaction Modes:**
- **Random Generated** (existing): Generates random transactions on-the-fly
- **AI Sync** (new): Will use AI-generated transaction metadata

**Workflow (Random Mode - Current):**
1. User configures vertical (banking, retail, QSR)
2. User adds sites and terminals
3. User clicks "Start Vertical"
4. System:
   - Streams video via RTSP (MediaMTX)
   - Generates random transactions
   - Sends transactions to recorder in .txt format
   - Transactions are NOT synced to video events

**Transaction Format (Searchlight .txt):**
```
TERMINAL01^SITE001^TXN_001^2025-10-30 12:00:00^100.00^WITHDRAWAL^ATM
```

---

## Design Goal

**Enable "AI Sync" transaction mode in Multi-Vertical Management that:**
1. Uses AI-generated transaction metadata from processed videos
2. Synchronizes transaction sending with video playback
3. Maintains compatibility with existing Searchlight format
4. Keeps Random and AI Sync modes separate and non-interfering

---

## Proposed Architecture

### Component 1: Transaction Mode Selector (UI)
**Location:** Multi-Vertical Management Terminals Screen

**Add Transaction Mode Toggle:**
```
Transaction Mode:
  ( ) Random Generated  [Currently running - default behavior]
  ( ) AI Sync           [New - uses AI metadata]
  
  [When AI Sync selected, show additional options:]
  
  AI Sync Settings:
  - Video Source: [Dropdown: Select processed video from AI Analytics]
  - Metadata File: [Auto-populated based on video selection]
  - Loop Video: [Checkbox - restart when video ends]
  - Sync Tolerance: [±500ms - how tightly to sync transactions]
```

### Component 2: AI Transaction Metadata Loader
**New Service:** `app/services/ai_transaction_loader.py`

**Responsibilities:**
- Load JSON metadata files from AI Analytics output
- Parse transaction events with timestamps
- Convert JSON transaction data to Searchlight .txt format
- Provide transaction queue indexed by video timestamp

**Key Methods:**
```python
class AITransactionLoader:
    def load_metadata(self, metadata_file_path: str) -> dict:
        """Load AI-generated transaction metadata"""
        
    def get_transactions_for_timerange(self, start_sec: float, end_sec: float) -> List[dict]:
        """Get transactions that should fire within time range"""
        
    def convert_to_searchlight_format(self, transaction: dict) -> str:
        """Convert JSON transaction to .txt format"""
        
    def get_video_info(self) -> dict:
        """Get associated video file information"""
```

### Component 3: Synchronized Transaction Player
**New Service:** `app/services/ai_sync_transaction_player.py`

**Responsibilities:**
- Track video playback position
- Fire transactions at correct timestamps
- Handle video looping
- Maintain synchronization accuracy

**Key Methods:**
```python
class AISyncTransactionPlayer:
    def __init__(self, metadata_loader: AITransactionLoader):
        self.metadata_loader = metadata_loader
        self.video_start_time = None
        self.transactions_fired = set()
        
    async def start(self, terminal_id: str, video_file: str):
        """Start synchronized playback"""
        
    async def update_position(self, current_video_time: float):
        """Check if transactions need to fire"""
        
    async def fire_transaction(self, transaction: dict, terminal_id: str):
        """Send transaction to Searchlight recorder"""
        
    async def stop(self):
        """Stop synchronized playback"""
```

### Component 4: Enhanced Vertical Feed Manager
**Modified Service:** `app/services/vertical_feed_manager.py`

**Changes:**
- Detect when terminal is in "AI Sync" mode
- Load AI metadata for that terminal
- Create AISyncTransactionPlayer instead of random generator
- Track video position and trigger transactions

**Modified Method:**
```python
async def start_vertical_feed(self, vertical_type: str, config: dict, sync_mode: str = "auto") -> dict:
    """
    sync_mode options:
    - "random": Use random transaction generation (existing behavior)
    - "ai_sync": Use AI-generated metadata (new behavior)
    """
    
    if sync_mode == "ai_sync":
        # Load AI metadata
        metadata_file = config["ai_sync_settings"]["metadata_file"]
        metadata_loader = AITransactionLoader(metadata_file)
        
        # Create AI sync player
        sync_player = AISyncTransactionPlayer(metadata_loader)
        
        # Start synchronized playback
        await sync_player.start(terminal_id, video_file)
    else:
        # Use existing random mode
        await self._start_random_feed(vertical_type, config, terminals)
```

### Component 5: Video Position Tracker
**New Service:** `app/services/video_position_tracker.py`

**Responsibilities:**
- Track current position of RTSP video stream
- Provide accurate timestamps to transaction player
- Handle video looping detection

**Note:** If MediaMTX doesn't provide position feedback, we'll track time since video start.

### Component 6: AI Metadata Browser (UI)
**Location:** New section in Multi-Vertical Management or AI Analytics page

**Purpose:** Browse available processed videos with AI metadata

**UI Components:**
- List of processed videos from AI Analytics
- Show metadata stats (transaction count, duration, zones)
- "Use in Terminal" button to assign to a terminal
- Preview transactions in timeline

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. AI Video Analytics                                            │
│    - Process video with YOLOv8                                  │
│    - Generate transaction events                                │
│    - Save JSON metadata                                         │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ JSON metadata file
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│ data/analytics_output/metadata/banking_video_metadata.json      │
│ {                                                               │
│   "video_file": {...},                                          │
│   "transactions": [                                             │
│     {"timestamp": 12.5, "transaction_id": "TXN_001", ...}       │
│   ]                                                             │
│ }                                                               │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ User selects in UI
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│ 2. Multi-Vertical Management - Terminal Configuration           │
│    - User selects "AI Sync" mode                               │
│    - User picks processed video                                │
│    - System loads metadata                                     │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ Start Terminal
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│ 3. Vertical Feed Manager                                        │
│    - Detects AI Sync mode                                       │
│    - Creates AISyncTransactionPlayer                            │
│    - Starts video stream (RTSP)                                │
│    - Starts transaction player                                 │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ Video streaming + Transaction sync
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 4. Synchronized Playback Loop                                   │
│                                                                  │
│  Video Time: 12.5s ──────────────────────────────┐              │
│                                                    │              │
│  Transaction Queue:                                │              │
│  - 12.5s: TXN_001 (ATM Withdrawal) ◄──────────────┘ FIRE!       │
│  - 25.3s: TXN_002 (Teller Deposit)                              │
│  - 38.7s: TXN_003 (ATM Balance)                                 │
│                                                                  │
│  Transaction Sender ─────► Searchlight Recorder                 │
│  (Searchlight .txt format)                                      │
└──────────────────────────────────────────────────────────────────┘
                            │
                            │ Transaction sent
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│ 5. Searchlight Recorder                                         │
│    - Receives RTSP video                                        │
│    - Receives transaction .txt files                            │
│    - Associates transaction with video frame                    │
│    - Makes searchable                                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## Implementation Steps

### Phase 1: Core Infrastructure ✅ (Already Complete)
- [x] AI video processing with YOLOv8
- [x] Transaction event detection
- [x] JSON metadata export
- [x] Database models for detections/events

### Phase 2: Metadata Loader (NEW)
**Files to Create:**
1. `app/services/ai_transaction_loader.py` - Load and parse JSON metadata
2. `app/schemas/ai_sync.py` - Pydantic schemas for AI sync data structures

**Tasks:**
- Load JSON metadata files
- Index transactions by timestamp
- Convert to Searchlight format
- Validate metadata integrity

### Phase 3: Synchronized Transaction Player (NEW)
**Files to Create:**
1. `app/services/ai_sync_transaction_player.py` - Sync transaction sending with video
2. `app/services/video_position_tracker.py` - Track video playback position

**Tasks:**
- Track video time position
- Fire transactions at correct timestamps
- Handle transaction queuing
- Implement loop detection
- Add tolerance/jitter handling

### Phase 4: UI Integration (NEW)
**Files to Modify:**
1. `app/templates/pages/multi-vertical-management.html` - Add AI Sync UI
2. `app/static/js/multi-vertical-management.js` - Add frontend logic

**UI Components to Add:**
- Transaction mode selector (Random vs AI Sync)
- Processed video dropdown
- Metadata file display
- Sync status indicators
- Transaction count displays

### Phase 5: Vertical Feed Manager Integration (MODIFY)
**Files to Modify:**
1. `app/services/vertical_feed_manager.py` - Add AI sync mode support
2. `app/routers/verticals.py` - Update API endpoints

**Tasks:**
- Detect AI Sync mode from config
- Instantiate AI sync player instead of random generator
- Pass video/metadata info to sync player
- Handle mode switching

### Phase 6: API Endpoints (NEW)
**Files to Create/Modify:**
1. `app/routers/ai_sync.py` - New AI sync-specific endpoints

**New Endpoints:**
- `GET /api/ai-sync/processed-videos` - List videos with metadata
- `GET /api/ai-sync/metadata/{video_id}` - Get metadata for video
- `POST /api/ai-sync/validate-metadata` - Validate metadata file
- `GET /api/ai-sync/transaction-preview/{video_id}` - Preview transactions timeline

### Phase 7: Testing & Validation
**Test Cases:**
1. Load AI metadata successfully
2. Fire transactions at correct timestamps (±500ms)
3. Handle video looping correctly
4. Switch between Random and AI Sync modes
5. Multiple terminals with different modes simultaneously
6. Error handling (missing metadata, corrupted files)

---

## Configuration Example

### Terminal Configuration with AI Sync
```json
{
  "vertical_type": "banking",
  "sites": [
    {
      "site_id": "SITE001",
      "terminals": [
        {
          "terminal_id": "TERMINAL01",
          "transaction_mode": "ai_sync",
          "ai_sync_settings": {
            "video_file_id": 1,
            "metadata_file": "data/analytics_output/metadata/banking_20251030_metadata.json",
            "video_file_path": "H:\\...\\banking\\videos\\banking_video.mp4",
            "loop_video": true,
            "sync_tolerance_ms": 500
          },
          "rtsp_url": "rtsp://localhost:8554/banking_terminal01",
          "transaction_host": "localhost",
          "transaction_port": 8080
        },
        {
          "terminal_id": "TERMINAL02",
          "transaction_mode": "random",
          "automation_settings": {
            "interval_seconds": 5
          }
        }
      ]
    }
  ]
}
```

---

## Key Considerations

### 1. Timing Synchronization
- **Challenge:** Video RTSP streams may have latency
- **Solution:** Track time since stream start, not absolute time
- **Tolerance:** Allow ±500ms variance (configurable)

### 2. Video Looping
- **Challenge:** What happens when video ends?
- **Solution:** 
  - Option 1: Reset and restart (loop mode)
  - Option 2: Stop sending transactions (one-shot mode)
  - Make this configurable per terminal

### 3. Multiple Terminals
- **Challenge:** Different terminals may use different modes
- **Solution:** Each terminal gets its own player instance (random OR AI sync)

### 4. Metadata Versioning
- **Challenge:** Metadata format may change
- **Solution:** Include version field in JSON, validate on load

### 5. Error Handling
- **Scenarios:**
  - Metadata file not found → Fallback to random mode? Show error?
  - Video file not found → Use audio-only? Show error?
  - Corrupt metadata → Validate and reject
- **Solution:** Graceful degradation with clear error messages

### 6. Performance
- **Challenge:** Reading large JSON files repeatedly
- **Solution:** Cache loaded metadata in memory, only reload on changes

---

## Database Schema Updates

### New Table: `ai_sync_sessions`
```sql
CREATE TABLE ai_sync_sessions (
    id INTEGER PRIMARY KEY,
    terminal_id VARCHAR(50) NOT NULL,
    video_file_id INTEGER NOT NULL,
    metadata_file_path TEXT NOT NULL,
    session_start TIMESTAMP NOT NULL,
    session_end TIMESTAMP,
    transactions_sent INTEGER DEFAULT 0,
    status VARCHAR(20),  -- 'active', 'stopped', 'completed', 'error'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (video_file_id) REFERENCES video_files(id)
);
```

### Update Existing Table: `transaction_events`
- Already has `transaction_data` field (JSON)
- Already has `searchlight_format` field (TEXT)
- No changes needed ✅

---

## File Structure

```
app/
├── services/
│   ├── ai_transaction_loader.py          # NEW - Load AI metadata
│   ├── ai_sync_transaction_player.py     # NEW - Sync transaction playback
│   ├── video_position_tracker.py         # NEW - Track video position
│   ├── vertical_feed_manager.py          # MODIFY - Add AI sync support
│   ├── transaction_generator.py          # KEEP - Random mode (unchanged)
│   └── analytics/
│       ├── batch_processor.py            # KEEP - AI processing (unchanged)
│       └── detection_engine.py           # KEEP - YOLOv8 detection (unchanged)
│
├── routers/
│   ├── ai_sync.py                        # NEW - AI sync API endpoints
│   ├── verticals.py                      # MODIFY - Add AI sync config
│   └── analytics.py                      # KEEP - AI analytics API (unchanged)
│
├── schemas/
│   └── ai_sync.py                        # NEW - AI sync Pydantic models
│
├── models/
│   ├── ai_sync.py                        # NEW - AI sync session model
│   └── analytics.py                      # KEEP - Detection models (unchanged)
│
└── templates/
    └── pages/
        └── multi-vertical-management.html  # MODIFY - Add AI sync UI
```

---

## Migration Path

### For Existing Users
1. **No Breaking Changes:** Random mode continues to work exactly as before
2. **Opt-In:** AI Sync is a new optional mode
3. **Graceful Fallback:** If AI metadata unavailable, system falls back to random mode with warning

### For New Users
1. Start with Random mode for initial testing
2. Process videos with AI Analytics
3. Switch to AI Sync mode when metadata available

---

## Success Criteria

✅ **System successfully:**
1. Loads AI-generated transaction metadata from JSON files
2. Synchronizes transaction sending with video playback (±500ms accuracy)
3. Supports both Random and AI Sync modes simultaneously on different terminals
4. Handles video looping correctly
5. Provides clear UI for mode selection and configuration
6. Maintains 100% compatibility with existing Searchlight .txt format
7. Degrades gracefully on errors

---

## Future Enhancements

### Phase 8: Advanced Features (Later)
1. **Real-time AI Processing:** Process RTSP streams live instead of batch
2. **Multi-Camera Correlation:** Sync transactions across multiple camera feeds
3. **Custom Transaction Rules:** UI to edit/customize AI-generated transactions
4. **Analytics Dashboard:** Show statistics on AI sync accuracy
5. **Model Retraining:** Feedback loop to improve AI detection
6. **Zone Editor:** Draw detection zones visually on video frame

---

## Timeline Estimate

- **Phase 2 (Metadata Loader):** 4-6 hours
- **Phase 3 (Sync Player):** 6-8 hours
- **Phase 4 (UI Integration):** 6-8 hours
- **Phase 5 (Feed Manager Integration):** 4-6 hours
- **Phase 6 (API Endpoints):** 3-4 hours
- **Phase 7 (Testing):** 4-6 hours

**Total:** 27-38 hours (~1 week of development)

---

## Next Steps

1. **Review this design document**
2. **Get approval on architecture approach**
3. **Begin Phase 2 implementation** (Metadata Loader)
4. **Iterate through phases sequentially**
5. **Test each phase before moving to next**

---

**Document Version:** 1.0  
**Date:** October 31, 2025  
**Status:** Ready for Implementation
