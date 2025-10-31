# AI Sync Transaction Mode Testing Guide

## Prerequisites
1. Video files with metadata in `data/verticals/{vertical_type}/video_metadata/`
2. Vertical configured with videos assigned to terminals
3. Transaction Control enabled in vertical config

---

## Test Plan

### Test 1: Verify UI Checkbox Behavior
**Location:** Vertical Config Editor → Transaction Control Tab

**Steps:**
1. Open vertical config editor for retail
2. Enable Transaction Control
3. Check "Random Generated Transactions" - AI Sync should uncheck ✓
4. Check "AI Sync Transactions" - Random should uncheck ✓
5. Save configuration
6. Reload page - selection should persist ✓

**Expected Result:**
- Only one checkbox can be selected at a time
- Config saves with `transaction_control.transaction_mode = "ai_sync"` or `"random"`

---

### Test 2: Random Mode (Default)
**Config:**
```json
{
  "transaction_control": {
    "enabled": true,
    "transaction_mode": "random",
    "frequency": {
      "base_seconds": 60
    }
  }
}
```

**Steps:**
1. Select "Random Generated Transactions" in config editor
2. Save config
3. Start vertical feed from Multi-Vertical Management
4. Watch console logs

**Expected Behavior:**
```
Starting vertical feed for retail with transaction_mode: random
Random transaction mode active for retail
Started random feed for retail
Sending random transaction to terminal: FL001_Register1
```

**Expected Transactions:**
- Fire every 60 seconds (or configured frequency)
- Random items from catalog
- Continue until manually stopped
- NO video cue synchronization

---

### Test 3: AI Sync Mode
**Config:**
```json
{
  "transaction_control": {
    "enabled": true,
    "transaction_mode": "ai_sync"
  },
  "automation_settings": {
    "video_file": "131 - Register 1-131-Upgrade Only TnB-20250905.091928-20250905.092037.mp4"
  }
}
```

**Steps:**
1. Ensure video has metadata file with cues
2. Select "AI Sync Transactions" in config editor
3. Save config
4. Start vertical feed
5. Watch console logs

**Expected Behavior:**
```
Starting vertical feed for retail with transaction_mode: ai_sync
AI Sync mode selected - attempting synchronized feed
Loading video metadata: 131 - Register 1-131-Upgrade Only TnB-20250905.091928-20250905.092037.mp4
Found metadata with sync_mode: cues
Starting synchronized feed for rtsp://127.0.0.1:8554/retail/fl001_reg1
✓ AI Sync mode active for retail
🎯 Video sync mode: CUES ONLY - Random transactions DISABLED
```

**Expected Transactions:**
- Fire at cue timestamps (e.g., 0.099 seconds, 15.5 seconds, etc.)
- Based on video metadata
- Loop with video
- NO random background transactions

---

### Test 4: AI Sync Failure Handling
**Scenario:** AI Sync selected but no metadata

**Steps:**
1. Select "AI Sync Transactions"
2. Remove or rename video metadata file
3. Start vertical feed

**Expected Behavior:**
```
AI Sync mode selected - attempting synchronized feed
No metadata found for video: test_video.mp4
AI Sync mode failed: Video does not support synchronization (no cues)
```

**Expected Result:**
- Feed does NOT start
- Error message returned
- Does NOT fall back to random mode

---

### Test 5: Verify No Conflict
**Test:** Ensure random transactions don't fire when AI Sync is active

**Steps:**
1. Enable AI Sync mode
2. Start vertical feed with video that has 3 cues
3. Monitor for 5 minutes
4. Count transactions

**Expected Result:**
- Only 3 transactions per video loop (from cues)
- NO additional random transactions
- If video is 60 seconds, should loop every minute with same 3 transactions

---

## Console Log Indicators

### Random Mode Active
```
✅ Starting vertical feed for retail with transaction_mode: random
✅ Random transaction mode active for retail
✅ Started random feed for retail
✅ Sending random transaction...
```

### AI Sync Mode Active
```
✅ Starting vertical feed for retail with transaction_mode: ai_sync
✅ AI Sync mode selected - attempting synchronized feed
✅ Loading video metadata: [filename]
✅ Starting synchronized feed...
✅ ✓ AI Sync mode active for retail
✅ Starting cue-based sync loop for rtsp://...
✅ Cue transaction at 15.5s: purchase, Cash
```

### AI Sync Failure
```
❌ AI Sync mode selected - attempting synchronized feed
❌ AI Sync mode failed: No video file configured
❌ Video does not support synchronization (no cues)
```

---

## Troubleshooting

### Issue: Both modes seem active
**Check:**
- Config has `transaction_mode` set correctly
- Backend is reading `transaction_control.transaction_mode` not `automation_settings.sync_mode`
- No old code falling back to random mode

### Issue: AI Sync not firing transactions
**Check:**
- Video metadata file exists in `data/verticals/{type}/video_metadata/`
- Metadata has `sync_mode: "cues"`
- Metadata has `transaction_cues` array with entries
- Video is actually streaming (check RTSP)
- Cue timestamps are within video duration

### Issue: Transactions fire but not at cue times
**Check:**
- Video sync manager is active (check logs)
- Cue timestamps are correct (in seconds)
- Video position tracking is working
- No VM throttling blocking transactions

---

## Quick Verification Commands

### Check Config
```python
import json
with open('data/verticals/retail/config.json') as f:
    config = json.load(f)
    mode = config.get('transaction_control', {}).get('transaction_mode', 'not set')
    print(f"Transaction Mode: {mode}")
```

### Check Metadata
```python
import json
with open('data/verticals/retail/video_metadata/test.json') as f:
    meta = json.load(f)
    print(f"Sync Mode: {meta['sync_mode']}")
    print(f"Cues: {len(meta['transaction_cues'])}")
    for cue in meta['transaction_cues']:
        print(f"  - {cue['timestamp']}s: {cue['transaction_type']}")
```

---

## Success Criteria

✅ **UI Working:**
- Checkboxes are mutually exclusive
- Selection persists after save
- Clean, simple design

✅ **Random Mode Working:**
- Transactions fire at regular intervals
- Uses frequency settings
- No video cue dependency

✅ **AI Sync Mode Working:**
- Transactions fire at cue timestamps
- NO random transactions
- Loops with video
- Uses items from catalog

✅ **Integration Working:**
- Backend respects `transaction_mode` setting
- Proper error handling
- Clear console logging

---

## Next Steps After Testing

1. If random mode works ✓ but AI Sync doesn't → Check backend integration
2. If both work ✓ → Add to user documentation
3. If AI Sync works ✓ → Add video assignment indicator in UI
4. If issues found → Fix and retest

---

**Date:** October 29, 2025  
**Tester:** [Your Name]  
**Status:** Ready for Testing 🧪
