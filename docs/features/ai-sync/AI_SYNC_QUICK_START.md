# AI Sync Mode - Quick Start Guide

## What is AI Sync Mode?

AI Sync Mode allows terminals in the Multi-Vertical Management system to replay **AI-generated transactions** that are synchronized with video playback. Instead of generating random transactions, the system plays back transactions that were detected from actual video analysis.

## 5-Minute Setup

### Prerequisites

✅ Application running at http://localhost:8090  
✅ At least one vertical created (Banking, Retail, or QSR)  
✅ Video file available for processing  

### Step 1: Process Video (Analytics Page)

1. Navigate to **Analytics** page
2. Click **"Scan Videos"** for your vertical
3. Select video file and click **"Register"**
4. Click **"Process"** button
5. Wait for AI detection to complete (~30-60 seconds for 1-minute video)

**Result:** Metadata JSON file created in `data/verticals/{vertical}/metadata/`

### Step 2: Configure Terminal (Multi-Vertical Management)

1. Navigate to **Multi-Vertical Management** page
2. Select your vertical from left sidebar
3. Find a terminal card
4. Click the **⚙️ gear icon** on the terminal
5. In the modal:
   - Change **Transaction Mode** to **"AI Sync"**
   - Select a **metadata file** from dropdown
   - Click **"Save Changes"**

**Result:** Terminal configured to use AI-generated transactions

### Step 3: Start Everything

1. On the same terminal, click **▶️ Play** button to start video stream
2. Click vertical's **"Start Feeds"** button to start transactions
3. Watch the magic happen! 🎉

**Result:** Video streams and AI-synced transactions play in perfect harmony

## Visual Guide

```
┌─────────────────────────────────────────────┐
│         Multi-Vertical Management            │
│  ┌────────────────────────────────────────┐ │
│  │  Terminal: BA001_Register1      🤖      │ │  ← Robot icon = AI Sync
│  │  ┌──────────────────────┐              │ │
│  │  │  ● Streaming         │              │ │
│  │  └──────────────────────┘              │ │
│  │  [▶️ Play] [⏹️ Stop] [⚙️ Settings]     │ │  ← Click gear for settings
│  └────────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────┐
│      Terminal Transaction Settings           │
│  ┌────────────────────────────────────────┐ │
│  │  Terminal ID: BA001_Register1          │ │
│  │                                         │ │
│  │  Transaction Mode:                     │ │
│  │  ┌─────────────────────────────────┐  │ │
│  │  │  ✓ AI Sync  ▼                   │  │ │  ← Select AI Sync
│  │  └─────────────────────────────────┘  │ │
│  │                                         │ │
│  │  AI Metadata File:                     │ │
│  │  ┌─────────────────────────────────┐  │ │
│  │  │  video_20231030.json (12 txns)  │  │ │  ← Pick metadata file
│  │  └─────────────────────────────────┘  │ │
│  │                                         │ │
│  │         [Cancel]  [Save Changes]       │ │
│  └────────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
```

## Mode Indicators

Look for these icons on terminal cards:

- 🤖 **Robot icon** = AI Sync Mode (using AI-generated transactions)
- 🔀 **Shuffle icon** = Random Mode (generating random transactions)

## Switching Modes

You can switch between modes anytime:

1. Click **⚙️ Settings** on terminal card
2. Change **Transaction Mode** dropdown
3. Click **Save Changes**
4. Restart transactions for changes to take effect

## Troubleshooting

### "No metadata files available"

**Problem:** Dropdown shows no files

**Fix:**
1. Go to Analytics page
2. Process at least one video
3. Wait for processing to complete
4. Return to Multi-Vertical Management
5. Open Terminal Settings again

### Transactions not synchronized with video

**Problem:** Transactions don't match what's happening in video

**Fix:**
1. Verify same video file is used for:
   - RTSP stream (check terminal's `video_file` setting)
   - AI processing (check in Analytics page)
2. Stop and restart both stream and transactions
3. Ensure they start at the same time

### Settings not saving

**Problem:** Mode reverts to Random after saving

**Fix:**
1. Check browser console for errors (F12)
2. Verify you have edit permissions
3. Try refreshing the page
4. Check `data/verticals/{vertical}/config.json` file exists

## What's Happening Behind the Scenes?

When you start a terminal in AI Sync mode:

1. **Metadata Loaded** - JSON file with transaction timestamps read from disk
2. **Player Created** - AISyncTransactionPlayer instance initialized
3. **Playback Started** - Background task begins
4. **Synchronized Replay** - Transactions sent at exact video timestamps
5. **Continuous Loop** - When video loops, transactions loop too

## Example Use Case

**Banking Vertical with ATM Video:**

1. Upload 60-second video showing person using ATM
2. AI processes video and detects:
   - Person approaching ATM at 5 seconds
   - Card inserted at 8 seconds
   - Cash dispensed at 15 seconds
   - Person leaving at 20 seconds
3. Metadata generated with withdrawal transaction at 15s
4. Configure terminal for AI Sync mode
5. Start stream + transactions
6. Every 60 seconds (video loop), withdrawal transaction sent at exactly 15s
7. Perfect synchronization for testing Searchlight transaction search

## Next Steps

- ✅ Process multiple videos for variety
- ✅ Configure different terminals with different modes
- ✅ Mix AI Sync and Random terminals in same vertical
- ✅ Test transaction search in Searchlight with synced data

## Need Help?

- Full documentation: [AI_SYNC_MULTI_VERTICAL_COMPLETE.md](AI_SYNC_MULTI_VERTICAL_COMPLETE.md)
- Video Analytics: [VIDEO_ANALYTICS_GUIDE.md](VIDEO_ANALYTICS_GUIDE.md)
- API Reference: [AI_SYNC_MULTI_VERTICAL_COMPLETE.md#api-reference](AI_SYNC_MULTI_VERTICAL_COMPLETE.md#api-reference)

**Happy syncing! 🎬💳**
