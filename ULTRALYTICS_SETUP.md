# ✅ Ultralytics (YOLOv8) Installation Complete

## What Was Installed

### Core Package
- **ultralytics** (v8.3.223) - YOLOv8 AI detection framework

### Dependencies
- **torch** (v2.9.0) - PyTorch deep learning framework (109.3 MB)
- **torchvision** (v0.24.0) - Computer vision utilities for PyTorch
- **matplotlib** (v3.10.7) - For visualization
- **pillow** (v12.0.0) - Image processing
- **scipy** (v1.16.3) - Scientific computing
- **polars** (v1.35.1) - Fast dataframe library
- **ultralytics-thop** (v2.0.18) - Model profiling

### Total Download Size
~170 MB of AI models and libraries

---

## What This Enables

### 🎯 Person Detection
- Detect people in video frames
- Track people across frames
- Count people in zones
- Detect when people enter/exit areas

### 📦 Object Detection
- Detect 80+ object classes (COCO dataset)
- Common objects: car, truck, person, bottle, cup, etc.
- Retail items: bottle, wine glass, cup, fork, knife, spoon, bowl
- ATM/Banking: person (at machine), backpack, handbag, suitcase

### 🏧 ATM Transaction Detection
- Detect person approaching ATM
- Track person duration at machine
- Detect when person leaves
- Generate transaction events

### 🛒 Retail Transaction Detection
- Detect items on counter/register
- Track cashier and customer positions
- Detect objects being scanned
- Generate POS transactions

---

## Models Available

### YOLOv8 Models (will auto-download on first use)

| Model | Size | Speed | mAP | Use Case |
|-------|------|-------|-----|----------|
| **yolov8n.pt** | 6 MB | Fastest | 37.3 | Quick testing |
| **yolov8s.pt** | 22 MB | Fast | 44.9 | Balanced |
| **yolov8m.pt** | 52 MB | Medium | 50.2 | Better accuracy |
| **yolov8l.pt** | 87 MB | Slow | 52.9 | High accuracy |
| **yolov8x.pt** | 136 MB | Slowest | 53.9 | Best accuracy |

**Default:** `yolov8n.pt` (fastest, good for real-time)

---

## How Detection Works

### 1. Video Processing Pipeline
```
Video File
    ↓
Frame Extraction (every N frames)
    ↓
YOLOv8 Detection
    ↓
Object Tracking (DeepSORT)
    ↓
Zone Analysis
    ↓
Transaction Generation
    ↓
Export to .txt file
```

### 2. Detection Output
Each detection includes:
- **Class**: What was detected (person, bottle, etc.)
- **Confidence**: How sure the model is (0-100%)
- **Bounding Box**: X, Y, Width, Height
- **Track ID**: Unique ID for tracking across frames
- **Frame Number**: When it was detected
- **Timestamp**: Video timestamp

### 3. Transaction Generation
Based on detections:
- **ATM**: Person enters zone → stays for duration → leaves = Transaction
- **Retail**: Items detected + person at register = Purchase transaction
- **QSR**: Person at window + duration = Drive-thru transaction

---

## Configuration

### Detection Settings (in analytics page)

**Frame Skip:** How many frames to skip
- `1` = Process every frame (slowest, most accurate)
- `2` = Every other frame (balanced) ⭐ **Default**
- `5` = Every 5th frame (faster, may miss quick movements)
- `10` = Every 10th frame (fastest, good for slow movements)

**Confidence Threshold:** Minimum confidence to accept detection
- `0.25` = Accept 25%+ confidence (more detections)
- `0.5` = Accept 50%+ confidence (balanced) ⭐ **Default**
- `0.75` = Accept 75%+ confidence (fewer, more accurate)

**Detect Persons:** Enable/disable person detection
- `True` = Detect people ⭐ **Default for ATM**
- `False` = Skip people (faster processing)

**Detect Objects:** Enable/disable object detection
- `True` = Detect objects ⭐ **Default for Retail**
- `False` = Only detect people (ATM use case)

---

## First Run

### What Happens
1. **Model Download**: YOLOv8n.pt (~6 MB) downloads automatically
2. **Model Loading**: Loads into memory (~1 second)
3. **Processing Starts**: Begins detecting on first frame

### Where Models Are Stored
```
C:\Users\brand\AppData\Roaming\Ultralytics\
├── settings.json        # Configuration
└── weights/
    ├── yolov8n.pt      # Nano model (auto-downloads)
    └── ...             # Other models as needed
```

### First Video Processing Time
- **30 second video** @ 30fps, skip=2:
  - Frames to process: 450 frames
  - Time: ~2-3 minutes (depends on CPU/GPU)
  - Detections: ~100-500 (varies by content)

---

## Performance Tips

### 🚀 Speed Up Processing

**1. Increase Frame Skip**
```python
frame_skip=5  # Process every 5th frame (3x faster)
```

**2. Use Smaller Model**
```python
model_name="yolov8n"  # Fastest model
```

**3. Lower Resolution**
```python
# Process at 640x640 instead of full resolution
# (automatically done by YOLOv8)
```

**4. Disable Object Detection**
```python
detect_objects=False  # Only detect persons (faster)
```

### 💪 Improve Accuracy

**1. Decrease Frame Skip**
```python
frame_skip=1  # Process every frame
```

**2. Use Larger Model**
```python
model_name="yolov8m"  # Better accuracy
```

**3. Increase Confidence**
```python
confidence_threshold=0.75  # More strict
```

---

## GPU Acceleration (Optional)

### Check if GPU is Available
```python
import torch
print(torch.cuda.is_available())  # True if NVIDIA GPU with CUDA
```

### Install CUDA Support (if you have NVIDIA GPU)
```bash
# Uninstall CPU-only PyTorch
pip uninstall torch torchvision

# Install GPU version
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Speed Improvement with GPU
- **CPU**: 5-10 FPS processing
- **GPU**: 30-60+ FPS processing (3-6x faster)

---

## Troubleshooting

### Error: "No module named 'ultralytics'"
✅ **Fixed** - Already installed

### Error: "Failed to download model"
**Solution:** Check internet connection. Model downloads on first use.

### Error: "Out of memory"
**Solution:** 
- Increase `frame_skip` to process fewer frames
- Close other applications
- Use smaller model (`yolov8n`)

### Slow Processing
**Solutions:**
1. Increase `frame_skip` (2 → 5)
2. Use GPU if available
3. Process shorter videos first
4. Use `yolov8n` (fastest model)

---

## Test It Now!

### Steps:
1. **Restart the server** (if running):
   ```bash
   # Stop server (Ctrl+C)
   # Restart
   uvicorn app.main:app --reload
   ```

2. **Register a video:**
   - Go to Analytics page
   - Select vertical
   - Register video

3. **Process video:**
   - Click "Process" button
   - Watch console logs
   - First run downloads model (~6 MB)
   - See detections being saved

4. **View results:**
   - Check progress bar (updates every 2 seconds)
   - View detection details
   - Export transaction data

---

## Expected Output

### Console Logs
```
INFO: Running AI detection on bank_atm_001.mp4
INFO: Loading YOLOv8 model: yolov8n.pt
INFO: Processing 450 frames with skip=2
INFO: Frame 100/450 - Detected: 2 persons, 0 objects
INFO: Frame 200/450 - Detected: 1 person, 0 objects
INFO: Saving 234 detections to database
INFO: Created 3 zones: ATM-1, ATM-2, ATM-3
INFO: Generated 15 transactions
INFO: Exported to banking_transactions_2025-10-30.txt
INFO: Video processing complete
```

### Transaction File Format
```
[Transaction Data]
timestamp=2025-10-30 13:45:23
vertical_type=banking
location=ATM-1
transaction_id=TXN-001
amount=100.00
items=WITHDRAWAL|100.00|1
```

---

**Status:** ✅ Ready for AI-powered video processing!  
**Next Step:** Process your first video and watch the magic happen! 🎬🤖
