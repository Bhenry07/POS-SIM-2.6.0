# AI Sync Simplified Workflow Guide

## Overview
The AI Sync system has been simplified to make it easier to understand and use. This guide explains the complete workflow from start to finish.

## Complete Workflow

### 1. Process Videos with AI Analytics
**Location:** Video Analytics page (`/analytics`)

1. Click **"Scan Vertical Videos"** button
2. Select your vertical (e.g., Banking, Retail, QSR)
3. The system scans for videos in: `data/verticals/{vertical}/videos/`
4. Click **"Register"** next to videos you want to process
5. Click **"Process Video"** to run AI detection
   - This detects people, objects, and transactions
   - Generates metadata files in: `data/analytics_output/metadata/`
   - Metadata files are named: `{vertical}_{timestamp}_metadata.json`

**What gets generated:**
- Person detections (bounding boxes, timestamps)
- Object detections (items, ATMs, teller stations)
- Zone definitions (ATM zones, teller zones, etc.)
- Transaction events (when people interact with zones)
- Full metadata JSON file for replay

### 2. Configure Terminal for AI Sync Mode
**Location:** Multi-Vertical Management page (`/multi-vertical-management`)

1. Select your vertical from the sidebar
2. In the terminal stream cards, click the **⚙️ Settings** icon
3. Terminal Settings Modal opens:
   - **Transaction Mode:** Select "AI Sync"
   - **Video Selection:** Choose a video that has been processed
     - Only videos with AI metadata will appear in the dropdown
     - You'll see: Video name, duration, number of transactions
   - **Metadata Info Card:** Shows detailed information:
     - Video name and duration
     - Resolution and FPS
     - Number of transactions detected
     - When it was processed
     - Metadata filename
4. Click **"Save Changes"**

**What happens:**
- Terminal config is updated with selected metadata file
- Config saved to: `data/verticals/{vertical}/config.json`
- Terminal is now ready to use AI Sync mode

### 3. Start Terminal with AI Sync
**Location:** Multi-Vertical Management page (`/multi-vertical-management`)

1. In the terminal stream card, click the **▶️ Play** button
2. System starts BOTH:
   - **Video stream:** Plays the video via RTSP
   - **Transaction generator:** Replays AI-detected transactions
     - Transactions are sent at the exact timestamps from the video
     - Video and transactions stay synchronized

**What's happening behind the scenes:**
- Video streams from: `data/verticals/{vertical}/videos/{video_file}`
- Transactions read from: `data/analytics_output/metadata/{metadata_file}.json`
- Transaction generator reads the metadata and replays events
- Transactions are sent to: `data/outbox/{vertical}/{terminal_id}/`
- Format matches Searchlight's expected format (`.txt` files)

### 4. Monitor the Stream
**Location:** Multi-Vertical Management page

- Terminal card shows:
  - **Status:** Streaming (green) or Stopped (gray)
  - **Mode indicator:** Shows "AI Sync" or "Random"
  - **Transaction count:** Updates in real-time

- Click **⏹️ Stop** button to stop both video and transactions

## Key Features

### Simplified Video Selection
- **No more confusion:** Select video directly by name
- **See what's available:** Only processed videos show up
- **Clear information:** See transaction count, duration, etc. before selecting
- **Visual feedback:** Info card shows all details about selected video

### Synchronized Playback
- **Perfect timing:** Transactions match video timeline
- **Loop support:** Video and transactions loop together
- **No drift:** System maintains synchronization

### Metadata Storage
- **Centralized location:** All metadata in `data/analytics_output/metadata/`
- **JSON format:** Easy to read and modify
- **Complete information:** Detections, zones, transactions, video info

## File Structure

```
data/
├── verticals/
│   └── {vertical}/
│       ├── videos/                    # Source videos
│       │   └── *.mp4
│       └── config.json                # Contains terminal settings
│
├── analytics_output/
│   └── metadata/                      # AI-generated metadata
│       └── {vertical}_{timestamp}_metadata.json
│
└── outbox/
    └── {vertical}/
        └── {terminal_id}/             # Transaction output files
            └── *.txt                  # Searchlight format
```

## Configuration Format

### Terminal Config (in config.json)
```json
{
  "terminal_id": "TERMINAL01",
  "transaction_mode": "ai_sync",
  "ai_metadata_file": "banking_20251031_230139_metadata.json"
}
```

### Metadata File Structure
```json
{
  "video_file": {
    "id": 1,
    "filename": "video.mp4",
    "vertical_type": "banking",
    "duration": 68.89,
    "fps": 10.015,
    "resolution": [1920, 1080],
    "terminal_id": "TERMINAL01"
  },
  "zones": [
    {
      "zone_name": "ATM_01",
      "zone_type": "atm",
      "coordinates": {...}
    }
  ],
  "transactions": [
    {
      "transaction_id": "TXN001",
      "timestamp": 5.2,
      "zone_name": "ATM_01",
      "amount": 100.00,
      "items": [...]
    }
  ]
}
```

## Troubleshooting

### No videos appear in AI Sync dropdown
**Problem:** Video selection dropdown shows "No videos with AI metadata found"

**Solution:**
1. Go to Video Analytics page
2. Process the video with AI first
3. Wait for processing to complete
4. Return to Multi-Vertical Management and try again

### Transaction mode saves but doesn't work
**Problem:** Terminal still generates random transactions

**Solution:**
1. Verify metadata file exists in `data/analytics_output/metadata/`
2. Check terminal config in `data/verticals/{vertical}/config.json`
3. Make sure `transaction_mode` is set to `"ai_sync"`
4. Make sure `ai_metadata_file` points to valid metadata file
5. Restart the terminal stream

### Video and transactions not synchronized
**Problem:** Transactions don't match what's happening in video

**Solution:**
1. Check that correct metadata file is selected
2. Verify metadata file has transaction timestamps
3. Re-process video with AI if metadata seems incorrect
4. Make sure video file path in metadata matches actual video

### "No metadata found" error when creating analytics feed
**Problem:** Can't create analytics feed because no metadata exists

**Solution:**
This is expected! The analytics feed system is separate. For Multi-Vertical AI Sync:
1. Use Multi-Vertical Management page (not Analytics Feeds)
2. Configure terminal with AI Sync mode
3. Start the terminal stream directly

## Tips for Best Results

1. **Video Quality:** Use clear, well-lit videos for better AI detection
2. **Frame Rate:** 10-15 FPS is ideal for transaction detection
3. **Duration:** Shorter videos (1-5 minutes) are easier to work with
4. **File Naming:** Use descriptive names for videos to identify them easily
5. **Testing:** Process one video first to verify results before batch processing

## Comparison: Random vs AI Sync Mode

| Feature | Random Mode | AI Sync Mode |
|---------|-------------|--------------|
| Transaction generation | Random based on catalog | Replays AI-detected transactions |
| Timing | Random intervals | Exact timestamps from video |
| Items | Random from catalog | Detected items from video |
| Video sync | No sync | Perfect sync |
| Setup | Just select mode | Select video + metadata |
| Use case | Demo/testing | Realistic scenarios |

## Next Steps

After configuring AI Sync mode:
1. ✅ Your terminal will use AI-detected transactions
2. ✅ Video and transactions will be synchronized
3. ✅ Transactions will be sent to Searchlight in correct format
4. ✅ You can switch back to Random mode anytime via settings

## Support

If you encounter issues:
1. Check console logs for error messages
2. Verify file paths and permissions
3. Ensure AI processing completed successfully
4. Review this guide's troubleshooting section
