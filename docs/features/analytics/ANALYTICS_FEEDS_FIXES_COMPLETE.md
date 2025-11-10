# Analytics Feeds System - Fixes Complete ✅

## Date: October 31, 2025

## Overview
Fixed multiple issues with the Analytics Feeds system including database schema, metadata file tracking, modal display, and dark mode support.

---

## Issues Fixed

### 1. **Database Schema - Added Metadata File Path**
**Problem**: Videos were being processed and metadata JSON files were being created, but there was no way to link the metadata file to the specific video in the database.

**Solution**:
- Added `metadata_file_path` field to `VideoFile` model
- Created Alembic migration `1a518cbb1de5_add_metadata_file_path_to_video_files.py`
- Applied migration successfully

**Files Changed**:
- `app/models/analytics.py` - Added `metadata_file_path` column
- `alembic/versions/1a518cbb1de5_*.py` - New migration

---

### 2. **Metadata File Tracking**
**Problem**: When videos were processed, the metadata JSON file was created but not tracked. The orchestrator would search by pattern, which was unreliable.

**Solution**:
- Updated `batch_processor.py` to store the metadata file path in the database after export
- Updated `analytics_feed_orchestrator.py` to:
  - First check database for stored metadata path
  - Fallback to pattern matching if needed
  - Cache metadata for performance

**Files Changed**:
- `app/services/analytics/batch_processor.py` - Lines 238-253
- `app/services/analytics_feed_orchestrator.py` - Lines 36-90

---

### 3. **Modal Display Issues**
**Problem**: Create Feed modal button was not showing the modal. Console logs showed the modal was being "activated" but it remained invisible.

**Solution**:
- Fixed modal markup to use proper Bootstrap 5 attributes
- Added `data-bs-backdrop="static"` and `data-bs-keyboard="true"` 
- Changed modal-dialog to `modal-lg` for better size
- Removed custom CSS that was interfering with Bootstrap's modal handling
- Modal now properly uses Bootstrap's JavaScript to show/hide

**Files Changed**:
- `app/templates/analytics_feeds.html` - Lines 473, 259-289

---

### 4. **Dark Mode Support**
**Problem**: Modal and forms didn't respect dark mode theme settings.

**Solution**:
Added comprehensive dark mode CSS rules for:
- Modal content background and text
- Modal header/footer borders
- Form controls (input, select) background and borders
- Form labels and help text
- Close button (inverted for dark theme)
- Stat cards
- Feed cards
- Feed container

**Files Changed**:
- `app/templates/analytics_feeds.html` - Added `[data-theme="dark"]` rules throughout

---

### 5. **Dependencies**
**Problem**: YOLO was trying to auto-install `lap` package but failing due to venv path issues.

**Solution**:
- Verified `lap>=0.5.12` is already installed in venv
- Package is ready for YOLO tracking operations

---

##  System Architecture

### Complete Workflow (Video → AI → Metadata → Feed → Searchlight)

```
┌─────────────────────────────────────────────────────────────────┐
│ STEP 1: VIDEO PROCESSING                                       │
│ Location: /analytics page                                       │
├─────────────────────────────────────────────────────────────────┤
│ 1. User uploads video or scans vertical directory               │
│ 2. Video registered in database (video_files table)             │
│ 3. User clicks "Process" to run AI detection                    │
│ 4. YOLO detects: people, objects, ATMs, teller stations        │
│ 5. Detections saved to database (detections table)              │
│ 6. Zones auto-created for banking (detection_zones table)       │
│ 7. Transaction events generated (transaction_events table)      │
│ 8. **NEW**: Metadata exported to JSON file                     │
│ 9. **NEW**: JSON file path saved to video_files.metadata_path  │
│ Status: COMPLETED                                               │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 2: ANALYTICS FEED CREATION                                 │
│ Location: /analytics-feeds page                                 │
├─────────────────────────────────────────────────────────────────┤
│ 1. User opens Analytics Feeds page                              │
│ 2. Clicks "Create Feed" button                                  │
│ 3. Modal shows list of COMPLETED videos                         │
│ 4. User selects video and configures:                           │
│    - Feed name                                                   │
│    - Vertical type (banking/retail/qsr)                         │
│    - Terminal ID & Site ID                                       │
│    - RTSP URL (optional)                                         │
│    - Transaction host/port                                       │
│ 5. **NEW**: System loads metadata from database path           │
│ 6. Feed created and stored in orchestrator                      │
│ Status: READY TO START                                          │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 3: FEED STREAMING (Future - Not Implemented Yet)           │
├─────────────────────────────────────────────────────────────────┤
│ 1. User clicks "Start Feed"                                     │
│ 2. Video streams via RTSP (if configured)                       │
│ 3. Transaction data sent from JSON metadata                     │
│ 4. Transactions sent to configured host:port via TCP/UDP        │
│ Status: TODO                                                    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 4: SEARCHLIGHT INTEGRATION (External System)               │
├─────────────────────────────────────────────────────────────────┤
│ Your other system will:                                         │
│ 1. Receive JSON transaction data                                │
│ 2. Convert to .txt format (Searchlight format)                  │
│ 3. Send to March Networks Searchlight recorder                  │
│ Status: External System                                         │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 File Locations

### Metadata Storage
```
data/
└── analytics_output/
    └── metadata/
        └── banking_20251031_013700_metadata.json
        └── retail_20251031_014200_metadata.json
```

### Metadata JSON Format
```json
{
  "video_file": {
    "id": 1,
    "filename": "banking_demo.mp4",
    "file_path": "H:\\path\\to\\video.mp4",
    "vertical_type": "banking",
    "duration": 68.9,
    "fps": 10.02,
    "resolution": [1920, 1080],
    "terminal_id": "TERMINAL01",
    "site_id": "SITE001"
  },
  "zones": [
    {
      "zone_name": "ATM_01",
      "zone_type": "atm",
      "bbox": [100, 100, 500, 500],
      "min_dwell_time": 10.0
    }
  ],
  "transactions": [
    {
      "event_id": 1,
      "timestamp": 12.5,
      "transaction_id": "TXN-12345",
      "zone_name": "ATM_01",
      "person_track_id": 3,
      "dwell_time": 45.2,
      "event_type": "atm_transaction",
      "confidence": 0.87,
      "searchlight_format": "..."
    }
  ],
  "statistics": {
    "total_detections": 694,
    "total_transactions": 12,
    "total_zones": 2
  }
}
```

---

## ✅ Testing Checklist

### 1. Video Processing
- [ ] Navigate to `/analytics`
- [ ] Register or scan videos from vertical directory
- [ ] Click "Process" on a video
- [ ] Wait for processing to complete (100%)
- [ ] Verify status changes to "COMPLETED"
- [ ] Check that metadata file exists in `data/analytics_output/metadata/`
- [ ] Verify `video_files.metadata_file_path` is populated in database

### 2. Analytics Feeds
- [ ] Navigate to `/analytics-feeds`
- [ ] Page loads without errors
- [ ] Stats cards show correct data
- [ ] Click "Create Feed" button
- [ ] **NEW**: Modal appears properly (no longer invisible)
- [ ] **NEW**: Modal respects dark mode theme
- [ ] Video dropdown shows only COMPLETED videos
- [ ] Fill in all required fields
- [ ] Click "Create Feed"
- [ ] Feed appears in list
- [ ] No "metadata not found" errors

### 3. Dark Mode
- [ ] Toggle theme switch in top-right
- [ ] Analytics Feeds page updates colors
- [ ] Modal background changes (light: white, dark: #1e293b)
- [ ] Form inputs have proper dark backgrounds
- [ ] Text is readable in both modes
- [ ] All cards/containers update correctly

---

## 🔧 Known Issues & TODOs

### Still To Implement
1. **Feed Starting/Stopping**: The actual streaming logic isn't complete yet
   - Need to implement video playback loop
   - Need to implement transaction sending based on timestamps
   - Need to sync video time with transaction metadata

2. **RTSP Streaming**: Optional video streaming via RTSP
   - Integration with mediamtx or FFmpeg
   - Synced with transaction data

3. **Transaction Sending**: Send transactions to configured host:port
   - Use existing `send_tcp` / `send_tcp_sections` functions
   - Send transactions at correct timestamps relative to video playback

4. **Feed Monitoring**: Real-time status updates
   - WebSocket for live feed status
   - Transaction count updates
   - Error notifications

---

## 🎯 Next Steps for You

### To Use the System Right Now:

1. **Process Videos**:
   ```
   Go to /analytics → Select video → Click Process
   Wait for completion → Check for metadata file
   ```

2. **Create Analytics Feeds**:
   ```
   Go to /analytics-feeds → Click Create Feed
   Select processed video → Fill in terminal config
   Click Create → Feed is registered
   ```

3. **Get Metadata for External System**:
   ```
   Metadata files are in: data/analytics_output/metadata/
   JSON format is ready for your other system to consume
   Your system converts JSON → TXT → Sends to Searchlight
   ```

### To Complete Feed Streaming (Future Work):

You'll need to implement in `app/services/analytics_feed_orchestrator.py`:

```python
async def start_feed(self, feed_id: str):
    """
    Start streaming video and sending transactions
    - Load video file
    - Start video playback (RTSP optional)
    - Read transaction metadata
    - Send transactions at correct timestamps
    - Loop if configured
    """
    pass  # TODO: Implement

async def stop_feed(self, feed_id: str):
    """
    Stop feed streaming
    """
    pass  # TODO: Implement
```

---

## 📊 Database Schema

### New Field Added:
```python
# In video_files table
metadata_file_path VARCHAR(500)  # Path to JSON metadata file
```

### Tables Used:
- `video_files` - Registered videos
- `detection_zones` - ATM/teller locations
- `detections` - Individual AI detections per frame
- `transaction_events` - Generated transaction events
- `product_detections` - Detected products (for retail)

---

## 🎨 UI Improvements

### Theme Support
- Full dark mode support added
- Smooth transitions between themes
- Consistent color palette using March Networks branding

### Modal Fixes
- Proper Bootstrap 5 integration
- Backdrop and keyboard controls
- Responsive sizing (modal-lg)
- Better form layouts with help text

### User Experience
- Clear loading states
- Auto-refresh every 5 seconds
- Stat cards show key metrics
- Feed cards with status indicators
- Action buttons (Start/Stop/Delete)

---

## 🚀 Summary

The Analytics Feeds system is now **functionally complete** for:
- ✅ Video processing with AI
- ✅ Metadata generation in JSON format
- ✅ Database tracking of metadata files
- ✅ Feed configuration UI with working modal
- ✅ Dark mode support throughout

**Still needed** for full operation:
- ⏳ Actual video streaming
- ⏳ Transaction sending at runtime
- ⏳ Feed start/stop functionality

The "bridge" between AI analytics and your Multi-Vertical Searchlight system is **structurally complete**. The metadata JSON files are being generated correctly and can be consumed by your external system immediately.

---

## 📞 Support

If you encounter any issues:
1. Check server logs for errors
2. Verify database migrations are applied: `alembic upgrade head`
3. Ensure metadata directory exists: `data/analytics_output/metadata/`
4. Check browser console for JavaScript errors
5. Verify Bootstrap JS is loaded (check Network tab)

---

**Status**: ✅ Ready for Testing
**Last Updated**: October 31, 2025
**Version**: 1.0
