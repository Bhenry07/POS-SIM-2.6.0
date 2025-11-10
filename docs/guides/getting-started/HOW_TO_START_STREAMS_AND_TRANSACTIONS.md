# How to Select Video and Start Transactions with AI Sync 🎬

## Complete Step-by-Step Guide

This guide explains how to use the **Multi-Vertical Management** system with **AI Sync Mode** to stream videos and send synchronized transaction data.

---

## Prerequisites ✅

Before you begin, make sure:

1. ✅ Videos are processed with AI Analytics
2. ✅ Metadata JSON files exist in `data/analytics_output/metadata/`
3. ✅ Server is running: `python run_app.py`
4. ✅ MediaMTX is running (for RTSP streaming)

---

## Quick Overview

**Goal**: Stream a video via RTSP and send AI-generated transactions synchronized with the video to your recorder.

**What You'll Do**:
1. Configure a terminal to use AI Sync mode
2. Select the metadata file (which links to video + transactions)
3. Start the RTSP video stream
4. Start the transaction feed
5. Both will run synchronized automatically

---

## Step-by-Step Instructions

### Step 1: Open Multi-Vertical Management Page

1. Navigate to **Multi-Vertical Management** in the left sidebar
2. You'll see a list of verticals (Banking, Retail, QSR, etc.)

---

### Step 2: Select Your Vertical

1. Click on the vertical you want to work with (e.g., **Banking**)
2. The page will show:
   - **Vertical info card** at the top
   - **Streams Grid** showing all terminals for this vertical
   - **Configuration** section

---

### Step 3: Configure Terminal for AI Sync Mode

Each terminal card shows:
- Terminal ID (e.g., "BA001_Register1")
- Status indicator (green dot = streaming, gray = offline)
- Control buttons at the bottom:
  - ▶️ **Play** - Start RTSP stream
  - ⏹️ **Stop** - Stop RTSP stream
  - ⚙️ **Settings** - Configure transaction mode

**To Configure AI Sync**:

1. Click the **⚙️ (gear icon)** on the terminal you want to configure
2. A modal will open: **"Terminal Transaction Settings"**
3. In the modal:
   - **Terminal ID**: Shows the terminal (read-only)
   - **Transaction Mode**: Select **"AI Sync - Use AI-generated transactions from video"**
   - **AI Metadata File**: A dropdown will appear - select your metadata file
     - Files are named like: `banking_video_20251031_metadata.json`
     - Shows transaction count and video info
4. Click **"Save Changes"**
5. Modal closes and terminal card will update

**Visual Indicator**: Terminal card will now show a **🤖 robot icon** in the top-right corner (indicating AI Sync mode)

---

### Step 4: Start the Video Stream

1. On the same terminal card, click the **▶️ Play button**
2. The system will:
   - Start the RTSP stream using the configured video file
   - Stream will be available at: `rtsp://localhost:8554/{stream_name}`
   - Status indicator turns **green**
   - Play button becomes dimmed
   - Stop button becomes active

**What's Happening**:
- Video file is being streamed via MediaMTX
- Video loops continuously
- No transactions are sent yet (next step)

---

### Step 5: Start Transaction Feed

Now you need to start sending the AI-synchronized transactions.

**Option A: Start Individual Terminal Transactions**

Currently, transaction automation is controlled at the vertical level. To start transactions for AI Sync terminals:

1. The system will automatically detect AI Sync mode
2. When transactions are started for the vertical, AI Sync terminals will:
   - Load the metadata file
   - Start playing back transactions at the correct timestamps
   - Synchronize with the video playback
   - Loop continuously with the video

**Option B: Use the Analytics Feeds System (Alternative)**

For more control, you can use the **Analytics Feeds** page:

1. Go to **Analytics Feeds** page (left sidebar)
2. Click **"Create Feed"**
3. Fill in the form:
   - **Feed Name**: Give it a descriptive name
   - **Processed Video**: Select the video (must be completed)
   - **Vertical Type**: Select vertical (e.g., banking)
   - **Terminal ID**: Enter terminal ID (e.g., TERMINAL01)
   - **Transaction Host**: Enter recorder IP (e.g., 192.168.1.100)
   - **Transaction Port**: Enter recorder port (e.g., 8080)
   - **Transaction Protocol**: Select TCP, UDP, or HTTP
4. Click **"Create Feed"**
5. Feed will appear in the feeds list
6. Click **"Start"** button on the feed to begin streaming

---

## Understanding the Transaction Flow

### How AI Sync Works

```
┌─────────────────────────────────────────────────────────┐
│                    Video Playback                        │
│                                                          │
│  Time: 00:00:00 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 01:08:90  │
│                       ▲                                  │
│                       │ Video loops here                 │
└───────────────────────┼──────────────────────────────────┘
                        │
                        │ Synchronized
                        ▼
┌─────────────────────────────────────────────────────────┐
│              Transaction Playback (AI Sync)              │
│                                                          │
│  Metadata: banking_video_metadata.json                   │
│  - Transaction 1 @ 00:00:05 → ATM Withdrawal $100       │
│  - Transaction 2 @ 00:00:15 → Teller Deposit $500       │
│  - Transaction 3 @ 00:00:32 → ATM Withdrawal $200       │
│  ...                                                     │
│  - Transaction 12 @ 00:01:08 → Teller Withdrawal $75    │
│                                                          │
│  When video loops → Transactions loop too               │
└─────────────────────────────────────────────────────────┘
                        │
                        │ Sends transactions via TCP/UDP/HTTP
                        ▼
┌─────────────────────────────────────────────────────────┐
│              Your Recorder/Searchlight                   │
│                                                          │
│  Receives synchronized video + transaction data          │
│  - Can search transactions by time                       │
│  - Can review video at transaction time                  │
│  - Perfect sync for testing/demo                         │
└─────────────────────────────────────────────────────────┘
```

---

## Transaction Modes Explained

### Random Mode (Original)
- **Icon**: 🔀 Shuffle icon
- **Behavior**: Generates random transactions based on catalog
- **Use Case**: Testing with random data, stress testing
- **Configuration**: Set frequency (e.g., every 5 minutes)

### AI Sync Mode (New)
- **Icon**: 🤖 Robot icon
- **Behavior**: Replays AI-generated transactions from video analysis
- **Use Case**: Realistic testing with video-matched data
- **Configuration**: Select metadata file

---

## Checking If It's Working

### Visual Indicators

**Terminal Card**:
- ✅ Green dot = Stream is active
- ✅ 🤖 Icon = AI Sync mode enabled
- ✅ Stream URL shown below terminal name

**Server Logs**:
```
[2025-10-31 15:30:00] INFO ai_sync_manager: Starting AI sync for terminal BA001_Register1
[2025-10-31 15:30:00] INFO ai_sync_manager: Loaded metadata: banking_video_metadata.json
[2025-10-31 15:30:00] INFO ai_sync_manager: Starting playback: 12 transactions, 68.90s duration
[2025-10-31 15:30:05] INFO ai_sync_manager: Sending transaction 1/12 @ 5.5s
[2025-10-31 15:30:15] INFO ai_sync_manager: Sending transaction 2/12 @ 15.2s
```

**Browser Console** (F12):
```
[AI Sync] Starting for terminal: BA001_Register1
[AI Sync] Loaded metadata: 12 transactions
[AI Sync] Starting playback loop
[AI Sync] Sent transaction 1 @ 5.5s
```

---

## Viewing the Video Stream

To view the RTSP stream being sent:

**Option 1: VLC Player**
```
1. Open VLC Media Player
2. Media → Open Network Stream
3. Enter URL: rtsp://localhost:8554/banking_stream001
4. Click Play
```

**Option 2: FFplay (Command Line)**
```bash
ffplay rtsp://localhost:8554/banking_stream001
```

**Option 3: Your Recorder**
- Configure your recorder to receive RTSP stream
- Use the URL shown on the terminal card
- Recorder will receive both video + transaction data

---

## Multiple Terminals at Once

You can run multiple terminals simultaneously:

1. Configure each terminal (AI Sync or Random mode)
2. Start streams individually (click ▶️ on each)
3. Each terminal runs independently
4. Each has its own metadata file
5. All synchronized to their respective videos

**Example Setup**:
- Terminal 1: AI Sync → ATM video → atm_metadata.json
- Terminal 2: AI Sync → Teller video → teller_metadata.json
- Terminal 3: Random → Generates random transactions
- Terminal 4: AI Sync → Another ATM → atm2_metadata.json

---

## Stopping Everything

### Stop Individual Terminal

1. Click **⏹️ Stop button** on terminal card
2. RTSP stream stops
3. Transactions stop (both Random and AI Sync)
4. Status indicator turns gray

### Stop All Streams (Vertical)

1. Use the **"Stop All Streams"** button at the top of the vertical
2. All terminals in that vertical stop
3. All transactions stop

### Stop Entire System

```bash
# Press Ctrl+C in the server console
# Or use:
python stop_all.ps1
```

---

## Troubleshooting

### ❌ No Metadata Files in Dropdown

**Problem**: When selecting AI Sync mode, no metadata files appear

**Solution**:
1. Go to **Analytics** page
2. Process videos with AI first
3. Wait for processing to complete (100%)
4. Check `data/analytics_output/metadata/` directory
5. Files should exist with pattern: `{vertical}_{video}_metadata.json`

### ❌ Stream Won't Start

**Problem**: Clicking play button doesn't start stream

**Solution**:
1. Check MediaMTX is running: `http://localhost:8889`
2. Check server logs for errors
3. Verify video file exists in `data/verticals/{vertical}/videos/`
4. Check config.json has correct video_file path

### ❌ Transactions Not Sending

**Problem**: Video streams but no transactions sent

**Solution**:
1. Check terminal is configured for AI Sync mode (🤖 icon)
2. Check metadata file is selected in terminal settings
3. Verify transaction host/port are configured
4. Check server logs for connection errors
5. Test connection to recorder: `telnet {host} {port}`

### ❌ Transactions Not Synchronized

**Problem**: Transactions don't match video timing

**Solution**:
1. Ensure video file used for streaming = video file used for AI processing
2. Check video FPS in metadata matches actual video
3. Restart both stream and transactions at the same time
4. Check for clock drift in logs (should loop perfectly)

### ❌ "Failed to load terminal settings"

**Problem**: Settings modal shows error

**Solution**:
1. Check browser console (F12) for detailed error
2. Verify API endpoint is accessible: `GET /api/verticals/{vertical}/config`
3. Check vertical config.json exists
4. Restart server if needed

---

## Configuration Files Reference

### Terminal Configuration
Location: `data/verticals/{vertical}/config.json`

```json
{
  "terminals": [
    {
      "terminal_id": "BA001_Register1",
      "terminal_name": "Register 1",
      "camera_id": "CAM001",
      "rtsp_url": "stream001",
      "video_file": "banking_video.mp4",
      "transaction_mode": "ai_sync",
      "ai_metadata_file": "banking_video_metadata.json",
      "transaction_control": {
        "target_host": "192.168.1.100",
        "target_port": 8080,
        "protocol": "tcp"
      }
    }
  ]
}
```

### Metadata File
Location: `data/analytics_output/metadata/{filename}_metadata.json`

```json
{
  "video_file": {
    "filename": "banking_video.mp4",
    "duration": 68.90,
    "fps": 10.02,
    "vertical_type": "banking"
  },
  "transactions": [
    {
      "event_id": 1,
      "timestamp": 5.5,
      "transaction_id": "TXN-001",
      "zone_name": "ATM_01",
      "transaction_type": "atm_withdrawal",
      "amount": 100.00,
      "searchlight_format": "{formatted transaction string}"
    }
  ]
}
```

---

## API Endpoints for Automation

If you want to automate via API:

### Set Terminal Mode
```bash
curl -X POST http://localhost:8090/api/verticals/banking/terminals/BA001_Register1/set-transaction-mode \
  -H "Content-Type: application/json" \
  -d '{"mode": "ai_sync", "metadata_file": "banking_video_metadata.json"}'
```

### Start Stream
```bash
curl -X POST http://localhost:8090/api/rtsp/start \
  -H "Content-Type: application/json" \
  -d '{"rtsp_url": "stream001", "file_path": "path/to/video.mp4"}'
```

### Start Transactions
```bash
curl -X POST http://localhost:8090/api/verticals/banking/terminals/BA001_Register1/start-transactions
```

### Stop Transactions
```bash
curl -X POST http://localhost:8090/api/verticals/banking/terminals/BA001_Register1/stop-transactions
```

---

## Summary Checklist

Use this checklist when setting up a new terminal:

- [ ] Video processed with AI Analytics (100% complete)
- [ ] Metadata JSON file exists
- [ ] Open Multi-Vertical Management page
- [ ] Select your vertical
- [ ] Click gear icon (⚙️) on terminal
- [ ] Select "AI Sync" mode
- [ ] Choose metadata file from dropdown
- [ ] Save settings
- [ ] Verify 🤖 icon appears on terminal
- [ ] Click ▶️ Play to start stream
- [ ] Start transactions for vertical
- [ ] Check logs for transaction sending
- [ ] Verify in your recorder/Searchlight

---

## Quick Reference

| Action | Location | Button/Control |
|--------|----------|----------------|
| Configure terminal mode | Terminal card | ⚙️ Settings button |
| Start video stream | Terminal card | ▶️ Play button |
| Stop video stream | Terminal card | ⏹️ Stop button |
| Start transactions | Vertical level | "Start Feeds" (or individual) |
| View stream | VLC/FFplay | rtsp://localhost:8554/{stream} |
| Check logs | Server console | Look for AI sync messages |
| View metadata | File explorer | data/analytics_output/metadata/ |

---

## Need Help?

1. **Check server logs** - Most issues show detailed errors
2. **Check browser console** (F12) - JavaScript errors appear here
3. **Verify files exist** - Check data directories
4. **Test connectivity** - Use telnet/curl to test connections
5. **Review documentation**:
   - `AI_SYNC_MULTI_VERTICAL_COMPLETE.md` - Full integration details
   - `QUICK_START_ANALYTICS_FEEDS.md` - Analytics feeds system
   - `VIDEO_ANALYTICS_GUIDE.md` - Video processing

---

**Last Updated**: November 1, 2025  
**Status**: ✅ Fully functional  
**Version**: Multi-Vertical AI Sync v1.0
