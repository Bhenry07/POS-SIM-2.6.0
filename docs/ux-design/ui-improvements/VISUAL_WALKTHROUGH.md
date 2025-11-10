# Visual Walkthrough: Starting AI Sync Streams 🎬

## The Complete Visual Guide

This is a step-by-step visual guide showing exactly what you click and what you see.

---

## Step 1: Navigate to Multi-Vertical Management

**What you see:**

```
┌─────────────────────────────────────────────────────────────┐
│  [☰]  POS Console                                    👤 User │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  SIDEBAR                       MAIN CONTENT                 │
│  ┌─────────────┐              ┌───────────────────────┐    │
│  │ 🏠 Dashboard│              │                       │    │
│  │ 📊 Analytics│  ←── YOU ARE HERE                    │    │
│  │ 🎬 Analytics│              │   Multi-Vertical      │    │
│  │    Feeds    │              │   Management          │    │
│  │ 🏢 Multi-   │  ←── CLICK   │                       │    │
│  │    Vertical │      THIS    │                       │    │
│  │ 🎥 Video    │              │                       │    │
│  │    Library  │              └───────────────────────┘    │
│  └─────────────┘                                            │
└─────────────────────────────────────────────────────────────┘
```

**Action**: Click **"Multi-Vertical Management"** in left sidebar

---

## Step 2: Select Vertical

**What you see:**

```
┌─────────────────────────────────────────────────────────────┐
│  Multi-Vertical Management                                   │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  🏦 Banking  |  🏪 Retail  |  🍔 QSR  |  ⛽ Fuel     │  │
│  │  ^^^^^^^^^^                                           │  │
│  │  CLICK THIS                                           │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌── Banking Vertical ─────────────────────────────────┐   │
│  │                                                       │   │
│  │  Active Streams: 0/3                                 │   │
│  │  Total Transactions: 1,234                           │   │
│  │                                                       │   │
│  │  [Start All Streams]  [Stop All Streams]            │   │
│  │                                                       │   │
│  └───────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌── Terminal Cards ────────────────────────────────────┐   │
│  │  (shown in next step)                                │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

**Action**: Click **"Banking"** tab (or whichever vertical you want)

---

## Step 3: View Terminal Cards

**What you see:**

```
┌─────────────────────────────────────────────────────────────┐
│  Banking Terminals                                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐  │
│  │  Register 1   │  │  Register 2   │  │    ATM 1      │  │
│  │      🔀       │  │      🤖       │  │      🔀       │  │
│  │  BA001_Reg1   │  │  BA001_Reg2   │  │  BA001_ATM1   │  │
│  │               │  │               │  │               │  │
│  │   ○ Offline   │  │   ● Streaming │  │   ○ Offline   │  │
│  │               │  │               │  │               │  │
│  │ stream001     │  │ stream002     │  │ stream003     │  │
│  │               │  │               │  │               │  │
│  │  [▶️] [⏹️] [⚙️] │  │  [▶️] [⏹️] [⚙️] │  │  [▶️] [⏹️] [⚙️] │  │
│  │   ^^      ^^  │  │               │  │   ^^      ^^  │  │
│  │   PLAY   GEAR │  │               │  │   PLAY   GEAR │  │
│  └───────────────┘  └───────────────┘  └───────────────┘  │
│                                                              │
└─────────────────────────────────────────────────────────────┘

Legend:
🔀 = Random Mode
🤖 = AI Sync Mode
○ = Offline (gray dot)
● = Streaming (green dot)
```

**Note**: Register 2 is already configured for AI Sync (🤖) and streaming (●)

---

## Step 4: Configure Terminal for AI Sync

**Action**: Click the **⚙️ gear icon** on Register 1

**Modal appears:**

```
┌─────────────────────────────────────────────────────────────┐
│                                                          [✕] │
│  Terminal Transaction Settings                               │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Terminal ID:                                                │
│  BA001_Register1                                             │
│                                                              │
│  Transaction Mode:                                           │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ Random - Generate random transactions              [▼] │ │
│  │ AI Sync - Use AI-generated transactions from video     │ │ ← CLICK THIS
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  AI Metadata File:  (hidden until AI Sync selected)         │
│                                                              │
│                                                              │
│                                [Cancel]  [Save Changes]     │
│                                             ^^^^^^^^^^^^^^   │
│                                             THEN CLICK THIS  │
└─────────────────────────────────────────────────────────────┘
```

**Actions**:
1. Click dropdown → Select **"AI Sync"**
2. New dropdown appears → Select your metadata file
3. Click **"Save Changes"**

---

## Step 5: After Saving - Icon Changes

**What you see:**

```
┌─────────────────────────────────────────────────────────────┐
│  Banking Terminals                                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌───────────────┐                                          │
│  │  Register 1   │                                          │
│  │      🤖       │  ← ICON CHANGED FROM 🔀 TO 🤖           │
│  │  BA001_Reg1   │                                          │
│  │               │                                          │
│  │   ○ Offline   │  ← Still offline (not streaming yet)    │
│  │               │                                          │
│  │ stream001     │                                          │
│  │               │                                          │
│  │  [▶️] [⏹️] [⚙️] │  ← Now click PLAY (▶️)                  │
│  │   ^^          │                                          │
│  └───────────────┘                                          │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

**Confirmation**: 
- ✅ 🤖 Robot icon now visible
- ✅ Settings saved
- ✅ Ready to start streaming

---

## Step 6: Start the Stream

**Action**: Click the **▶️ Play button**

**What happens:**

```
BEFORE (Offline):
┌───────────────┐
│  Register 1   │
│      🤖       │
│  BA001_Reg1   │
│               │
│   ○ Offline   │  ← Gray dot
│               │
│ stream001     │
│               │
│  [▶️] [⏹️] [⚙️] │
└───────────────┘

AFTER (Streaming):
┌───────────────┐
│  Register 1   │
│      🤖       │
│  BA001_Reg1   │
│               │
│   ● Streaming │  ← Green dot!
│               │
│ stream001     │
│               │
│  [▶️] [⏹️] [⚙️] │  ← Play button dims, Stop button active
└───────────────┘
```

**Server console logs:**
```
[2025-10-31 15:30:00] INFO rtsp_manager: Starting stream001
[2025-10-31 15:30:00] INFO rtsp_manager: Video file: banking_video.mp4
[2025-10-31 15:30:01] INFO rtsp_manager: Stream active: rtsp://localhost:8554/stream001
```

---

## Step 7: Transactions Start Automatically

**What happens (no user action needed):**

```
┌─────────────────────────────────────────────────────────────┐
│  Server Console                                              │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  [15:30:00] INFO rtsp_manager: Stream started               │
│  [15:30:01] INFO ai_sync_manager: Detected AI Sync terminal │
│  [15:30:01] INFO ai_sync_manager: Loading metadata...       │
│  [15:30:01] INFO ai_sync_manager: Loaded 12 transactions    │
│  [15:30:01] INFO ai_sync_manager: Starting playback loop    │
│  [15:30:05] INFO ai_sync_manager: Sending txn 1/12 @ 5.5s   │
│  [15:30:15] INFO ai_sync_manager: Sending txn 2/12 @ 15.2s  │
│  [15:30:32] INFO ai_sync_manager: Sending txn 3/12 @ 32.1s  │
│  ...                                                         │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

**Synchronized Output:**

```
┌──────────────────┐                    ┌──────────────────┐
│  RTSP Stream     │                    │  Transactions    │
│                  │                    │                  │
│  Time: 00:00:05  │ ←── SYNCED! ───→  │  TXN @ 5.5s      │
│  (Video Frame)   │                    │  ATM Withdrawal  │
│                  │                    │  $100.00         │
└──────────────────┘                    └──────────────────┘
         │                                       │
         │                                       │
         ↓                                       ↓
┌─────────────────────────────────────────────────────────────┐
│              Your Recorder / Searchlight                     │
│                                                              │
│  Receives both video + transaction data in perfect sync     │
└─────────────────────────────────────────────────────────────┘
```

---

## Step 8: Verify in VLC

**Action**: Open VLC → Media → Open Network Stream

```
┌─────────────────────────────────────────────────────────────┐
│  VLC Media Player - Open Network Stream                      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Please enter a network URL:                                 │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ rtsp://localhost:8554/stream001                      │ │
│  │ ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^                       │ │
│  │ PASTE THE RTSP URL FROM TERMINAL CARD                 │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│                                            [Play]           │
│                                            ^^^^^            │
│                                            CLICK THIS       │
└─────────────────────────────────────────────────────────────┘
```

**Result**: Video plays and loops continuously!

---

## Step 9: Monitor Status

**Multi-Vertical Page shows:**

```
┌─────────────────────────────────────────────────────────────┐
│  Banking Vertical Status                                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Active Streams: 1/3                                         │
│  Total Transactions: 1,234 → 1,235 → 1,236 (updating!)      │
│                                                              │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐  │
│  │  Register 1   │  │  Register 2   │  │    ATM 1      │  │
│  │      🤖       │  │      🔀       │  │      🔀       │  │
│  │               │  │               │  │               │  │
│  │   ● Streaming │  │   ○ Offline   │  │   ○ Offline   │  │
│  │               │  │               │  │               │  │
│  │  Transactions │  │               │  │               │  │
│  │  sending...   │  │               │  │               │  │
│  │               │  │               │  │               │  │
│  │  [▶️] [⏹️] [⚙️] │  │  [▶️] [⏹️] [⚙️] │  │  [▶️] [⏹️] [⚙️] │  │
│  └───────────────┘  └───────────────┘  └───────────────┘  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Step 10: Stop the Stream

**Action**: Click the **⏹️ Stop button**

```
BEFORE (Streaming):              AFTER (Stopped):
┌───────────────┐               ┌───────────────┐
│  Register 1   │               │  Register 1   │
│      🤖       │               │      🤖       │
│  BA001_Reg1   │               │  BA001_Reg1   │
│               │               │               │
│   ● Streaming │  → STOP →    │   ○ Offline   │
│               │               │               │
│ stream001     │               │ stream001     │
│               │               │               │
│  [▶️] [⏹️] [⚙️] │               │  [▶️] [⏹️] [⚙️] │
│      ^^       │               │   ^^          │
│      CLICK    │               │   CAN START   │
│      THIS     │               │   AGAIN       │
└───────────────┘               └───────────────┘
```

**Server logs:**
```
[15:45:00] INFO rtsp_manager: Stopping stream001
[15:45:00] INFO ai_sync_manager: Stopping AI sync for BA001_Register1
[15:45:01] INFO rtsp_manager: Stream stopped
[15:45:01] INFO ai_sync_manager: AI sync stopped
```

---

## Complete Button Reference

### Terminal Card Buttons

```
┌───────────────┐
│  Terminal     │
│      🤖       │  ← Mode indicator (🤖 = AI Sync, 🔀 = Random)
│               │
│   ● Status    │  ← Status (● green = streaming, ○ gray = offline)
│               │
│  [▶️] [⏹️] [⚙️] │
│   │   │   │   │
│   │   │   └───┼──→ ⚙️ SETTINGS - Configure transaction mode
│   │   │       │
│   │   └───────┼──→ ⏹️ STOP - Stop RTSP stream + transactions
│   │           │
│   └───────────┼──→ ▶️ PLAY - Start RTSP stream (+ auto-start transactions if AI Sync)
│               │
└───────────────┘
```

### Vertical-Level Buttons

```
┌─────────────────────────────────────────────────────────────┐
│  [Start All Streams]  [Stop All Streams]  [Refresh]         │
│   ^^^^^^^^^^^^^^^^^^^  ^^^^^^^^^^^^^^^^                      │
│   Start all terminals  Stop all terminals                    │
│   in this vertical     in this vertical                      │
└─────────────────────────────────────────────────────────────┘
```

---

## Troubleshooting Visual Guide

### ❌ Problem: No 🤖 Icon After Saving

```
Expected:                     Got:
┌───────────────┐            ┌───────────────┐
│      🤖       │            │      🔀       │  ← Still shows Random!
└───────────────┘            └───────────────┘

Solution:
1. Click ⚙️ again
2. Verify "AI Sync" is selected
3. Verify metadata file is selected
4. Click "Save Changes"
5. Hard refresh page (Ctrl+F5)
```

### ❌ Problem: Stream Won't Start (○ Stays Gray)

```
Clicking ▶️ but status stays:
┌───────────────┐
│   ○ Offline   │  ← Still offline!
└───────────────┘

Solution:
1. Check server console for errors
2. Verify MediaMTX is running
3. Check video file exists
4. Verify config.json has correct paths
```

### ❌ Problem: No Transactions Sending

```
Status shows:
┌───────────────┐
│      🤖       │  ← AI Sync mode ✓
│   ● Streaming │  ← Streaming ✓
│               │  
│ But no txns!  │  ← No transactions! ✗
└───────────────┘

Solution:
1. Check metadata file exists
2. Verify transaction host/port configured
3. Check server logs for "ai_sync_manager" messages
4. Test connection to recorder
```

---

## Success Checklist

Use this visual checklist:

- [ ] ✅ Terminal shows **🤖 robot icon**
- [ ] ✅ Status shows **● green dot** (Streaming)
- [ ] ✅ RTSP URL visible on card
- [ ] ✅ Server logs show "AI sync started"
- [ ] ✅ Server logs show "Sending transaction X/Y"
- [ ] ✅ VLC can play the RTSP stream
- [ ] ✅ Transactions incrementing on vertical stats
- [ ] ✅ Video loops smoothly
- [ ] ✅ Transactions loop with video

**If all checked** = 🎉 **SUCCESS!** You're streaming with AI Sync!

---

## Multiple Terminals Visual

**Running 3 terminals at once:**

```
┌───────────────┐  ┌───────────────┐  ┌───────────────┐
│  Register 1   │  │  Register 2   │  │    ATM 1      │
│      🤖       │  │      🤖       │  │      🔀       │
│  BA001_Reg1   │  │  BA001_Reg2   │  │  BA001_ATM1   │
│               │  │               │  │               │
│   ● Streaming │  │   ● Streaming │  │   ● Streaming │
│               │  │               │  │               │
│ AI: 12 txns   │  │ AI: 8 txns    │  │ Random txns   │
│ Video: 68.9s  │  │ Video: 45.2s  │  │ Every 5 min   │
│               │  │               │  │               │
│  [▶️] [⏹️] [⚙️] │  │  [▶️] [⏹️] [⚙️] │  │  [▶️] [⏹️] [⚙️] │
└───────────────┘  └───────────────┘  └───────────────┘

All three streaming independently!
Register 1 & 2: AI Sync with different metadata
ATM 1: Random mode for variety
```

---

## Summary Visual

```
┌──────────────────────────────────────────────────────────┐
│                   COMPLETE WORKFLOW                       │
├──────────────────────────────────────────────────────────┤
│                                                           │
│  1. Analytics Page                                        │
│     Process Video → Generate Metadata                     │
│     ✓ banking_video_metadata.json created                │
│                                                           │
│  2. Multi-Vertical Management                             │
│     Select Banking → View Terminals                       │
│     ✓ See all terminal cards                             │
│                                                           │
│  3. Configure Terminal                                    │
│     Click ⚙️ → Select AI Sync → Choose Metadata         │
│     ✓ 🤖 icon appears                                    │
│                                                           │
│  4. Start Stream                                          │
│     Click ▶️ → Video streams via RTSP                    │
│     ✓ ● green dot appears                                │
│                                                           │
│  5. Auto-Start Transactions                               │
│     AI Sync starts automatically with stream              │
│     ✓ Transactions send to recorder                      │
│                                                           │
│  6. Monitor & Verify                                      │
│     Check logs, test in VLC, verify at recorder           │
│     ✓ Everything synchronized and looping                │
│                                                           │
└──────────────────────────────────────────────────────────┘
```

---

**You're now streaming AI-synchronized video + transactions! 🎉**

For more details, see:
- `HOW_TO_START_STREAMS_AND_TRANSACTIONS.md`
- `QUICK_START_AI_SYNC.md`
- `AI_SYNC_MULTI_VERTICAL_COMPLETE.md`
