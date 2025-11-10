# One-Button Start: AI Sync + RTSP Video Feeds

## ✅ **Solution Implemented**

**What We Did:**
Updated the **Multi-Vertical Management** page so the existing "Start" button now starts BOTH:
1. 🎥 **RTSP Video Streams** - All terminal videos
2. 🔄 **AI Sync Transactions** - Transaction generation based on configured mode

---

## 🎯 **How To Use**

### **Step 1: Configure Transaction Mode**
1. Go to **Vertical Config Editor**
2. Click **Transaction Control** tab
3. Choose transaction mode:
   - ☑ **Random Generated Transactions** (default)
   - ☑ **AI Sync Transactions** (uses video metadata cues)
4. Click **Save All Changes**

### **Step 2: Start Everything with One Button**
1. Go to **Multi-Vertical Management** page
2. Find your vertical card (Retail, QSR, Banking, etc.)
3. Click the **"Start Feeds"** button

**That's it!** ✅

---

## 🔍 **What Happens Behind The Scenes**

### **API Call:**
```javascript
POST /api/verticals/{vertical_type}/feeds/start
{
  "sync_mode": "auto"
}
```

### **Backend Logic:**
```
1. Read vertical config
   ↓
2. Check transaction_control.transaction_mode
   ↓
3a. If "ai_sync":
    - Start RTSP video streams
    - Load video metadata
    - Start video sync manager
    - Fire transactions at cue timestamps
    - NO random transactions
   
3b. If "random":
    - Start RTSP video streams
    - Start random transaction generator
    - Fire transactions every X seconds
    - NO video cue synchronization
```

---

## 📊 **Visual Workflow**

```
┌────────────────────────────────────────┐
│  Multi-Vertical Management Page        │
├────────────────────────────────────────┤
│                                        │
│  ┌──────────────────────────┐         │
│  │  🏪 RETAIL                │         │
│  │  FootLocker               │         │
│  │                           │         │
│  │  [ ▶ Start Feeds ]        │  <── Click This!
│  └──────────────────────────┘         │
│                                        │
└────────────────────────────────────────┘
         │
         ↓
┌────────────────────────────────────────┐
│  Backend Checks Config                 │
├────────────────────────────────────────┤
│                                        │
│  transaction_mode: "ai_sync"           │
│  video_file: "retail_demo.mp4"         │
│                                        │
└────────────────────────────────────────┘
         │
         ↓
┌────────────────────────────────────────┐
│  Starts Both:                          │
├────────────────────────────────────────┤
│  ✓ RTSP Stream 1 → rtsp://...         │
│  ✓ RTSP Stream 2 → rtsp://...         │
│  ✓ AI Sync Manager                    │
│    - Loads video metadata              │
│    - Fires transactions at cues        │
│    - No random transactions            │
└────────────────────────────────────────┘
         │
         ↓
┌────────────────────────────────────────┐
│  Success Message                       │
├────────────────────────────────────────┤
│  ✓ RETAIL streams started: 2/2 video  │
│    streams active                      │
└────────────────────────────────────────┘
```

---

## 🎮 **Button States**

### **Before Start:**
```
[ ▶ Start Feeds ]  (Green button)
```

### **During Start:**
```
[ ⏳ Starting... ]  (Disabled, gray)
```

### **After Start:**
```
[ ⏹ Stop ]  (Red button)
```

---

## 🧪 **Testing**

### **Test AI Sync Mode:**
1. Set transaction_mode = "ai_sync" in config
2. Click "Start Feeds"
3. Watch console logs:
   ```
   🚀 Starting AI Sync + RTSP feeds for retail...
   Starting vertical feed for retail with transaction_mode: ai_sync
   AI Sync mode selected - attempting synchronized feed
   Loading video metadata: retail_demo.mp4
   ✓ AI Sync mode active for retail
   Starting cue-based sync loop...
   ```

### **Test Random Mode:**
1. Set transaction_mode = "random" in config
2. Click "Start Feeds"
3. Watch console logs:
   ```
   🚀 Starting AI Sync + RTSP feeds for retail...
   Starting vertical feed for retail with transaction_mode: random
   Random transaction mode active for retail
   Started random feed for retail
   ```

---

## ⚙️ **Configuration Examples**

### **Example 1: AI Sync Mode**
```json
{
  "vertical_type": "retail",
  "transaction_control": {
    "enabled": true,
    "transaction_mode": "ai_sync"
  },
  "automation_settings": {
    "video_file": "retail_checkout.mp4"
  }
}
```

**Behavior:**
- Transactions fire at video cue timestamps (e.g., 5s, 15s, 45s)
- No random transactions
- Perfect video synchronization

### **Example 2: Random Mode**
```json
{
  "vertical_type": "retail",
  "transaction_control": {
    "enabled": true,
    "transaction_mode": "random",
    "frequency": {
      "base_seconds": 60
    }
  }
}
```

**Behavior:**
- Transactions fire every 60 seconds
- Random items from catalog
- No video cue dependency

---

## 🔧 **Troubleshooting**

### **Issue: Button doesn't start anything**
**Check:**
- Transaction Control is enabled in config
- At least one terminal has a video assigned
- Videos exist in the vertical's video directory

### **Issue: Starts but no transactions fire**
**Check:**
- If AI Sync mode: Video metadata file exists with cues
- If Random mode: Frequency settings are configured
- Console logs for error messages

### **Issue: Videos stream but wrong transaction mode**
**Check:**
- Config has correct `transaction_mode` value
- Backend is reading from `transaction_control.transaction_mode`
- Not using old `automation_settings.sync_mode`

---

## 📍 **Where Everything Lives**

### **Frontend:**
- **UI:** `app/templates/pages/multi-vertical-management.html`
- **JavaScript:** `app/static/js/verticals-basic.js`
  - Function: `startVerticalFeeds(verticalType)`
  - API: `POST /api/verticals/{type}/feeds/start`

### **Backend:**
- **Route:** `app/routers/vertical_feeds.py`
  - Endpoint: `/api/verticals/{type}/feeds/start`
- **Manager:** `app/services/vertical_feed_manager.py`
  - Function: `start_vertical_feed()`
  - Checks `transaction_control.transaction_mode`

### **Config:**
- **Location:** `data/verticals/{type}/config.json`
- **Key:** `transaction_control.transaction_mode`
- **Values:** `"random"` or `"ai_sync"`

---

## ✨ **Benefits**

✅ **One Button** - Start everything at once  
✅ **Smart Mode** - Backend decides based on config  
✅ **Clear Feedback** - Loading states and success messages  
✅ **Easy Control** - Same button becomes Stop button  
✅ **No Confusion** - One interface for both modes  

---

## 🚀 **Quick Start Guide**

**For AI Sync Mode:**
1. Analyze videos (AI Video Cue page)
2. Assign videos to vertical (Video Library)
3. Set transaction mode to "AI Sync" (Config Editor)
4. Click "Start Feeds" (Multi-Vertical Management)
5. Watch transactions fire at video cues! 🎯

**For Random Mode:**
1. Set transaction mode to "Random" (Config Editor)
2. Configure frequency (60 seconds, etc.)
3. Click "Start Feeds" (Multi-Vertical Management)
4. Watch random transactions fire! 🎲

---

**Date:** October 29, 2025  
**Status:** ✅ Ready to Use  
**Location:** Multi-Vertical Management → Start Feeds Button
