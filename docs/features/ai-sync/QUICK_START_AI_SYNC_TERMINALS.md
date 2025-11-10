# Quick Start: AI Sync for Terminals

## 3-Step Process

### Step 1: Process Video with AI
**Page:** Video Analytics (`/analytics`)

```
1. Click "Scan Vertical Videos"
2. Select vertical (e.g., Banking)
3. Click "Register" next to video
4. Click "Process Video"
5. Wait for processing to complete
```

**Result:** Metadata file created with transaction data

---

### Step 2: Configure Terminal
**Page:** Multi-Vertical Management (`/multi-vertical-management`)

```
1. Select vertical from sidebar
2. Find terminal in stream grid
3. Click ⚙️ (settings icon)
4. Select "AI Sync" mode
5. Choose video from dropdown
6. Review video details in info card
7. Click "Save Changes"
```

**Result:** Terminal configured to use AI-detected transactions

---

### Step 3: Start Stream
**Page:** Multi-Vertical Management (same page)

```
1. Click ▶️ (play button) on terminal
2. Watch video stream and transactions sync
3. Click ⏹️ (stop button) to stop
```

**Result:** Video and transactions running in perfect sync

---

## Visual Flow

```
┌─────────────────┐
│ Video Analytics │
│                 │
│ 1. Upload video │
│ 2. Process AI   │
│ 3. Get metadata │
└────────┬────────┘
         │
         ├─► Metadata file created
         │   (banking_20251031_230139_metadata.json)
         │
         ▼
┌─────────────────────────┐
│ Multi-Vertical Mgmt     │
│                         │
│ 1. Open terminal        │
│    settings (⚙️)        │
│ 2. Select "AI Sync"     │
│ 3. Pick video           │
│ 4. Save                 │
└────────┬────────────────┘
         │
         ├─► Terminal configured
         │   (config.json updated)
         │
         ▼
┌─────────────────────────┐
│ Stream Terminal         │
│                         │
│ 1. Click play (▶️)     │
│ 2. Video streams        │
│ 3. Transactions sync    │
└─────────────────────────┘
```

---

## What You'll See

### Terminal Settings Modal

```
┌──────────────────────────────────────────┐
│ Terminal Transaction Settings         [X]│
├──────────────────────────────────────────┤
│                                          │
│ Terminal ID: TERMINAL01                  │
│                                          │
│ Transaction Mode:                        │
│ ┌──────────────────────────────────┐   │
│ │ AI Sync ▼                        │   │
│ └──────────────────────────────────┘   │
│ Random mode: Random transactions        │
│ AI Sync mode: Replay AI transactions   │
│                                          │
│ Select Video with AI Metadata:          │
│ ┌──────────────────────────────────┐   │
│ │ 131 - Register 1 - Upgrade ▼    │   │
│ └──────────────────────────────────┘   │
│ Only processed videos shown             │
│                                          │
│ ┌────────────────────────────────────┐ │
│ │ Selected Video Details             │ │
│ ├────────────────────────────────────┤ │
│ │ Video: 131 - Register 1            │ │
│ │ Duration: 69 seconds               │ │
│ │ Resolution: 1920x1080              │ │
│ │ Transactions: 25 detected          │ │
│ │ Processed: 10/30/2025 11:01 PM    │ │
│ └────────────────────────────────────┘ │
│                                          │
│              [Cancel] [Save Changes]     │
└──────────────────────────────────────────┘
```

### Terminal Stream Card (After Configuration)

```
┌────────────────────────┐
│ TERMINAL01         🤖 │ ← AI Sync indicator
├────────────────────────┤
│ 🟢 Streaming           │
│                        │
│ ▶️ ⏹️ ⚙️              │
│                        │
│ 25 transactions        │
└────────────────────────┘
```

---

## File Locations

```
Project Root
│
├── data/
│   │
│   ├── verticals/
│   │   └── banking/
│   │       ├── videos/
│   │       │   └── video.mp4 ◄────── Your video here
│   │       │
│   │       └── config.json ◄────────── Terminal settings
│   │
│   ├── analytics_output/
│   │   └── metadata/
│   │       └── banking_*.json ◄────── AI metadata
│   │
│   └── outbox/
│       └── banking/
│           └── TERMINAL01/
│               └── *.txt ◄─────────── Transactions out
```

---

## Keyboard Shortcuts (if available)

- **Ctrl+S** in modal: Save settings
- **Esc**: Close modal
- **Space**: Play/Pause stream
- **R**: Refresh stream grid

---

## Common Scenarios

### Scenario 1: Testing ATM Transactions
```
1. Process ATM video with AI
2. Configure terminal for AI Sync
3. Select ATM video
4. Start stream
5. Watch synchronized ATM transactions
```

### Scenario 2: Multiple Terminals, Same Video
```
1. Process one video with AI
2. Configure TERMINAL01 → Select video
3. Configure TERMINAL02 → Select same video
4. Start both terminals
5. Both replay same transactions
```

### Scenario 3: Switch from Random to AI Sync
```
1. Terminal currently in Random mode
2. Open settings (⚙️)
3. Switch to AI Sync
4. Select processed video
5. Save and restart
6. Now uses AI transactions
```

---

## Troubleshooting Quick Fixes

| Problem | Quick Fix |
|---------|-----------|
| No videos in dropdown | Process videos first in Video Analytics |
| "No metadata found" | Video not processed with AI yet |
| Transactions not syncing | Verify correct video selected in settings |
| Terminal still random | Check config.json has `"transaction_mode": "ai_sync"` |
| Settings won't save | Check browser console for errors |

---

## Pro Tips

### 💡 Tip 1: Name Your Videos Clearly
Bad: `video1.mp4`
Good: `131-Register1-ATM-Transactions.mp4`

### 💡 Tip 2: Process Short Videos First
Start with 1-2 minute videos to test the system before processing long ones.

### 💡 Tip 3: Keep Metadata Organized
The system automatically names metadata files with timestamps, but you can track which video they came from.

### 💡 Tip 4: Check Transaction Count
Before using a video, check how many transactions were detected. 0 transactions means the AI didn't detect any activity.

### 💡 Tip 5: Use Info Card
The info card in the modal shows everything you need to know about the selected video. Review it before saving.

---

## Success Indicators

✅ **You're all set when you see:**
- Video appears in dropdown
- Info card shows transaction count > 0
- Save button enables
- Success message appears
- Terminal card shows "AI Sync" badge
- Transactions start when you play

❌ **Something's wrong if:**
- Dropdown says "No videos found"
- Transaction count is 0
- Error messages appear
- Terminal still in Random mode
- Transactions don't match video

---

## Need Help?

1. **Check logs:** Browser console (F12) shows errors
2. **Verify files:** Make sure video and metadata exist
3. **Re-process:** Try processing the video again
4. **Read guide:** See `AI_SYNC_SIMPLIFIED_WORKFLOW.md`
5. **Check permissions:** Ensure you have edit_automation permission

---

## Summary

```
Process → Configure → Stream
   ↓          ↓         ↓
  AI      Settings    Play
 Video   + Metadata  = Sync
```

**That's it!** 3 steps to synchronized video and transaction playback.
