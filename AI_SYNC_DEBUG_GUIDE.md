# AI Sync Transaction Debugging Guide

## 🔧 Troubleshooting: Transactions Not Firing at Cue Timestamps

### **What We Added:**
Enhanced logging in `video_sync_manager.py` to track:
- Metadata loading
- Cue detection
- Video position tracking
- Transaction triggering

---

## 📊 **Console Log Checklist**

When you start feeds, you should see these logs **in order**:

### ✅ **Step 1: Transaction Mode Detection**
```
Starting vertical feed for retail with transaction_mode: ai_sync
AI Sync mode selected - attempting synchronized feed
```
**If missing:** Config doesn't have `transaction_mode = "ai_sync"`

---

### ✅ **Step 2: Metadata Loading**
```
🔍 Looking for metadata: retail_demo.json
   Checking: H:\...\data\verticals\retail\video_metadata\retail_demo.json
✓ Found metadata file: ...
   Metadata contents: sync_mode=cues, cues=3
   - Cue at 5.2s: Customer checkout begins
   - Cue at 15.5s: Payment processed
   - Cue at 45.0s: Transaction complete
✅ Loaded video metadata for retail_demo.mp4: 3 cues, cues mode
```
**If missing:** Metadata file doesn't exist or wrong filename

---

### ✅ **Step 3: Sync Loop Start**
```
🎯 Starting cue-based sync loop for rtsp://127.0.0.1:8554/retail/fl001_reg1
```
**If missing:** Video sync manager didn't start

---

### ✅ **Step 4: Position Tracking (repeating every 0.1s)**
```
Video position: 5.18s, Cue index: 0/3
Next cue at 5.2s (current: 5.18s)
Video position: 5.25s, Cue index: 0/3
🔔 Cue triggered at 5.25s: Customer checkout begins
```
**If missing:** Loop not running or position tracking broken

---

### ✅ **Step 5: Transaction Sent**
```
💳 Sending cue transaction at 5.2s: purchase - Customer checkout begins
   Target terminals: ['FL001_Register1'], Vertical: retail
   Calling send_random_transaction for terminals: ['FL001_Register1']
✅ Cue transaction sent successfully: Customer checkout begins at 5.2s
Advanced to cue 1
```
**If missing:** Transaction sending failed

---

### ✅ **Step 6: Loop Reset**
```
🔄 All cues processed, waiting 14.5s for video loop
🔁 Reset cue index for next video loop
```
**If missing:** Loop won't restart after all cues processed

---

## 🧪 **Quick Test**

### **Test 1: Check Metadata Exists**
```powershell
cd "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Copy"

# List all metadata files
Get-ChildItem "data\verticals\retail\video_metadata" -Filter "*.json"

# Check specific file
$videoName = "131 - Register 1-131-Upgrade Only TnB-20250905.091928-20250905.092037"
Test-Path "data\verticals\retail\video_metadata\$videoName.json"
```

### **Test 2: View Metadata Content**
```powershell
$videoName = "131 - Register 1-131-Upgrade Only TnB-20250905.091928-20250905.092037"
$meta = Get-Content "data\verticals\retail\video_metadata\$videoName.json" | ConvertFrom-Json

Write-Host "Sync Mode: $($meta.sync_mode)"
Write-Host "Duration: $($meta.duration) seconds"
Write-Host "Number of Cues: $($meta.transaction_cues.Count)"

foreach ($cue in $meta.transaction_cues) {
    Write-Host "  - Cue at $($cue.timestamp)s: $($cue.description)"
}
```

### **Test 3: Check Config Has AI Sync Enabled**
```powershell
$config = Get-Content "data\verticals\retail\config.json" | ConvertFrom-Json
Write-Host "Transaction Mode: $($config.transaction_control.transaction_mode)"
Write-Host "Transaction Control Enabled: $($config.transaction_control.enabled)"
```

---

## 🔍 **Common Issues & Fixes**

### **Issue 1: No metadata logs appear**

**Problem:** Metadata file doesn't exist or wrong name

**Check:**
```powershell
# Get video filename from config
$config = Get-Content "data\verticals\retail\config.json" | ConvertFrom-Json
$videoFile = $config.automation_settings.video_file
Write-Host "Config says video is: $videoFile"

# Check if metadata exists for that video
$baseName = [System.IO.Path]::GetFileNameWithoutExtension($videoFile)
Write-Host "Looking for: $baseName.json"
Test-Path "data\verticals\retail\video_metadata\$baseName.json"
```

**Fix:** Create metadata or fix filename mismatch

---

### **Issue 2: "sync_mode=random" instead of "cues"**

**Problem:** Metadata has wrong sync_mode

**Check:**
```powershell
$meta = Get-Content "data\verticals\retail\video_metadata\your_video.json" | ConvertFrom-Json
$meta.sync_mode  # Should be "cues" not "random"
```

**Fix:** Edit metadata JSON file, change `"sync_mode": "random"` to `"sync_mode": "cues"`

---

### **Issue 3: Cue loop starts but no transactions fire**

**Problem:** Cues exist but timestamps might be wrong

**Check console for:**
```
Video position: 65.2s, Cue index: 0/3
Next cue at 5.2s (current: 65.2s)
```

**This means:** Video is at 65 seconds, but first cue is at 5s, so it already passed!

**Why:** Video position uses modulo (looping), but cue index wasn't reset

**Fix:** Should see these logs:
```
🔄 All cues processed, waiting X.Xs for video loop
🔁 Reset cue index for next video loop
```

If not seeing reset logs, the loop isn't working correctly.

---

### **Issue 4: Transaction sends but nothing appears**

**Problem:** Transaction destination not configured

**Check:**
```powershell
$config = Get-Content "data\verticals\retail\config.json" | ConvertFrom-Json
Write-Host "Dest Host: $($config.transaction_control.destination.host)"
Write-Host "Dest Port: $($config.transaction_control.destination.port)"
Write-Host "Protocol: $($config.transaction_control.destination.protocol)"
```

**Fix:** Configure transaction destination in Vertical Config Editor

---

## 🎯 **Step-by-Step Verification**

### **Step 1: Verify Metadata File**
```powershell
# Set your video name
$videoName = "your_video_name_without_extension"

# Check exists
if (Test-Path "data\verticals\retail\video_metadata\$videoName.json") {
    Write-Host "✓ Metadata exists" -ForegroundColor Green
    
    # Load and check
    $meta = Get-Content "data\verticals\retail\video_metadata\$videoName.json" | ConvertFrom-Json
    
    if ($meta.sync_mode -eq "cues") {
        Write-Host "✓ Sync mode is 'cues'" -ForegroundColor Green
    } else {
        Write-Host "✗ Sync mode is '$($meta.sync_mode)' (should be 'cues')" -ForegroundColor Red
    }
    
    if ($meta.transaction_cues.Count -gt 0) {
        Write-Host "✓ Has $($meta.transaction_cues.Count) cues" -ForegroundColor Green
    } else {
        Write-Host "✗ No cues found!" -ForegroundColor Red
    }
} else {
    Write-Host "✗ Metadata file not found!" -ForegroundColor Red
}
```

### **Step 2: Verify Config**
```powershell
$config = Get-Content "data\verticals\retail\config.json" | ConvertFrom-Json

if ($config.transaction_control.transaction_mode -eq "ai_sync") {
    Write-Host "✓ AI Sync mode enabled" -ForegroundColor Green
} else {
    Write-Host "✗ Transaction mode is '$($config.transaction_control.transaction_mode)'" -ForegroundColor Red
}

if ($config.transaction_control.enabled) {
    Write-Host "✓ Transaction control enabled" -ForegroundColor Green
} else {
    Write-Host "✗ Transaction control disabled!" -ForegroundColor Red
}
```

### **Step 3: Start Feeds & Watch Console**
1. Go to Multi-Vertical Management
2. Click "Start Feeds"
3. Watch console for the log sequence above
4. Note any missing steps

---

## 📝 **What to Report**

If transactions still don't fire, copy these logs:

1. **Startup logs:**
```
Starting vertical feed for retail with transaction_mode: ?
```

2. **Metadata logs:**
```
🔍 Looking for metadata: ?
✓ Found metadata file: ?
   Metadata contents: sync_mode=?, cues=?
```

3. **Loop logs:**
```
🎯 Starting cue-based sync loop for ?
Video position: ?s, Cue index: ?/?
```

4. **Any error logs:**
```
❌ Error: ?
```

---

## 🚀 **Expected Normal Flow**

**Time: 0.0s**
```
🚀 Starting AI Sync + RTSP feeds for retail...
Starting vertical feed for retail with transaction_mode: ai_sync
🔍 Looking for metadata: retail_demo.json
✓ Found metadata file...
✅ Loaded video metadata: 3 cues, cues mode
🎯 Starting cue-based sync loop...
```

**Time: 5.2s**
```
Video position: 5.18s, Cue index: 0/3
🔔 Cue triggered at 5.25s: Customer checkout begins
💳 Sending cue transaction...
✅ Cue transaction sent successfully
Advanced to cue 1
```

**Time: 15.5s**
```
🔔 Cue triggered at 15.52s: Payment processed
💳 Sending cue transaction...
✅ Cue transaction sent successfully
Advanced to cue 2
```

**Time: 45.0s**
```
🔔 Cue triggered at 45.05s: Transaction complete
💳 Sending cue transaction...
✅ Cue transaction sent successfully
Advanced to cue 3
```

**Time: 60.0s (video loops)**
```
🔄 All cues processed, waiting 14.5s for video loop
🔁 Reset cue index for next video loop
```

**Time: 65.2s (back to first cue)**
```
Video position: 5.2s, Cue index: 0/3
🔔 Cue triggered...
```

---

**Status:** Enhanced Logging Added  
**Date:** October 29, 2025  
**Next:** Start feeds and watch console logs
