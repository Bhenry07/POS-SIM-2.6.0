# Project Understanding Confirmation

## ✅ I Understand Your System

### Current State

#### 1. **AI Video Analytics System** (`/analytics` page)
**What it does:**
- Takes recorded MP4 videos from `data/verticals/{vertical}/videos/`
- Runs YOLOv8 person/object detection
- Detects zones (ATMs, teller stations, POS terminals)
- Generates transaction events when people interact with zones
- **Outputs:** JSON metadata files with transaction data

**What's working:**
- ✅ Video scanning and registration
- ✅ AI detection (YOLOv8)
- ✅ Zone creation
- ✅ Transaction event generation
- ✅ JSON metadata export
- ✅ Progress tracking
- ✅ Day/night mode UI

#### 2. **Multi-Vertical Management System** (`/multi-vertical-management` page)
**What it does:**
- Manages multiple business verticals (Banking, Retail, QSR)
- Configures sites and terminals
- Streams video via RTSP (MediaMTX)
- Sends transactions to Searchlight recorders
- **Currently:** Uses RANDOM transaction generation

**Transaction Modes:**
- **Random Generated** (current): Makes up transactions on-the-fly
- **AI Sync** (planned): Will use AI-generated metadata

#### 3. **Searchlight Integration**
**What it needs:**
- RTSP video stream
- Transaction data in `.txt` format
- Example: `TERMINAL01^SITE001^TXN_001^2025-10-30 12:00:00^100.00^WITHDRAWAL`

---

## 🎯 Your Goal

### Problem to Solve
**Current Issue:**
- Multi-Vertical Management generates RANDOM transactions
- Transactions are NOT synchronized with actual video events
- You want REALISTIC transactions that match what's happening in the video

**Desired Solution:**
- Use AI-detected transactions from processed videos
- Send transactions at the EXACT timestamp they occur in video
- Keep video and transactions synchronized

### Use Cases

#### Banking Video Example
**Video:** Person walks to ATM at 12 seconds, makes withdrawal, walks away at 20 seconds

**Current (Random) Behavior:**
- System sends random transaction at 15 seconds: "Deposit $200"
- ❌ Person was actually making a withdrawal
- ❌ Timing doesn't match video

**Desired (AI Sync) Behavior:**
- AI detects person at ATM from 12-20 seconds
- AI generates transaction event at timestamp 12.5 seconds: "Withdrawal $100"
- System sends transaction at EXACTLY 12.5 seconds into video playback
- ✅ Transaction matches what's happening in video
- ✅ Perfect synchronization

---

## 🔧 What Needs to Be Built

### Missing Link: AI Sync Transaction Mode

**New Workflow:**
```
[AI Analytics]
     ↓
Generate JSON metadata with timestamped transactions
     ↓
User selects "AI Sync" mode in Multi-Vertical Management
     ↓
System loads JSON metadata
     ↓
System streams video via RTSP
     ↓
System sends transactions at EXACT timestamps from metadata
     ↓
Searchlight receives synchronized video + transactions
```

### Key Components to Build

1. **Transaction Mode Selector UI**
   - Add radio buttons: ( ) Random ( ) AI Sync
   - Show video selector when AI Sync selected
   - Display metadata info

2. **Metadata Loader Service**
   - Read JSON files from `data/analytics_output/metadata/`
   - Parse transaction events
   - Index by timestamp

3. **Synchronized Transaction Player**
   - Track video playback time
   - Fire transactions at correct millisecond
   - Handle looping
   - Convert JSON to Searchlight .txt format

4. **Integration with Vertical Feed Manager**
   - Detect AI Sync mode
   - Create sync player instead of random generator
   - Route transactions through sync player

---

## ✅ What You DON'T Want to Change

### Keep These Systems Intact

1. **Random Transaction Mode**
   - Still needed for testing
   - Still needed for demos without AI-processed videos
   - Should work exactly as before

2. **AI Video Analytics Processing**
   - Works great as-is
   - Generates good metadata
   - No changes needed

3. **Searchlight .txt Format**
   - Standard format that works
   - Don't break compatibility
   - Keep exact same output format

4. **Existing Multi-Vertical UI**
   - Just ADD AI Sync option
   - Don't break current functionality
   - Maintain March Horizons theme (sidebar layout)

---

## 📊 Data Format Clarification

### AI Analytics Output (JSON)
```json
{
  "video_file": {
    "filename": "banking_video.mp4",
    "duration": 68.90,
    "fps": 10.02
  },
  "transactions": [
    {
      "timestamp": 12.5,  // ← IMPORTANT: Seconds from video start
      "transaction_id": "TXN_001",
      "zone_name": "ATM_01",
      "transaction_data": {
        "amount": 100.00,
        "transactionType": "WITHDRAWAL",
        "items": [...]
      },
      "searchlight_format": "TERMINAL01^SITE001^TXN_001^..."  // ← Already in .txt format!
    }
  ]
}
```

### What System Should Do
1. Load this JSON
2. Start video playback
3. At video time = 12.5 seconds → Send the `searchlight_format` string to recorder
4. At video time = 25.3 seconds → Send next transaction
5. Keep going until video ends
6. Loop if configured

---

## 🎓 Example Scenario

### Setup
1. User has banking video: `atm_demo.mp4` (60 seconds long)
2. User processes it in AI Analytics
3. AI detects 3 transactions:
   - 10.5s: ATM Withdrawal $100
   - 25.8s: ATM Balance Inquiry
   - 42.3s: ATM Deposit $50
4. Metadata saved to: `banking_20251031_metadata.json`

### Using in Multi-Vertical Management

**Step 1:** Configure Terminal
- Vertical: Banking
- Terminal ID: TERMINAL01
- **Transaction Mode: AI Sync** ← NEW!
- Select Video: `atm_demo.mp4`
- Metadata auto-loads from JSON

**Step 2:** Start Terminal
- System starts RTSP stream of video
- Video begins playing
- Sync player tracks video time

**Step 3:** Synchronized Playback
```
Video Time: 0.0s  → No transactions yet
Video Time: 10.5s → 🔥 Send: TERMINAL01^SITE001^TXN_001^2025-10-31 10:00:00^100.00^WITHDRAWAL
Video Time: 25.8s → 🔥 Send: TERMINAL01^SITE001^TXN_002^2025-10-31 10:00:15^0.00^BALANCE_INQUIRY
Video Time: 42.3s → 🔥 Send: TERMINAL01^SITE001^TXN_003^2025-10-31 10:00:32^50.00^DEPOSIT
Video Time: 60.0s → Video ends, loop back to 0.0s (if loop enabled)
```

**Result:**
- Searchlight receives video + perfectly synced transactions
- Transactions match exactly what's happening in video
- Can search in Searchlight for "withdrawal at 10 seconds" and find it!

---

## 🚀 Implementation Plan

### Phase 1: Core Sync Engine
- Build metadata loader
- Build synchronized transaction player
- Test timing accuracy

### Phase 2: UI Integration
- Add AI Sync mode selector to Multi-Vertical Management
- Add video/metadata browser
- Add status displays

### Phase 3: Vertical Feed Integration
- Modify vertical feed manager to support AI Sync
- Route transactions through sync player
- Test with multiple terminals

### Phase 4: Testing & Polish
- Test accuracy (±500ms tolerance)
- Test looping
- Test error handling
- Test with 100GB of videos

---

## ❓ Questions Answered

**Q: Do we generate .txt files directly?**
**A:** No, keep JSON metadata. The sync player converts to .txt when sending.

**Q: Do we modify existing transaction generator?**
**A:** No, keep it for Random mode. Build NEW sync player for AI mode.

**Q: Do we change AI Analytics?**
**A:** No, it's perfect as-is. Just consume its output.

**Q: Can Random and AI Sync run at same time?**
**A:** Yes! Terminal 1 can use Random, Terminal 2 can use AI Sync.

**Q: What if metadata file missing?**
**A:** Show error, don't allow AI Sync mode until video is processed.

**Q: Do we store metadata in database?**
**A:** Already stored! Transaction events are in `transaction_events` table. JSON is just the export format.

---

## ✅ Confirmation Checklist

- [x] I understand your current AI Analytics system
- [x] I understand your current Multi-Vertical Management system  
- [x] I understand the Searchlight .txt format requirement
- [x] I understand you want AI-synchronized transactions
- [x] I understand you want to keep Random mode intact
- [x] I understand the metadata is already being generated
- [x] I understand this bridges two existing systems
- [x] I understand the timing synchronization requirement
- [x] I understand the need for video looping
- [x] I understand the March Horizons theme requirement

---

## 🎯 Ready to Proceed?

**When you say "continue", I will:**

1. ✅ Create `ai_transaction_loader.py` (metadata loader)
2. ✅ Create `ai_sync_transaction_player.py` (sync engine)
3. ✅ Modify `vertical_feed_manager.py` (add AI Sync support)
4. ✅ Update Multi-Vertical Management UI (add mode selector)
5. ✅ Create API endpoints for AI Sync
6. ✅ Test the complete flow

**Estimated Time:** 1 week of focused development

---

**Document Version:** 1.0  
**Date:** October 31, 2025  
**Status:** ✅ Understanding Confirmed - Ready to Build
