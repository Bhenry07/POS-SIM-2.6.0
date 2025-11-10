# Metadata System Fix - AI Video Cue vs Video Analytics

## Problem Identified

You have **TWO separate metadata systems** that were getting confused:

### 1. 🎯 AI Video Cue (Analyze Videos) - **What You Want To Use**

- **Location**: `data/verticals/{vertical}/video_metadata/`
- **Source**: The "Analyze Videos" feature (AI Video Cue v2)
- **Format**: Simple JSON with transaction_cues

```json
{
  "video_file": "video.mp4",
  "duration": 68.9,
  "fps": 10.0,
  "sync_mode": "cues",
  "transaction_cues": [
    {
      "timestamp": 68.9,
      "transaction_type": "purchase",
      "description": "ATM Terminal: complex_transaction"
    }
  ]
}
```

- **Your files**: 11 metadata files found in banking/retail

### 2. ❌ Video Analytics System - **Not What You Want**

- **Location**: `data/analytics_output/metadata/`
- **Source**: The "Video Analytics" feature (object detection system)
- **Format**: Complex JSON with zones, detections, bounding boxes
- **Your files**: 3 metadata files (not actively used)

## What Was Wrong

The code was looking in the **wrong location**:

```python
# OLD CODE - Wrong!
metadata_dir = Path(f"data/analytics_output/metadata")  # Video Analytics location
```

Terminal Settings and Video Metadata Viewer couldn't find your AI Video Cue metadata because they were looking in the Analytics output folder.

## What I Fixed

### File: `app/routers/verticals.py`

**1. get_videos_with_metadata endpoint** (Line ~90)

```python
# FIXED - Now looks in correct location
metadata_dir = Path(f"data/verticals/{vertical_type}/video_metadata")  # AI Video Cue location
```

**2. Metadata format parsing** (Line ~140)

```python
# FIXED - Now handles AI Video Cue format
metadata_video_filename = metadata.get("video_file", "")  # Simple string, not nested object
transaction_cues = metadata.get("transaction_cues", [])   # transaction_cues, not transactions
```

**3. list_metadata_files endpoint** (Line ~668)

```python
# FIXED - Now looks in correct location and handles AI Video Cue format
metadata_dir = os.path.join("data", "verticals", vertical_type, "video_metadata")
video_filename = metadata.get("video_file", "unknown")  # Simple string
transaction_cues = metadata.get("transaction_cues", [])  # AI Video Cue format
```

## Your Metadata Files

After the fix, these 11 files will now be detected:

**Banking** (7 files):

- `131 - Register 1-131-Upgrade Only TnB-20250905.091928-20250905.092037.json`
- `bank_teller_transactions.json`
- `BK12355-POS-1-BK12355-20250911.100112-20250911.100205.json`
- `Break Room-Banking_CEC_GH-20150222.085422-20150222.090307.json`
- `Break Room-Banking_CEC_GH-20150222.090414-20150222.092347.json`
- `Drive Through-Banking_CEC_GH-20150222.132000-20150222.143000.json`
- `Walk-Up ATM-Banking_CEC_GH-20150221.160447-20150221.180137_1.json`

**Retail** (4 files):

- `131 - Register 1-131-Upgrade Only TnB-20250905.091928-20250905.092037.json`
- `BK12355-POS-1-BK12355-20250911.100112-20250911.100205.json`
- `Break Room-Banking_CEC_GH-20150222.090414-20150222.092347.json`
- `WEN0267-POS 1 & 2-WEN0267-20250911.080818-20250911.080911.json`

## Testing

### 1. Restart Server

```powershell
# Stop current server (Ctrl+C in terminal)
# Then restart:
.\start_all.ps1
```

### 2. Test Terminal Settings

1. Open Multi-Vertical Management
2. Click Settings on a terminal
3. Select video: "131 - Register 1-131-Upgrade Only TnB-20250905.091928-20250905.092037.mp4"
4. **Should now see**: ✓ indicator and metadata dropdown populated
5. **Should NOT see**: "No metadata available for this video"

### 3. Test Video Metadata Viewer

1. Open the metadata viewer page
2. Select vertical: Banking
3. Select video from dropdown
4. **Should now see**: List of metadata files with transaction counts

### 4. Verify API Directly

```powershell
# Check videos with metadata
curl http://localhost:8090/api/verticals/banking/videos-with-metadata

# Check metadata files list
curl http://localhost:8090/api/verticals/banking/metadata-files
```

## What You Should See

### Terminal Settings Modal - Before Fix

```
Video File: 131 Register 1 131 Upgrade Only TnB...
Metadata File: [No metadata available for this video]
⚠ No metadata found.
```

### Terminal Settings Modal - After Fix

```
Video File: 131 Register 1 131 Upgrade Only TnB... ✓
Metadata File: [131 - Register 1-131-Upgrade Only TnB-20250905.091928-20250905.092037.json]
✓ 1 transactions detected (AI Sync mode)
```

## About the Two Systems

### When to Use AI Video Cue (What You Want)

- ✅ Use "Analyze Videos" page (`/ai-video-cue-v2`)
- ✅ Simple transaction timing based on visual cues
- ✅ Works with any video (ATM, teller, POS)
- ✅ Metadata stored in `data/verticals/{vertical}/video_metadata/`
- ✅ This is what your RTSP/AI Sync system uses

### When to Use Video Analytics (Optional, Advanced)

- Uses object detection (YOLO)
- Tracks people and objects with bounding boxes
- More complex, requires zone configuration
- Metadata in `data/analytics_output/metadata/`
- Separate system, not needed for basic transaction sync

## Next Steps

1. **Restart the server** to pick up the changes
2. **Test terminal settings** - metadata should now be detected
3. **Configure your terminals** - select video + metadata
4. **Start RTSP streams** with AI Sync enabled

All your existing metadata files will now be recognized! 🎉

## Summary

**Fixed 3 endpoints**:

- ✅ `GET /api/verticals/{vertical}/videos-with-metadata` - Now finds AI Video Cue metadata
- ✅ `GET /api/verticals/{vertical}/metadata-files` - Now lists AI Video Cue metadata
- ✅ Metadata parsing - Now handles AI Video Cue format correctly

**Root cause**: Code was looking in `data/analytics_output/metadata/` instead of `data/verticals/{vertical}/video_metadata/`

**Solution**: Updated all paths to use AI Video Cue location and format
