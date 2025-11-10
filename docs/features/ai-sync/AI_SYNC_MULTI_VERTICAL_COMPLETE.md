# AI Sync Multi-Vertical Integration - Complete

## Overview

The Multi-Vertical Management system now supports **AI Sync Mode** for transaction generation. Each terminal can be configured to use either:

1. **Random Mode** - Generates random transactions based on catalog (original behavior)
2. **AI Sync Mode** - Replays AI-generated transactions synchronized with video playback

## Architecture

### Key Components

1. **AISyncManager** (`app/services/ai_sync_manager.py`)
   - Manages AI sync players for multiple terminals simultaneously
   - Tracks playback status for each terminal
   - Handles start/stop operations

2. **TerminalConfig Model** (`app/models/verticals.py`)
   - Added `transaction_mode` field (random/ai_sync)
   - Added `ai_metadata_file` field for metadata path

3. **API Endpoints** (`app/routers/verticals.py`)
   - `/api/verticals/{vertical}/terminals/{terminal}/start-transactions` - Start transactions (auto-detects mode)
   - `/api/verticals/{vertical}/terminals/{terminal}/stop-transactions` - Stop transactions (handles both modes)
   - `/api/verticals/{vertical}/terminals/{terminal}/set-transaction-mode` - Configure transaction mode
   - `/api/verticals/{vertical}/metadata-files` - List available metadata files

4. **UI Components** (`app/templates/pages/multi-vertical-management.html`)
   - Terminal Settings Modal for configuring transaction mode
   - Mode indicators on terminal cards (robot icon = AI Sync, shuffle icon = Random)
   - Settings button (gear icon) on each terminal

## Workflow

### Complete End-to-End Process

#### Step 1: Process Videos with AI Analytics

1. Navigate to **Analytics** page
2. Click "Scan Videos" for your vertical (e.g., Banking)
3. Select videos and click "Register"
4. Click "Process" to run AI detection
5. Wait for processing to complete
6. AI will generate metadata JSON files in `data/verticals/{vertical}/metadata/`

#### Step 2: Configure Terminal for AI Sync

1. Navigate to **Multi-Vertical Management** page
2. Select your vertical from the left sidebar
3. Find the terminal you want to configure
4. Click the **gear icon** (⚙️) on the terminal card
5. In the Terminal Settings modal:
   - Select "AI Sync" from Transaction Mode dropdown
   - Choose a metadata file from the list
   - Click "Save Changes"

#### Step 3: Start Video Stream & Transactions

1. On the same terminal card, click the **play button** (▶️) to start the RTSP stream
2. The video will begin streaming via RTSP
3. Click the same terminal's transaction start (handled via vertical's "Start Feeds" button or terminal automation)
4. AI Sync will automatically:
   - Load the metadata file
   - Play back transactions synchronized with the video
   - Loop continuously (matching video loop)

### How It Works

```
┌─────────────────────────────────────────────────────────────┐
│                    Video Processing Flow                     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  1. Upload video → data/verticals/{vertical}/videos/        │
│  2. AI Analytics processes video → detects persons/objects  │
│  3. Generate metadata → data/verticals/{vertical}/metadata/ │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                 Terminal Configuration                        │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  Terminal Settings Modal:                                    │
│  • Transaction Mode: AI Sync                                 │
│  • Metadata File: video_metadata_20231030.json              │
│  • Saved to config.json                                      │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Runtime Execution                          │
└─────────────────────────────────────────────────────────────┘
                            │
                  ┌─────────┴─────────┐
                  ▼                   ▼
         ┌────────────────┐  ┌──────────────────┐
         │  RTSP Stream   │  │  AI Sync Player  │
         │  (Video Loop)  │  │  (Transaction)   │
         └────────────────┘  └──────────────────┘
                  │                   │
                  └─────────┬─────────┘
                            ▼
                ┌─────────────────────┐
                │   Synchronized      │
                │   Video + Data      │
                └─────────────────────┘
```

## Configuration

### Terminal Configuration Structure

```json
{
  "terminal_id": "BA001_Register1",
  "terminal_name": "Register 1",
  "camera_id": "CAM001",
  "rtsp_url": "stream001",
  "rtsp_port": 8554,
  "operator_id": "001",
  "operator_name": "System",
  "terminal_type": "Register",
  "video_file": "banking_video.mp4",
  "transaction_mode": "ai_sync",
  "ai_metadata_file": "banking_video_metadata.json"
}
```

### Metadata File Structure

Metadata files are JSON files generated by the AI Analytics system:

```json
{
  "video_file": {
    "filename": "banking_video.mp4",
    "duration": 68.90,
    "fps": 10.02,
    "vertical_type": "banking",
    "terminal_id": "BA001_Register1"
  },
  "transactions": [
    {
      "timestamp": 5.5,
      "transaction_type": "atm_withdrawal",
      "amount": 100.00,
      "zone_id": "zone_atm_1",
      "confidence": 0.85
    },
    {
      "timestamp": 15.2,
      "transaction_type": "teller_deposit",
      "amount": 500.00,
      "zone_id": "zone_teller_1",
      "confidence": 0.92
    }
  ],
  "zones": [
    {
      "zone_id": "zone_atm_1",
      "zone_name": "ATM Machine 1",
      "zone_type": "atm",
      "bbox": [100, 150, 300, 450]
    }
  ],
  "statistics": {
    "total_detections": 694,
    "total_transactions": 12,
    "average_confidence": 0.87
  },
  "generated_at": "2025-10-30T14:30:00Z"
}
```

## API Reference

### Set Transaction Mode

```http
POST /api/verticals/{vertical_type}/terminals/{terminal_id}/set-transaction-mode
Content-Type: application/json

{
  "mode": "ai_sync",
  "metadata_file": "video_metadata.json"
}
```

**Response:**
```json
{
  "message": "Transaction mode updated for terminal BA001_Register1",
  "terminal_id": "BA001_Register1",
  "vertical_type": "banking",
  "mode": "ai_sync",
  "metadata_file": "video_metadata.json"
}
```

### List Metadata Files

```http
GET /api/verticals/{vertical_type}/metadata-files
```

**Response:**
```json
{
  "vertical_type": "banking",
  "metadata_files": [
    {
      "filename": "banking_video_metadata.json",
      "video_file": "banking_video.mp4",
      "duration": 68.90,
      "total_transactions": 12,
      "vertical_type": "banking",
      "generated_at": "2025-10-30T14:30:00Z"
    }
  ]
}
```

### Start Transactions (AI Sync)

```http
POST /api/verticals/{vertical_type}/terminals/{terminal_id}/start-transactions
```

If terminal is configured for AI Sync, this will:
1. Load the configured metadata file
2. Initialize AISyncTransactionPlayer
3. Start synchronized playback
4. Loop continuously with video

**Response (AI Sync Mode):**
```json
{
  "message": "AI sync transaction playback started for terminal BA001_Register1",
  "terminal_id": "BA001_Register1",
  "vertical_type": "banking",
  "mode": "ai_sync",
  "metadata_file": "banking_video_metadata.json",
  "total_transactions": 12
}
```

**Response (Random Mode):**
```json
{
  "message": "Random transaction automation started for terminal BA001_Register1",
  "terminal_id": "BA001_Register1",
  "vertical_type": "banking",
  "mode": "random",
  "frequency_seconds": 300
}
```

### Stop Transactions

```http
POST /api/verticals/{vertical_type}/terminals/{terminal_id}/stop-transactions
```

Automatically detects mode and stops appropriately.

### Get Terminal Status

```http
GET /api/verticals/{vertical_type}/terminal-status
```

**Response:**
```json
{
  "vertical_type": "banking",
  "terminals": {
    "BA001_Register1": {
      "status": "running",
      "mode": "ai_sync",
      "metadata_file": "banking_video_metadata.json",
      "frequency": null,
      "last_transaction": null
    },
    "BA001_Register2": {
      "status": "running",
      "mode": "random",
      "frequency": 300,
      "metadata_file": null,
      "last_transaction": "2025-10-30T15:30:00Z"
    }
  }
}
```

## UI Features

### Terminal Cards

Each terminal card now shows:

- **Terminal ID** - Top center
- **Mode Indicator** - Top right corner
  - 🤖 Robot icon = AI Sync mode
  - 🔀 Shuffle icon = Random mode
- **Status Indicator** - Center
  - Dot color (green = streaming, gray = offline)
  - Status text
- **Control Buttons** - Bottom
  - ▶️ Play - Start RTSP stream
  - ⏹️ Stop - Stop RTSP stream
  - ⚙️ Settings - Configure transaction mode

### Terminal Settings Modal

Opens when clicking the gear icon:

1. **Terminal ID** - Display only
2. **Transaction Mode** - Dropdown
   - Random - Generate random transactions
   - AI Sync - Use AI-generated transactions from video
3. **AI Metadata File** - Dropdown (shown only for AI Sync mode)
   - Lists all available metadata files
   - Shows transaction count and duration
   - Auto-loads when mode is changed to AI Sync

## Data Flow

### AI Sync Mode Data Flow

```
Video Upload
    │
    ▼
AI Processing (Analytics Page)
    │
    ▼
Metadata Generation
    │
    ├─→ data/verticals/{vertical}/metadata/{filename}.json
    │
    ▼
Terminal Configuration (Multi-Vertical Page)
    │
    ├─→ data/verticals/{vertical}/config.json
    │   {terminal.transaction_mode = "ai_sync"}
    │   {terminal.ai_metadata_file = "{filename}.json"}
    │
    ▼
Runtime (Start Transactions)
    │
    ├─→ AISyncManager.start_terminal()
    │       │
    │       ├─→ Load metadata from JSON
    │       ├─→ Create AISyncTransactionPlayer
    │       ├─→ Start background playback task
    │       │       │
    │       │       ├─→ Loop through transactions
    │       │       ├─→ Wait for timestamp match
    │       │       ├─→ Send transaction via TCP/UDP/HTTP
    │       │       ├─→ Loop video when complete
    │       │       └─→ Repeat continuously
    │       │
    │       └─→ Track status in terminal_automation_status
    │
    ▼
Transaction Delivery
    │
    ├─→ Target System (Recorder/Searchlight)
    │
    └─→ Synchronized with RTSP video stream
```

## Troubleshooting

### No Metadata Files Available

**Problem:** "No metadata files available" shown in Terminal Settings modal

**Solution:**
1. Ensure videos have been processed through Analytics page
2. Check `data/verticals/{vertical}/metadata/` directory exists
3. Verify JSON files are present and valid
4. Re-process videos if needed

### AI Sync Not Starting

**Problem:** Terminal shows error when trying to start transactions in AI Sync mode

**Possible Causes:**
1. **Metadata file not found** - Check file path in config matches actual file
2. **Invalid metadata format** - Verify JSON structure matches expected format
3. **Missing target configuration** - Ensure transaction_control has target_host/port

**Check logs:**
```
[2025-10-30 15:30:00] ERROR ai_sync_manager: Failed to start AI sync for terminal BA001_Register1: Metadata file not found
```

### Transactions Not Synchronized

**Problem:** Transactions don't match video timing

**Solution:**
- Verify video file used for RTSP stream matches video used for AI processing
- Check video FPS and duration in metadata match actual video
- Ensure both video stream and transaction player started at same time

### Mode Not Saving

**Problem:** Terminal mode reverts to Random after saving

**Solution:**
1. Check config.json file permissions
2. Verify API endpoint returns success
3. Clear browser cache and reload
4. Check browser console for JavaScript errors

## Best Practices

### Video Preparation

1. **Consistent Video Files** - Use same video file for:
   - AI processing (Analytics page)
   - RTSP streaming (Multi-Vertical page)
   
2. **Video Quality** - Higher quality = better AI detection:
   - Minimum 720p recommended
   - 30 FPS or higher preferred
   - Good lighting conditions

3. **Video Length** - Optimal range:
   - 30-120 seconds for best loop synchronization
   - Longer videos work but may have drift over time

### Transaction Configuration

1. **Zone Definition** - Define clear zones in video for:
   - ATM machines
   - Teller stations
   - Checkout counters
   - Ensures accurate transaction detection

2. **Confidence Threshold** - Adjust in AI processing:
   - Higher threshold = fewer false positives
   - Lower threshold = more transactions detected
   - Default 0.5 is good starting point

3. **Testing** - Always test new configurations:
   - Start with one terminal in AI Sync mode
   - Verify synchronization with video
   - Check transaction format matches requirements
   - Scale to multiple terminals once validated

### System Resource Management

1. **Concurrent AI Sync Terminals** - Monitor system resources:
   - Each AI sync player runs independently
   - CPU/memory usage scales with number of active terminals
   - Consider staggering start times for many terminals

2. **Metadata File Size** - Keep reasonable:
   - Typical file: 50-200 KB
   - Large files (>1MB) may impact load time
   - Consider splitting very long videos

## Future Enhancements

Potential improvements for future versions:

1. **Live Sync Indicator** - Visual feedback showing video/transaction sync status
2. **Sync Offset Adjustment** - Fine-tune timing if drift occurs
3. **Multi-File Support** - Rotate through multiple metadata files
4. **Schedule-Based Switching** - Auto-switch between Random/AI Sync by time of day
5. **Real-time Analytics** - Generate transactions from live video streams
6. **Advanced Zone Configuration** - UI for drawing/editing detection zones

## Related Documentation

- [Video Analytics Guide](VIDEO_ANALYTICS_GUIDE.md) - How to process videos with AI
- [Analytics Feeds Complete](ANALYTICS_FEEDS_COMPLETE_GUIDE.md) - Analytics feeds system
- [Multi-Vertical Management](MULTI_VERTICAL_MANAGEMENT.md) - Vertical configuration
- [Transaction Format](TRANSACTION_FORMAT.md) - Transaction data structure

## Summary

The AI Sync integration bridges the gap between video analytics and transaction generation in the Multi-Vertical Management system. By allowing terminals to replay AI-generated transactions synchronized with video playback, the system provides realistic, video-matched transaction data for testing March Networks Searchlight and similar video surveillance systems.

**Key Benefits:**
- ✅ Realistic transaction data matched to actual video events
- ✅ Per-terminal configuration flexibility
- ✅ Seamless integration with existing Multi-Vertical system
- ✅ No disruption to Random mode functionality
- ✅ Easy switching between modes via UI

**Status:** ✅ **COMPLETE** - Ready for testing and deployment
