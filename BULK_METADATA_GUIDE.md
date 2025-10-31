# Quick Bulk Metadata Generation Guide

## Step-by-Step Process

### 1. Prepare Your Videos
Place videos in: data/verticals/{vertical}/videos/
Example: data/verticals/retail/videos/

### 2. Start Server
```powershell
.\start_all.ps1
```

### 3. Generate Metadata (Choose One)

#### Option A: Web Interface (Easiest)
1. Open: http://localhost:8090/bulk-video-analysis
2. Select vertical
3. Drag & drop videos
4. Click "Analyze All Videos"
5. ✅ Done! Metadata auto-saved

#### Option B: API Call (Programmatic)
```python
import requests

videos = ["video1.mp4", "video2.mp4", "video3.mp4"]

response = requests.post(
    "http://localhost:8090/api/video-analysis/batch-analyze",
    json={
        "video_files": videos,
        "vertical_type": "retail",
        "auto_save": True
    }
)

print(response.json())
```

### 4. Verify Generation
```powershell
.\check_metadata.ps1 -Vertical "retail"
```

### 5. Use in Vertical Config
1. Go to: http://localhost:8090/multi-vertical-management
2. Select vertical
3. Configure terminals with videos
4. Metadata automatically loaded
5. ✅ Transactions fire at detected moments!

## Expected Results

For a 1-hour retail video:
- Processing time: ~60 seconds (with optimizations)
- Detected cues: 20-60 (varies by activity)
- Metadata file size: ~5-20KB
- Sync mode: "cue-based" (if cues detected)

## Troubleshooting

**No cues detected?**
- Video may be too static
- Camera angle not showing transactions
- Try a different video
- Check AI_TRANSACTION_DETECTION_FIXES.md for improvements

**Too many false positives?**
- Video has lots of non-transaction movement
- Consider adjusting detection thresholds
- See AI_TRANSACTION_DETECTION_FIXES.md

**Metadata not saving?**
- Check auto_save = True
- Verify path permissions
- Check server logs for errors

## Files Created

After bulk analysis, you'll have:
```
data/verticals/retail/videos/
├── video1.mp4
├── video1_metadata.json  ← Generated
├── video2.mp4
├── video2_metadata.json  ← Generated
├── video3.mp4
└── video3_metadata.json  ← Generated
```

## Next Steps

1. ✅ Generate metadata for all videos
2. ✅ Verify with check_metadata.ps1
3. ✅ Configure verticals to use videos
4. ✅ Test transactions sync to video
5. ✅ Adjust metadata if needed
6. ✅ Deploy!
