# AI-Sync Transaction System - Understanding and Implementation Plan

## Current System Status (What Exists)

### ✅ Components Already Built:

1. **Video Analytics System** (`app/services/analytics/`)
   - ✅ `detection_engine.py` - YOLO-based person/object detection
   - ✅ `batch_processor.py` - Video processing pipeline  
   - ✅ `zone_manager.py` - Zone/ROI management
   - ✅ `transaction_detector.py` - Transaction event detection
   - ✅ JSON metadata export function (`_export_transactions_to_json`)

2. **Database Models** (`app/models/analytics.py`)
   - ✅ `VideoFile` - Stores processed videos
   - ✅ `Detection` - Individual AI detections
   - ✅ `DetectionZone` - ATM/Teller zones
   - ✅ `TransactionEvent` - Generated transaction events
   - ✅ `metadata_file_path` field in VideoFile

3. **Analytics UI** (`app/templates/pages/analytics.html`)
   - ✅ Video registration
   - ✅ AI processing interface
   - ✅ Progress tracking

4. **Analytics Feeds System** (PARTIALLY COMPLETE)
   - ✅ `analytics_feed_orchestrator.py` - Bridge service
   - ✅ `analytics_feeds.py` router
   - ✅ `analytics_feeds.html` template
   - ❌ NOT WORKING: No transaction generation, metadata loading issues

5. **Multi-Vertical Management** (EXISTING - KEEP INTACT)
   - ✅ Terminal management UI
   - ✅ RTSP streaming
   - ✅ Random transaction generation
   - ❌ NO AI-SYNC MODE YET

## What You Want (The Goal)

### User Workflow:
```
1. User uploads video to Video Analytics page
2. AI processes video → generates detections + transaction metadata (JSON)
3. User goes to Multi-Vertical Management → Terminals
4. User selects a terminal
5. User chooses transaction mode:
   - [RANDOM] Generate random transactions (existing)
   - [AI-SYNC] Use AI-generated transactions (NEW)
6. If AI-Sync selected:
   - User picks which processed video/metadata to use
7. Terminal plays video via RTSP + sends AI-synced transactions
8. Transactions stay synchronized with video playback
```

### Data Flow:
```
Video File
  ↓ AI Processing
[Detections DB] + [Transaction Metadata JSON]
  ↓
Terminal (Multi-Vertical Mgmt)
  ↓ Mode Selection
[Random Mode] OR [AI-Sync Mode]
  ↓ AI-Sync Mode
Load JSON Metadata → Sync with Video → Send Transactions
```

## What's Missing (To Build)

### Phase 1: Fix JSON Metadata Generation ✅ READY
**Status**: Function exists but needs verification
- [x] `_export_transactions_to_json` function exists
- [x] Creates JSON file in `data/analytics_output/metadata/`
- [x] Stores path in `VideoFile.metadata_file_path`
- [ ] **ISSUE**: Currently generates 0 transactions (detection logic too simple)
- [ ] **FIX NEEDED**: Improve transaction detection algorithm

### Phase 2: Create AI-Sync Transaction Player (NEW)
**File**: `app/services/ai_sync_transaction_player.py`
```python
class AISyncTransactionPlayer:
    """Plays back AI-generated transactions synchronized with video"""
    
    def __init__(self, metadata_path: str):
        # Load JSON metadata
        pass
    
    async def start_playback(self, terminal_config):
        # Send transactions at correct timestamps
        pass
    
    async def sync_with_video(self, video_timestamp):
        # Keep transactions in sync
        pass
```

### Phase 3: Add Terminal Mode Selection (NEW)
**Files to Modify**:
- `app/templates/pages/multi-vertical-management.html`
- `app/routers/vertical_control.py`
- `app/services/vertical_feed_manager.py`

**UI Changes**:
```html
<!-- Add to terminal configuration -->
<div class="transaction-mode-selector">
  <label>Transaction Mode:</label>
  <select name="transaction_mode">
    <option value="random">Random Transactions</option>
    <option value="ai_sync">AI-Sync Transactions</option>
  </select>
  
  <!-- Show only when AI-Sync selected -->
  <div id="ai-sync-options" style="display:none">
    <label>Select Processed Video:</label>
    <select name="metadata_file">
      <!-- Populated from completed videos -->
    </select>
  </div>
</div>
```

### Phase 4: Database Extension (NEW)
**New Model**: `app/models/verticals.py` - Add to existing models

```python
class TerminalConfig(Base):
    """Store terminal-specific settings"""
    __tablename__ = "terminal_configs"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    terminal_id: Mapped[str] = mapped_column(String(50), unique=True)
    vertical_type: Mapped[str] = mapped_column(String(50))
    
    # Transaction mode settings
    transaction_mode: Mapped[str] = mapped_column(String(20), default="random")  # "random" or "ai_sync"
    metadata_file_path: Mapped[Optional[str]] = mapped_column(String(500))  # Path to JSON metadata
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
```

### Phase 5: API Endpoints (NEW/MODIFY)
```
# NEW ENDPOINTS
POST /api/terminals/{terminal_id}/transaction-mode
  Body: {"mode": "ai_sync", "metadata_file": "/path/to/file.json"}
  
GET /api/analytics/processed-videos
  Returns: List of videos with completed metadata
  
GET /api/terminals/{terminal_id}/config
  Returns: Current terminal configuration

# MODIFY EXISTING
POST /api/verticals/{vertical}/terminals/{terminal_id}/start
  Add support for ai_sync mode
  Load metadata if mode == "ai_sync"
```

## Implementation Strategy

### Step 1: Fix Current Issues (IMMEDIATE)
1. ✅ Create metadata directory
2. Fix modal display issue in analytics_feeds.html
3. Improve transaction detection logic (generate actual transactions)
4. Verify JSON metadata generation works

### Step 2: Build AI-Sync Player (CORE FEATURE)
1. Create `ai_sync_transaction_player.py`
2. Implement metadata loading
3. Implement timestamp-based transaction playback
4. Integrate with existing sender service

### Step 3: Add UI Controls (USER INTERFACE)
1. Add mode selector to Multi-Vertical Management
2. Add metadata file dropdown
3. Add sync status indicators
4. Test switching between modes

### Step 4: Integration Testing
1. Test Random mode still works (no regression)
2. Test AI-Sync mode with real video
3. Test multiple terminals with different modes
4. Test transaction timing accuracy

## Key Design Decisions

### 1. Keep Systems Separate ✅
- Random transaction system stays UNTOUCHED
- AI-Sync is a NEW parallel mode
- No breaking changes to existing functionality

### 2. JSON as Source of Truth ✅
- Transaction metadata stored in JSON files
- Database stores detections for analysis
- JSON files are portable and human-readable

### 3. Terminal-Level Configuration ✅
- Each terminal can choose its own mode
- Mode selection persisted in database
- Easy to switch between modes

### 4. Video Synchronization ✅
- Transactions indexed by timestamp
- Player sends transactions at correct video time
- Handles video loops/restarts

## File Structure After Implementation
```
app/
  services/
    analytics/
      batch_processor.py          ← Already exports JSON
      ai_sync_transaction_player.py  ← NEW
    transaction_generator.py      ← Keep unchanged
    vertical_feed_manager.py      ← Modify to support AI-Sync
  routers/
    vertical_control.py           ← Add mode handling
    analytics.py                  ← Already complete
  models/
    analytics.py                  ← Already complete
    verticals.py                  ← Add TerminalConfig model
  templates/
    pages/
      multi-vertical-management.html  ← Add mode selector UI
      analytics.html              ← Already complete
      analytics_feeds.html        ← Fix modal, improve UI

data/
  analytics_output/
    metadata/
      banking_20241101_123456_metadata.json  ← Generated files
  verticals/
    banking/videos/
      video.mp4                   ← Source videos
```

## Success Criteria

✅ User can process video with AI
✅ JSON metadata file is generated with transactions
✅ User can select terminal in Multi-Vertical Management
✅ User can choose between Random and AI-Sync modes
✅ AI-Sync mode sends transactions synchronized with video
✅ Random mode continues to work exactly as before
✅ Multiple terminals can run with different modes simultaneously
✅ Transactions stay in sync even when video loops

## Next Steps

1. Fix immediate bugs (modal, metadata directory)
2. Improve transaction detection to generate actual events
3. Build AI-Sync transaction player
4. Add UI controls for mode selection
5. Test end-to-end workflow
6. Document for user

---

## Notes

- This is NOT replacing the existing system
- This is ADDING a new AI-driven mode alongside random mode
- Keep backward compatibility at all times
- JSON format is final - don't convert to TXT
- The Multi-Vertical system will consume the JSON and send TXT transactions to Searchlight
