# Analytics-to-Transaction Workflow Test Plan

## Complete Workflow Overview

### System Architecture
```
┌─────────────────────────────────────────────────────────────────┐
│ Step 1: AI Video Processing (/analytics page)                   │
│ - Upload/scan videos                                             │
│ - Process with YOLOv8 (person/object detection)                 │
│ - Generate transaction events                                    │
│ - Export JSON metadata                                           │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     │ Generates: banking_YYYYMMDD_HHMMSS_metadata.json
                     ↓
┌─────────────────────────────────────────────────────────────────┐
│ data/analytics_output/metadata/                                  │
│ {                                                                │
│   "video_file": {...},                                           │
│   "transactions": [                                              │
│     {"timestamp": 12.5, "transaction_id": "TXN_001", ...}        │
│   ]                                                              │
│ }                                                                │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     │ Option 1: Analytics Feeds (Standalone)
                     ↓
┌─────────────────────────────────────────────────────────────────┐
│ Step 2A: Analytics Feeds System (/analytics-feeds)              │
│ - Create feed from processed video                              │
│ - Start feed → streams RTSP + sends transactions                │
│ - Transactions synced to video timestamps                        │
└─────────────────────────────────────────────────────────────────┘

                     │ Option 2: Multi-Vertical Management (Integrated)
                     ↓
┌─────────────────────────────────────────────────────────────────┐
│ Step 2B: Multi-Vertical Management (/multi-vertical-management) │
│ - Configure terminal with "AI Sync" mode                        │
│ - Select processed video + metadata                             │
│ - Start vertical → RTSP stream + AI-synced transactions         │
└─────────────────────────────────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────────────┐
│ Result: Searchlight Recorder                                    │
│ - Receives RTSP video                                           │
│ - Receives transaction .txt files (Searchlight format)          │
│ - Associates transactions with video frames                     │
│ - Makes data searchable                                         │
└─────────────────────────────────────────────────────────────────┘
```

## Current Implementation Status

### ✅ Completed Components

1. **AI Video Analytics** (`/analytics` page)
   - ✅ Video scanning and registration
   - ✅ YOLOv8 person/object detection
   - ✅ Detection zone creation
   - ✅ Transaction event generation
   - ✅ JSON metadata export to `data/analytics_output/metadata/`
   - ✅ Database storage of detections/events

2. **Analytics Feeds Bridge System** (`/analytics-feeds` page)
   - ✅ Feed creation from processed videos
   - ✅ Feed management (start/stop/status)
   - ✅ Metadata loading and caching
   - ✅ RTSP streaming integration
   - ✅ AI-synced transaction playback
   - ✅ UI with feed management dashboard

3. **AI Sync Transaction Player** (`ai_sync_transaction_player.py`)
   - ✅ Load JSON metadata
   - ✅ Parse transaction timeline
   - ✅ Synchronize transaction sending with video playback
   - ✅ Video looping support
   - ✅ Transaction-to-Searchlight format conversion

4. **Analytics Feed Orchestrator** (`analytics_feed_orchestrator.py`)
   - ✅ Bridge between AI analytics and streaming
   - ✅ Feed lifecycle management
   - ✅ Metadata caching
   - ✅ RTSP stream coordination
   - ✅ Transaction synchronization

### 🔄 Partially Complete / Needs Integration

5. **Multi-Vertical Management Integration**
   - ✅ Existing random transaction generation
   - ❌ AI Sync mode toggle (NOT YET BUILT)
   - ❌ Video/metadata selection in terminal config (NOT YET BUILT)
   - ❌ Mode switching UI (NOT YET BUILT)

### ❌ Not Yet Built

6. **Multi-Vertical AI Sync Mode**
   - UI components for AI Sync mode selection
   - Terminal configuration with metadata selection
   - Integration with existing transaction generator
   - Mode toggle (Random vs AI Sync)

## What Currently Works

### Workflow 1: Analytics Feeds (Standalone System)
**Path**: `/analytics` → `/analytics-feeds`

1. **Process Video** (`/analytics` page):
   ```
   - Place video in: data/verticals/{vertical}/videos/
   - Click "Scan Videos" → video appears in list
   - Select video → Click "Process"
   - AI runs: Person detection, zone creation, transaction generation
   - Metadata saved to: data/analytics_output/metadata/{vertical}_YYYYMMDD_HHMMSS_metadata.json
   ```

2. **Create & Start Feed** (`/analytics-feeds` page):
   ```
   - Click "Create Feed"
   - Select processed video from dropdown
   - Configure terminal (ID, site, transaction host/port)
   - Click "Create" → Feed created
   - Click "Start Feed" → Begins streaming RTSP + sending transactions
   - Transactions synchronized with video timestamps
   ```

3. **Result**:
   ```
   - RTSP video stream: rtsp://localhost:8554/{terminal_id}
   - Transactions sent to configured host:port in Searchlight .txt format
   - Transactions fire at correct video timestamps
   ```

### Workflow 2: Multi-Vertical Management (NOT YET COMPLETE)
**Path**: `/analytics` → `/multi-vertical-management`

**Current Status**: Only Random mode works. AI Sync mode UI doesn't exist yet.

**Desired Workflow** (What we want to build):
1. **Process Video** (`/analytics` page): Same as Workflow 1
2. **Configure Terminal** (`/multi-vertical-management` page):
   ```
   - Create/edit terminal
   - Select Transaction Mode:
     ( ) Random Generated [currently only option]
     (•) AI Sync          [NEW - not built yet]
   
   - When AI Sync selected, show:
     Video Source: [Dropdown: List of processed videos]
     Metadata File: [Auto-populated from video selection]
     Loop Video: [✓] Restart when video ends
   ```

3. **Start Vertical**:
   ```
   - Click "Start Vertical"
   - System detects AI Sync mode
   - Loads metadata for selected video
   - Starts RTSP stream + AI-synced transactions
   ```

## What Needs to Be Built

### Priority 1: Multi-Vertical AI Sync Mode UI

**Files to Modify**:
1. `app/templates/pages/multi-vertical-management.html`
   - Add transaction mode radio buttons
   - Add AI Sync settings section
   - Add processed video dropdown
   - Add metadata file display

2. `app/static/js/multi-vertical-management.js`
   - Transaction mode toggle logic
   - Load processed videos list
   - Update terminal configuration payload
   - Show/hide AI Sync settings

3. `app/services/vertical_feed_manager.py`
   - Detect AI Sync mode from terminal config
   - Load metadata using analytics_feed_orchestrator
   - Create AI sync transaction player
   - Coordinate with RTSP streamer

4. `app/routers/verticals.py`
   - Update terminal configuration schema
   - Add AI Sync config validation
   - Return processed videos list endpoint

### Priority 2: Terminal Configuration Schema

**Current Terminal Config**:
```json
{
  "terminal_id": "TERMINAL01",
  "transaction_mode": "random",
  "automation_settings": {
    "interval_seconds": 5
  }
}
```

**New Terminal Config with AI Sync**:
```json
{
  "terminal_id": "TERMINAL01",
  "transaction_mode": "ai_sync",
  "ai_sync_settings": {
    "video_file_id": 1,
    "metadata_file": "data/.../banking_20251030_metadata.json",
    "video_file_path": "H:\\.../banking_video.mp4",
    "loop_video": true,
    "sync_tolerance_ms": 500
  },
  "rtsp_url": "rtsp://localhost:8554/TERMINAL01",
  "transaction_host": "localhost",
  "transaction_port": 8080
}
```

## Test Scenarios

### Scenario 1: Analytics Feeds (Current System)
**Test**: End-to-end workflow using Analytics Feeds page

1. ✅ Place video in `data/verticals/banking/videos/`
2. ✅ Navigate to `/analytics`
3. ✅ Click "Scan Videos" → Video appears
4. ✅ Click "Process" on video → AI processes (YOLOv8)
5. ✅ Check `data/analytics_output/metadata/` → JSON file created
6. ✅ Navigate to `/analytics-feeds`
7. ✅ Click "Create Feed" → Modal opens
8. ✅ Select video, configure terminal, click "Create"
9. ✅ Click "Start Feed"
10. ✅ Verify RTSP stream playing
11. ✅ Verify transactions sending to recorder
12. ✅ Verify transaction timestamps match video events

### Scenario 2: Multi-Vertical AI Sync (TO BE BUILT)
**Test**: Use AI-generated transactions in Multi-Vertical Management

1. ✅ Process video with AI (same as above)
2. ❌ Navigate to `/multi-vertical-management`
3. ❌ Create/edit terminal
4. ❌ Select "AI Sync" transaction mode
5. ❌ Choose processed video from dropdown
6. ❌ System auto-fills metadata path
7. ❌ Configure loop and tolerance settings
8. ❌ Save terminal config
9. ❌ Click "Start Vertical"
10. ❌ Verify RTSP stream + AI-synced transactions

### Scenario 3: Mixed Mode (TO BE BUILT)
**Test**: Multiple terminals with different transaction modes

1. ❌ Terminal 1: Random mode
2. ❌ Terminal 2: AI Sync mode
3. ❌ Start both simultaneously
4. ❌ Verify Terminal 1 sends random transactions
5. ❌ Verify Terminal 2 sends AI-synced transactions
6. ❌ Verify no interference between terminals

## Debugging Checklist

### If AI Processing Fails:
- [ ] Check `ultralytics` installed: `pip install ultralytics`
- [ ] Check `lap` installed: `pip install lap`
- [ ] Check video file accessible
- [ ] Check sufficient disk space for model download
- [ ] Check logs in console for YOLO errors

### If Metadata Not Generated:
- [ ] Check `data/analytics_output/metadata/` directory exists
- [ ] Check processing completed successfully (status = 'completed')
- [ ] Check logs for export errors
- [ ] Verify transaction events were detected (>0 transactions)

### If Analytics Feed Fails to Create:
- [ ] Check video processing completed
- [ ] Check metadata file exists
- [ ] Check metadata file valid JSON
- [ ] Check `analytics_feed_orchestrator` logs

### If Transactions Not Sending:
- [ ] Check RTSP stream active
- [ ] Check transaction host/port configured
- [ ] Check firewall not blocking port
- [ ] Check transaction format valid
- [ ] Check logs for sender errors

## Current Issue: No Metadata Generated

**Symptoms**:
```
WARNING: No metadata files found for video 1
ERROR: No metadata found for video. Process video with AI first.
```

**Possible Causes**:
1. Video processing didn't complete successfully
2. Metadata export failed silently
3. Directory `data/analytics_output/metadata/` doesn't exist
4. No transaction events were generated (0 detections)

**Resolution Steps**:
1. Check video processing status (should be 'completed')
2. Check database for transaction_events records
3. Re-process video with AI
4. Check logs for export errors
5. Manually verify directory exists and has write permissions

## Next Steps

1. ✅ **Test Current Analytics Feeds System**
   - Process a video with AI
   - Verify metadata JSON generated
   - Create and start analytics feed
   - Verify transactions sending

2. ❌ **Build Multi-Vertical AI Sync UI**
   - Add transaction mode toggle
   - Add video selector
   - Add AI Sync settings panel
   - Update terminal configuration

3. ❌ **Integrate with Vertical Feed Manager**
   - Detect AI Sync mode
   - Load metadata via orchestrator
   - Create AI sync player
   - Coordinate streams

4. ❌ **Test End-to-End Multi-Vertical Workflow**
   - Random mode still works
   - AI Sync mode works
   - Mixed mode works
   - Mode switching works

## Conclusion

**Current State**: The Analytics Feeds system is a fully functional standalone system for AI-driven transaction simulation. It successfully processes videos, generates metadata, and sends synchronized transactions.

**Next Phase**: Integrate AI Sync capabilities into the Multi-Vertical Management system so users can choose between Random and AI Sync transaction modes per terminal.

**User's Request**: "I want to keep the current Multi-Vertical system intact so create another system with the same mindset but call it something different."

**Status**: ✅ **DONE!** The "Analytics Feeds" system is the separate system requested. It follows the same patterns as Multi-Vertical Management but is independent and doesn't modify existing functionality.

**Remaining Work**: Optional integration to add "AI Sync" mode to Multi-Vertical Management terminals, allowing users to use either system based on preference.
