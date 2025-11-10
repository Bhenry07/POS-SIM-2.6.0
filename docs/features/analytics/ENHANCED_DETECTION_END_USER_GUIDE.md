# 🎯 Enhanced Transaction Detection - Complete End User Guide

## What You'll Experience: The Complete User Journey

As an end user, here's exactly what the process looks like to set up enhanced transaction detection for your videos.

---

## 🚀 **Method 1: Web Interface (Recommended for Beginners)**

### **Step 1: Access the Enhanced Analysis Page**

1. **Start your POS system**: Run `./start_all.ps1` or start the FastAPI server
2. **Open your browser**: Navigate to `http://localhost:8000`
3. **Use the sidebar**: Click on "Enhanced Transaction Analysis" in the left navigation

### **Step 2: System Status Check**

- The page automatically checks if the AI system is ready
- You'll see one of these status indicators:
  - 🟢 **Green**: "Enhanced analysis system ready" - Everything working perfectly
  - 🟡 **Yellow**: "Limited functionality" - Basic features available, some AI features disabled
  - 🔴 **Red**: "System error" - Contact support

### **Step 3: Choose Your Analysis Type**

#### **🎬 Single Video Analysis (Most Common)**

**Perfect for testing or analyzing individual videos**

1. **Click the "Single Video" tab**
2. **Fill in the form**:

   - **Video File Path**: Full path to your video file
     ```
     Example: C:\Videos\store-camera-2025-11-04.mp4
     ```
   - **Vertical Type**: Choose your business type
     - 🏦 **Banking**: ATM and teller transactions
     - 🍔 **QSR**: Fast food counter and drive-thru
     - 🛒 **Retail**: Checkout and customer service
   - **Max Duration**: Leave empty for full video, or set seconds to analyze

3. **Click "Start Analysis"**
4. **Watch the progress**: Real-time progress bar shows analysis status
5. **Review Results**: Transaction events appear with timestamps and confidence scores

#### **📁 Batch Directory Analysis (For Your 150GB Library)**

**Perfect for processing your entire video collection**

1. **Click the "Batch Directory" tab**
2. **Set up batch processing**:

   - **Directory Path**: Folder containing all your videos
     ```
     Example: C:\VideoLibrary\
     ```
   - **Vertical Type**: Choose the business type for all videos
   - **Max Duration per Video**: Optional time limit per video

3. **Click "Start Batch Analysis"**
4. **Monitor Progress**: Check logs for real-time progress across all videos
5. **Background Processing**: System processes videos continuously

#### **⚙️ Custom Zones (Advanced Users)**

**For specific camera angles or custom detection areas**

1. **Click the "Custom Zones" tab**
2. **Define Detection Zones**:

   - **Zone ID**: Unique identifier (e.g., "counter_1")
   - **Zone Name**: Descriptive name (e.g., "Main Counter")
   - **Zone Type**: ATM, Teller, POS, Counter, Queue
   - **Coordinates**: X1, Y1, X2, Y2 (0.0 to 1.0 normalized)
     ```
     Example Counter Zone: 0.3, 0.4, 0.7, 0.8
     (30% from left, 40% from top, 70% from left, 80% from top)
     ```

3. **Add Multiple Zones**: Click "Add Zone" for additional detection areas
4. **Start Custom Analysis**: System uses your specific zones

### **Step 4: Understanding Results**

```
✅ Transaction Detected!
Time: 14:32:15
Zone: counter_1 (Main Counter)
Type: counter
Dwell Time: 25.4s
Confidence: 0.87 (87%)
```

**What This Means**:

- A person spent 25.4 seconds at the main counter
- This exceeded the minimum threshold (10s for QSR)
- System is 87% confident this was a real transaction
- Transaction occurred at 14:32:15 in the video

---

## 🖥️ **Method 2: Command Line Interface (For Power Users)**

### **Step 1: Open Terminal**

```powershell
# Navigate to your POS system directory
cd "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live"
```

### **Step 2: Single Video Analysis**

```powershell
python enhanced_analysis_cli.py single `
  --video-path "C:\Videos\store-camera-2025-11-04.mp4" `
  --vertical-type qsr `
  --max-duration 300
```

**What This Does**:

- Analyzes one video file
- Uses QSR (fast food) detection zones
- Limits analysis to first 5 minutes (300 seconds)

### **Step 3: Batch Processing Your 150GB Library**

```powershell
python enhanced_analysis_cli.py batch `
  --directory-path "C:\VideoLibrary\" `
  --vertical-type qsr `
  --max-duration 600
```

**What This Does**:

- Processes ALL videos in the directory
- Uses QSR zones for all videos
- Analyzes up to 10 minutes per video
- Runs in background, logs progress

### **Step 4: Create Custom Zone Configuration**

```powershell
python enhanced_analysis_cli.py create-zones qsr zones_config.json
```

**This Creates**:

- A JSON file with default QSR zones
- Customizable zone definitions
- Ready-to-use configuration file

---

## 📋 **Method 3: Quick Test Script (Simplest)**

### **Step 1: Use the Debug Script**

```powershell
# Copy your video to the videos folder
copy "C:\YourVideo.mp4" "videos\"

# Edit the script to use your video name
notepad debug_proper_zones.py

# Run the test
python debug_proper_zones.py
```

### **Step 2: Review Console Output**

```
Testing enhanced detection with proper QSR zones on: YourVideo.mp4
Video info: 1920x1080, 30.0 fps, 1800 frames

Created 2 QSR zones:
  counter_1: Order Counter - bbox: (0.3, 0.4, 0.7, 0.8)
  drive_thru_1: Drive-Through Window - bbox: (0.7, 0.2, 1.0, 0.6)

Processing 1800 frames (60.0s)...
[Progress updates...]

Final tracking results:
Person 1: 145 detections, 15.2s duration
  Zone counter_1: 12.3s dwell time ✓ (Transaction!)
Person 2: 89 detections, 8.7s duration
  Zone drive_thru_1: 6.2s dwell time (Below threshold)

Transaction events generated: 1
```

---

## 🎛️ **Customizing for Your Business**

### **Banking Setup**

```json
{
  "atm_1": {
    "name": "ATM Terminal",
    "bbox": [0.6, 0.3, 0.9, 0.8],
    "min_time": 15.0,
    "max_time": 120.0
  },
  "teller_1": {
    "name": "Teller Window",
    "bbox": [0.1, 0.4, 0.5, 0.9],
    "min_time": 20.0,
    "max_time": 300.0
  }
}
```

### **QSR (Fast Food) Setup**

```json
{
  "counter_1": {
    "name": "Order Counter",
    "bbox": [0.3, 0.4, 0.7, 0.8],
    "min_time": 10.0,
    "max_time": 120.0
  },
  "drive_thru_1": {
    "name": "Drive-Through",
    "bbox": [0.7, 0.2, 1.0, 0.6],
    "min_time": 8.0,
    "max_time": 60.0
  }
}
```

### **Retail Setup**

```json
{
  "checkout_1": {
    "name": "Checkout Lane 1",
    "bbox": [0.2, 0.5, 0.6, 0.9],
    "min_time": 5.0,
    "max_time": 180.0
  },
  "service_desk": {
    "name": "Customer Service",
    "bbox": [0.1, 0.2, 0.4, 0.6],
    "min_time": 30.0,
    "max_time": 600.0
  }
}
```

---

## 🔧 **Troubleshooting Common Issues**

### **"No transactions detected"**

**Possible Solutions**:

1. **Check zone positioning**: Zones might be in wrong area of video
2. **Adjust time thresholds**: Lower minimum interaction time
3. **Verify video quality**: Ensure people are clearly visible
4. **Test with debug script**: Use `debug_proper_zones.py` for detailed output

### **"YOLO model not available"**

**What This Means**: Person detection is limited
**Solutions**:

1. **Check internet connection**: YOLO downloads on first use
2. **Install dependencies**: Run `pip install ultralytics`
3. **Use CPU mode**: System falls back to basic detection

### **"File not found errors"**

**Solutions**:

1. **Use full file paths**: `C:\Videos\file.mp4` not `Videos\file.mp4`
2. **Check file extensions**: Ensure `.mp4`, `.avi`, `.mov` format
3. **Verify permissions**: Ensure read access to video files

---

## 📊 **What Success Looks Like**

### **Perfect Detection**

```
✅ Analysis Complete!
Video: store-camera-morning-rush.mp4 (15 minutes)
Persons Detected: 47 people tracked
Zone Interactions: 23 qualifying interactions
Transactions Generated: 23 transactions
Confidence: 0.85 average (85%)
Processing Time: 3 minutes 12 seconds
```

### **Typical Output for Your 150GB Library**

```
📁 Batch Analysis Results:
Total Videos: 2,847 files
Successfully Processed: 2,809 videos (98.7%)
Total Transactions: 15,632 events detected
Average Confidence: 0.82 (82%)
Processing Time: 12 hours 34 minutes
Failed Videos: 38 (corrupted/unsupported format)
```

---

## 🎯 **Your Complete Setup Checklist**

### **Before You Start**

- [ ] POS system running (`./start_all.ps1`)
- [ ] Video files accessible and readable
- [ ] Know your business vertical (Banking/QSR/Retail)
- [ ] Internet connection for YOLO model download

### **For Single Video Testing**

- [ ] Copy one test video to accessible location
- [ ] Note full file path
- [ ] Access web interface at `http://localhost:8000`
- [ ] Navigate to "Enhanced Transaction Analysis"
- [ ] Fill form and click "Start Analysis"

### **For 150GB Batch Processing**

- [ ] Organize videos in single directory
- [ ] Choose appropriate vertical type
- [ ] Set reasonable max duration per video
- [ ] Start batch analysis via web or CLI
- [ ] Monitor progress in logs

### **Success Verification**

- [ ] Check transaction events are generated
- [ ] Verify timestamps make sense
- [ ] Review confidence scores (>0.7 is good)
- [ ] Spot-check results against actual video content

---

## 🏆 **End Result**

After setup, your system will:

1. **Automatically detect** when people make transactions
2. **Mark precise timestamps** in your videos
3. **Generate transaction events** for your Multi-vertical management page
4. **Replace unreliable motion detection** with intelligent AI analysis
5. **Process your entire 150GB library** unattended

**You get**: Smart, accurate transaction detection that works across Banking, QSR, and Retail environments, ready to handle your massive video collection! 🚀
