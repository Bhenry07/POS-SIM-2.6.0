# 🎯 Project Understanding & Analytics Workflow

## Project Overview

**POS-Sim-UI** is a Multi-Vertical Point of Sale Simulation Platform designed for March Networks Searchlight and Searchlight Cloud testing. The system:

- Simulates realistic POS environments across **Banking**, **QSR**, and **Retail** verticals
- Streams RTSP video via MediaMTX
- Generates transaction data synchronized with video
- Provides comprehensive testing and training capabilities for security systems

---

## 🆕 NEW: AI Video Analytics Feature

### Purpose
Generate **realistic transaction metadata** from recorded video footage using AI detection to automatically identify when transactions occur at ATMs, teller stations, and POS terminals.

### Key Capabilities
1. **Person Detection** - YOLOv8-based AI detection of people in video
2. **Object Detection** - Detect specific objects (ATMs, teller stations, products)
3. **Zone-Based Transaction Detection** - Define zones where transactions occur
4. **Automatic Transaction Generation** - Create realistic transaction data based on AI detections
5. **Batch Processing** - Process large video collections (100GB+)
6. **Searchlight-Compatible Export** - Generate .txt metadata files that work with existing Multi-Vertical Management system

---

## 📋 Current Workflow (Post-Processing)

### What You Have NOW:

After a video completes AI processing:

#### ✅ **Database Records Created:**
1. **VideoFile** - Video registration with status tracking
2. **Detections** - All AI-detected persons/objects with:
   - Frame number
   - Bounding box coordinates
   - Confidence scores
   - Detection type (person, object)
   - Class labels
3. **DetectionZones** - Defined areas in video where transactions occur
4. **TransactionEvents** - Generated transaction events linked to:
   - Video timestamp
   - Detection zone
   - Person detections that triggered it
   - Transaction type and amount

#### ✅ **Processing Results:**
- Total detections count
- Total transactions generated
- Processing statistics (FPS, duration, etc.)

---

## 🎯 NEXT STEPS: Complete Workflow

### What's MISSING to match your requirements:

#### 1. **Transaction Metadata Export** ❌ NOT YET IMPLEMENTED
   - Export transaction events to `.txt` format
   - Match existing Searchlight transaction format
   - Store in `data/verticals/{vertical}/video_metadata/`
   - File naming: `{video_name}_transactions.txt`

#### 2. **Video Player Integration** ❌ NOT YET IMPLEMENTED
   - View processed videos with transaction overlay
   - Display AI detections visually
   - Show zones overlaid on video
   - Synchronize transaction data with video timeline

#### 3. **Multi-Vertical Management Integration** ❌ NOT YET IMPLEMENTED
   - Use generated transaction files with existing RTSP streaming
   - Transmit transaction data to March Networks recorder
   - Synchronize with video streams

#### 4. **Retail Object Detection** ⚠️ PARTIALLY IMPLEMENTED
   - Currently detects generic objects
   - NEEDS: Specific product recognition (milk gallon, Red Bull, etc.)
   - NEEDS: Custom training or model selection for retail items

---

## 🔄 Proposed Complete Workflow

### Phase 1: Video Processing (✅ IMPLEMENTED)
```
1. User selects video from vertical directory
2. User clicks "Process with AI"
3. System performs:
   - Person detection across all frames
   - Zone creation (auto or manual)
   - Transaction event detection
   - Save detections to database
```

### Phase 2: Transaction Export (🔨 NEEDS IMPLEMENTATION)
```
1. System exports transaction events to .txt file:
   Format: Searchlight-compatible transaction format
   Location: data/verticals/{vertical}/video_metadata/{video_name}_transactions.txt
   
2. File contains:
   - Timestamp (relative to video start)
   - Terminal ID
   - Transaction type
   - Items (with UPC/SKU codes)
   - Amounts
   - Payment method
```

### Phase 3: Review & Edit (🔨 NEEDS IMPLEMENTATION)
```
1. User opens Video Timeline Player
2. Views video with:
   - AI detection overlays
   - Zone boundaries
   - Transaction markers on timeline
3. Can edit/adjust:
   - Zone boundaries
   - Transaction timing
   - Transaction items/amounts
4. Re-export updated metadata
```

### Phase 4: Use in Multi-Vertical System (✅ EXISTING SYSTEM)
```
1. Video + metadata ready in vertical directory
2. Start RTSP stream via Multi-Vertical Management
3. System reads transaction file
4. Transmits synchronized transaction data to recorder
5. Searchlight receives video + transaction data
```

---

## 🎨 Current Analytics Page Features

### ✅ Implemented:
- Video registration from vertical directories
- Scan videos button to find all videos in vertical
- Process video with AI detection
- Progress indicator during processing
- Processing status display (Pending, Processing, Completed, Failed)
- Video list with status badges
- March Horizon UI theme integration
- Day/Night mode support

### ❌ Missing:
- Stop/Start AI processing controls
- View detection results
- View/edit zones
- Export transaction metadata button
- Open in Video Timeline Player button
- Batch processing UI
- Detection statistics/visualization

---

## 📊 Transaction Data Format

### Current System Uses:
**JSON format** for video metadata with transaction cues:
```json
{
  "video_file": "bank_atm.mp4",
  "transaction_cues": [
    {
      "timestamp": 12.0,
      "transaction_type": "withdrawal",
      "terminal_id": "ATM_001",
      "items": [
        { "sku": "WD_CASH", "name": "Cash Withdrawal", "price": 200.0, "qty": 1 }
      ],
      "payment_method": "Cash"
    }
  ]
}
```

### Needs to Also Support:
**Text format** (.txt) - as you mentioned the existing system uses .txt and works well

---

## 🛠️ Technical Architecture

### Backend (FastAPI):
- **Analytics API** (`app/routers/analytics.py`) - HTTP endpoints
- **Detection Engine** (`app/services/analytics/detection_engine.py`) - YOLOv8 AI
- **Zone Manager** (`app/services/analytics/zone_manager.py`) - Zone handling
- **Transaction Detector** (`app/services/analytics/transaction_detector.py`) - Event generation
- **Batch Processor** (`app/services/analytics/batch_processor.py`) - Multi-video processing

### Frontend:
- **Analytics Page** (`app/templates/pages/analytics.html`) - UI using March Horizon theme
- **Sidebar Layout** (`app/templates/layouts/sidebar_layout.html`) - Base template

### Database (SQLite/PostgreSQL):
- **VideoFile** - Video registration
- **DetectionZone** - Zone definitions
- **Detection** - AI detections
- **TransactionEvent** - Generated transactions
- **AnalyticsJob** - Batch processing jobs

---

## 🎯 Immediate Next Steps

### To Complete the Feature:

1. **Transaction Export Function** (HIGH PRIORITY)
   - Create service to export TransactionEvents to .txt/.json
   - Match existing Searchlight format
   - Auto-save after video processing completes

2. **UI Enhancements** (HIGH PRIORITY)
   - Add "Export Metadata" button to completed videos
   - Add "View in Player" button
   - Add "Edit Zones" button
   - Add Stop/Cancel processing button
   - Better progress display with frame count

3. **Video Timeline Player Integration** (MEDIUM PRIORITY)
   - Display AI detections on video
   - Show zone overlays
   - Allow zone editing
   - Edit transaction timing

4. **Retail Object Recognition** (MEDIUM PRIORITY)
   - Train/configure model for specific products
   - Integrate with transaction generation
   - Map detected products to catalog

5. **Batch Processing UI** (LOW PRIORITY)
   - Select multiple videos
   - Process all with one click
   - Overall progress tracking

---

## 🔍 Questions to Clarify

1. **Transaction File Format:**
   - You mentioned .txt format works well
   - What is the exact format? (Need to see an example)
   - Is it the same as JSON but saved as .txt?
   - Or a different format entirely?

2. **Product Detection:**
   - For retail, do you have labeled training data?
   - Should we use a pre-trained model (e.g., grocery products)?
   - Or label products manually in zones?

3. **Data Synchronization:**
   - You mentioned having transaction data for videos but no sync
   - Should we import that existing data?
   - Or always generate fresh from AI detection?

4. **Workflow Priority:**
   - What's most important to complete first?
   - Transaction export?
   - Video player integration?
   - Better UI controls?

---

## ✅ Summary

**I understand the project.** You have a POS simulation system that:
- Streams RTSP video via MediaMTX
- Generates transaction data for March Networks Searchlight testing
- Now needs AI-powered analytics to auto-generate transaction metadata from recorded video

**The analytics feature is partially working:**
- ✅ Video registration
- ✅ AI person detection
- ✅ Zone-based transaction detection
- ✅ Database storage of detections and events
- ❌ Transaction metadata export (MISSING)
- ❌ Video player integration (MISSING)
- ❌ UI controls for workflow (INCOMPLETE)

**You're ready to add the missing pieces to complete the workflow.**

Let me know which feature you want to tackle first!
