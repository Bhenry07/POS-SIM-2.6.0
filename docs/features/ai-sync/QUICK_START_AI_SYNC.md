# Quick Start: AI Sync Video + Transactions 🚀

## 5-Minute Setup Guide

### What You're Doing
Streaming a video via RTSP + sending AI-generated transactions synchronized with the video to your recorder.

---

## Prerequisites (One-Time Setup)

```bash
# 1. Start the server
cd "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live"
python run_app.py

# 2. Start MediaMTX (RTSP server)
# (Runs automatically or use start_mediamtx.bat)

# 3. Process a video with AI (one time per video)
# - Open http://localhost:8090
# - Go to Analytics page
# - Scan and process your video
```

---

## The 5 Steps

### 1️⃣ Open Multi-Vertical Management
- Click **"Multi-Vertical Management"** in left sidebar

### 2️⃣ Select Your Vertical
- Click on **Banking** (or Retail, QSR, etc.)
- You'll see terminal cards

### 3️⃣ Configure Terminal for AI Sync
- Click **⚙️ gear icon** on a terminal card
- Select **"AI Sync"** from dropdown
- Choose your **metadata file** (e.g., `banking_video_metadata.json`)
- Click **"Save Changes"**
- Terminal card now shows **🤖 robot icon**

### 4️⃣ Start Video Stream
- Click **▶️ Play button** on same terminal
- Green dot appears = streaming
- Video loops via RTSP

### 5️⃣ Start Transactions
- Transactions start automatically with AI Sync mode
- Or use vertical-level "Start Feeds" button
- Transactions send to your configured recorder

---

## Visual Guide

```
┌─────────────────────────────────────────────────────────────┐
│        Multi-Vertical Management Page                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────── Vertical: Banking ────────────────────────────┐   │
│  │                                                       │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────┐  │   │
│  │  │  Register 1  │  │  Register 2  │  │   ATM 1  │  │   │
│  │  │  🤖 AI Sync  │  │  🔀 Random   │  │ 🤖 AI    │  │   │
│  │  │              │  │              │  │          │  │   │
│  │  │   ● Status   │  │   ○ Status   │  │ ● Status │  │   │
│  │  │              │  │              │  │          │  │   │
│  │  │  [▶️] [⏹️] [⚙️]│  │  [▶️] [⏹️] [⚙️]│  │ [...] │  │   │
│  │  └──────────────┘  └──────────────┘  └──────────┘  │   │
│  │                                                       │   │
│  └───────────────────────────────────────────────────────┘   │
│                                                              │
└─────────────────────────────────────────────────────────────┘

Click Sequence:
1. Click ⚙️ → Configure AI Sync mode → Save
2. Click ▶️ → Start streaming
3. Transactions auto-start (or click vertical "Start Feeds")
```

---

## Terminal Settings Modal

```
┌────────────────────────────────────────────┐
│  Terminal Transaction Settings         ✕  │
├────────────────────────────────────────────┤
│                                            │
│  Terminal ID: BA001_Register1              │
│                                            │
│  Transaction Mode:                         │
│  ┌──────────────────────────────────────┐ │
│  │ AI Sync - Use AI-generated trans... ▼│ │
│  └──────────────────────────────────────┘ │
│                                            │
│  AI Metadata File:                         │
│  ┌──────────────────────────────────────┐ │
│  │ banking_video_metadata.json        ▼│ │
│  │ (12 transactions, 68.90s)            │ │
│  └──────────────────────────────────────┘ │
│                                            │
│                 [Cancel]  [Save Changes]   │
└────────────────────────────────────────────┘
```

---

## What Each Button Does

| Button | Function |
|--------|----------|
| ⚙️ | Open settings - configure AI Sync mode |
| ▶️ | Start RTSP video stream |
| ⏹️ | Stop RTSP video stream |
| 🤖 | Indicator: AI Sync mode active |
| 🔀 | Indicator: Random mode active |
| ● (green) | Stream is running |
| ○ (gray) | Stream is stopped |

---

## Data Flow

```
1. VIDEO FILE                     2. AI PROCESSING
   banking_video.mp4    →→→→→→    Analytics page
   data/verticals/                 YOLO detection
   banking/videos/                 Person tracking
                                   Zone creation
                                   ↓
                                   
3. METADATA GENERATED              4. CONFIGURE TERMINAL
   banking_video_metadata.json     Multi-Vertical page
   data/analytics_output/          ⚙️ Settings
   metadata/                       Select AI Sync
   - 12 transactions               Choose metadata
   - Timestamps                    ↓
   - Zones
   ↓                               
                                   
5. START STREAMING                 6. SYNCHRONIZED OUTPUT
   ▶️ Play button          →→→→→   RTSP: Video loops
   Video: RTSP stream              TCP/UDP: Transactions
   Transactions: AI Sync           Both synchronized
   Both loop together              ↓
                                   Your Recorder/Searchlight
```

---

## Checking It's Working

### ✅ Visual Indicators
- Terminal card shows **🤖 icon** (AI Sync mode)
- Status dot is **green** (streaming)
- RTSP URL shown on card (e.g., `rtsp://localhost:8554/stream001`)

### ✅ Server Console Logs
```
[2025-10-31 15:30:00] INFO ai_sync_manager: Starting AI sync for terminal BA001_Register1
[2025-10-31 15:30:00] INFO ai_sync_manager: Loaded 12 transactions from metadata
[2025-10-31 15:30:05] INFO ai_sync_manager: Sending transaction 1/12 @ 5.5s
```

### ✅ View Stream in VLC
```
1. Open VLC
2. Media → Open Network Stream
3. URL: rtsp://localhost:8554/banking_stream001
4. Play - you should see video looping
```

### ✅ Test Transaction Sending
```bash
# Listen for transactions (Windows PowerShell)
$listener = [System.Net.Sockets.TcpListener]8080
$listener.Start()
Write-Host "Listening on port 8080..."
$client = $listener.AcceptTcpClient()
$stream = $client.GetStream()
$buffer = New-Object byte[] 1024
$bytesRead = $stream.Read($buffer, 0, 1024)
[System.Text.Encoding]::ASCII.GetString($buffer, 0, $bytesRead)
```

---

## Common Mistakes

### ❌ Wrong Order
**Don't**: Start stream before configuring AI Sync  
**Do**: Configure AI Sync first (⚙️) → then start stream (▶️)

### ❌ No Metadata File
**Don't**: Skip video processing in Analytics  
**Do**: Process video → wait for completion → then configure terminal

### ❌ Wrong Video File
**Don't**: Use different video for stream vs. metadata  
**Do**: Use same video file for both AI processing and streaming

### ❌ Forgot to Save Settings
**Don't**: Close modal without clicking "Save Changes"  
**Do**: Always click "Save Changes" after configuring

---

## Multiple Terminals Example

### Scenario: Banking Branch with 2 Registers + 1 ATM

**Register 1** (AI Sync):
- Video: `register1_video.mp4`
- Metadata: `register1_video_metadata.json`
- RTSP: `rtsp://localhost:8554/banking_stream001`
- Transactions: 15 transactions over 90 seconds

**Register 2** (Random):
- Video: `register2_video.mp4`
- Mode: Random transactions
- RTSP: `rtsp://localhost:8554/banking_stream002`
- Transactions: Random every 5 minutes

**ATM 1** (AI Sync):
- Video: `atm_video.mp4`
- Metadata: `atm_video_metadata.json`
- RTSP: `rtsp://localhost:8554/banking_stream003`
- Transactions: 8 transactions over 60 seconds

**All running simultaneously!**

---

## Troubleshooting

### Problem: Can't find metadata files
**Solution**: Go to Analytics page → Process videos first

### Problem: Stream won't start
**Solution**: Check MediaMTX is running at http://localhost:8889

### Problem: No transactions sending
**Solution**: 
1. Verify ⚙️ settings saved correctly
2. Check transaction host/port configured
3. Check server logs for errors

### Problem: Transactions not synchronized
**Solution**: Stop and restart both stream + transactions at same time

---

## File Locations Quick Reference

| What | Where |
|------|-------|
| Videos | `data/verticals/{vertical}/videos/` |
| Metadata | `data/analytics_output/metadata/` |
| Config | `data/verticals/{vertical}/config.json` |
| Logs | Server console output |
| Database | `data/app.db` |

---

## Next Steps

Once you have one terminal working:

1. ✅ Configure more terminals
2. ✅ Process more videos
3. ✅ Mix AI Sync + Random modes
4. ✅ Test with your recorder
5. ✅ Verify transaction format matches Searchlight
6. ✅ Run stress tests with multiple streams

---

## Summary

**To start AI Sync video + transactions**:
1. ⚙️ Configure terminal (AI Sync mode + metadata file)
2. ▶️ Start stream (video loops via RTSP)
3. 🚀 Transactions auto-start (synchronized with video)
4. ✅ Both loop continuously

**That's it! 🎉**

---

For detailed information, see:
- `HOW_TO_START_STREAMS_AND_TRANSACTIONS.md` - Complete guide
- `AI_SYNC_MULTI_VERTICAL_COMPLETE.md` - Full integration docs
- `QUICK_START_ANALYTICS_FEEDS.md` - Analytics feeds system
