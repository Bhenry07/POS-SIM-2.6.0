# Video Metadata - Automatic Detection

## ❓ Question: Do I need to select the metadata for the system to see it?

## ✅ Answer: **NO! It's Automatic**

The system **automatically finds and loads** video metadata based on the video file name. You don't need to manually select or link anything!

---

## 🔍 How It Works

### **Automatic Lookup Process:**

```
1. You assign video to terminal
   Video: "retail_demo.mp4"
   
2. System extracts base name
   Base: "retail_demo"
   
3. System searches for metadata file
   Looking for: "retail_demo.json"
   
4. System checks TWO locations (in order):
   
   Priority 1 (Vertical-Specific):
   ✓ data/verticals/retail/video_metadata/retail_demo.json
   
   Priority 2 (Global):
   ✓ videos/metadata/retail_demo.json
   
5. Metadata found? Load it!
   ✓ Loads cues
   ✓ Loads sync mode
   ✓ Caches for performance
   
6. Metadata NOT found? Use defaults
   ⚠️ Creates default metadata
   ⚠️ Uses "random" sync mode
```

---

## 📁 File Naming Convention

**Rule:** Metadata filename MUST match video filename (without extension)

### ✅ Correct Examples:

```
Video: retail_checkout.mp4
Meta:  retail_checkout.json  ✓

Video: banking_atm_deposit.mp4
Meta:  banking_atm_deposit.json  ✓

Video: 131 - Register 1-131-Upgrade Only TnB-20250905.091928-20250905.092037.mp4
Meta:  131 - Register 1-131-Upgrade Only TnB-20250905.091928-20250905.092037.json  ✓
```

### ❌ Wrong Examples:

```
Video: retail_checkout.mp4
Meta:  retail.json  ❌ (name mismatch)

Video: banking_demo.mp4
Meta:  banking_demo_metadata.json  ❌ (extra suffix)

Video: qsr_drivethrough.mp4
Meta:  qsr.json  ❌ (abbreviated)
```

---

## 📂 Where to Put Metadata Files

### **Option 1: Vertical-Specific (Recommended)**

**Location:**
```
data/verticals/{vertical_type}/video_metadata/{video_name}.json
```

**Examples:**
```
data/verticals/retail/video_metadata/retail_demo.json
data/verticals/banking/video_metadata/atm_demo.json
data/verticals/qsr/video_metadata/drivethrough.json
```

**Benefits:**
- ✅ Organized by vertical
- ✅ Different cues per vertical for same video
- ✅ Easy to manage
- ✅ First priority in search

### **Option 2: Global (Fallback)**

**Location:**
```
videos/metadata/{video_name}.json
```

**Example:**
```
videos/metadata/generic_retail.json
```

**Benefits:**
- ✅ Shared across verticals
- ✅ One metadata for reused videos
- ✅ Fallback if vertical-specific not found

---

## 🎯 Typical Workflow

### **Step 1: Analyze Video**
1. Go to **AI Video Cue Analysis** page
2. Upload video: `retail_checkout.mp4`
3. AI analyzes and creates: `retail_checkout.json`
4. File saved to: `data/verticals/retail/video_metadata/retail_checkout.json`

### **Step 2: Assign Video to Terminal**
1. Go to **Video Library** or **Vertical Config Editor**
2. Assign `retail_checkout.mp4` to terminal
3. System notes the video filename

### **Step 3: Enable AI Sync Mode**
1. Go to **Vertical Config Editor** → **Transaction Control**
2. Check ☑ **AI Sync Transactions**
3. Save config

### **Step 4: Start Feeds**
1. Go to **Multi-Vertical Management**
2. Click **"Start Feeds"**
3. **System automatically:**
   - Finds `retail_checkout.mp4` is assigned
   - Extracts name: `retail_checkout`
   - Looks for: `retail_checkout.json`
   - Finds it in: `data/verticals/retail/video_metadata/`
   - Loads cues and starts AI Sync! ✨

**No manual selection needed!** 🎉

---

## 🔍 Verification

### **Check if metadata exists:**

**PowerShell:**
```powershell
# Check retail metadata
Get-ChildItem "data/verticals/retail/video_metadata" -Filter "*.json"

# Check specific file
Test-Path "data/verticals/retail/video_metadata/retail_checkout.json"
```

**Result:**
```
True  = Metadata exists, AI Sync will work ✓
False = No metadata, will use defaults (random mode) ⚠️
```

### **View metadata content:**

```powershell
Get-Content "data/verticals/retail/video_metadata/retail_checkout.json" | ConvertFrom-Json
```

---

## 📊 What Happens in Each Scenario

### **Scenario 1: Metadata EXISTS**
```
Video: retail_checkout.mp4
Meta:  retail_checkout.json ✓

Console Logs:
✓ Loaded video metadata for retail_checkout.mp4: 5 cues, cues mode
✓ AI Sync mode active for retail
✓ Starting cue-based sync loop
✓ Cue transaction at 15.5s: purchase, Cash
```

**Result:** Transactions fire at cue timestamps! 🎯

### **Scenario 2: Metadata MISSING**
```
Video: retail_checkout.mp4
Meta:  retail_checkout.json ❌ (not found)

Console Logs:
⚠️ No metadata found for retail_checkout.mp4, using defaults
⚠️ Video does not support synchronization (no cues)
❌ AI Sync mode failed: No cues available
```

**Result:** Feed doesn't start OR falls back to random mode ⚠️

### **Scenario 3: Metadata EXISTS but wrong sync_mode**
```
Video: retail_checkout.mp4
Meta:  retail_checkout.json ✓
      sync_mode: "random"  ❌

Console Logs:
✓ Loaded video metadata for retail_checkout.mp4: 0 cues, random mode
⚠️ Video does not support synchronization (no cues)
❌ AI Sync mode failed
```

**Result:** AI Sync doesn't work because metadata says "random" ⚠️

---

## 🛠️ Troubleshooting

### **Problem: AI Sync not working**

**Check 1: Does metadata file exist?**
```powershell
Test-Path "data/verticals/retail/video_metadata/your_video_name.json"
```
- ❌ False → Create metadata with AI Video Cue Analysis
- ✓ True → Continue to Check 2

**Check 2: Does filename match video?**
```
Video: retail_demo.mp4
Meta:  retail_demo.json  ✓ (matches)
```
- ❌ Mismatch → Rename metadata file
- ✓ Matches → Continue to Check 3

**Check 3: Does metadata have cues?**
```powershell
$meta = Get-Content "data/verticals/retail/video_metadata/retail_demo.json" | ConvertFrom-Json
$meta.transaction_cues.Count
```
- 0 cues → Re-analyze video
- 1+ cues → Continue to Check 4

**Check 4: Is sync_mode correct?**
```powershell
$meta.sync_mode
```
- "random" → Change to "cues" or "hybrid"
- "cues" ✓ → Should work!

---

## 📋 Quick Reference

| Component | File Location | Purpose |
|-----------|--------------|---------|
| Video File | `data/verticals/{type}/videos/{name}.mp4` | Actual video |
| Metadata | `data/verticals/{type}/video_metadata/{name}.json` | Transaction cues |
| Config | `data/verticals/{type}/config.json` | Transaction mode setting |

**Key Rule:** Metadata filename = Video filename (minus extension)

---

## ✨ Summary

### **Do you need to select metadata?**
**NO!** ❌

### **What do you need to do?**
1. ✅ Create metadata (AI Video Cue Analysis)
2. ✅ Name it correctly (match video filename)
3. ✅ Put it in right folder (video_metadata/)
4. ✅ Enable AI Sync mode (Config Editor)

### **What happens automatically?**
1. ✅ System finds metadata by video name
2. ✅ Loads cues and settings
3. ✅ Fires transactions at cue times
4. ✅ Loops perfectly with video

**It just works!** 🎉✨

---

**Date:** October 29, 2025  
**Status:** Automatic Detection Active  
**Manual Selection:** Not Required ✓
