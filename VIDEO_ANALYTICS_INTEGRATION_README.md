# Video Analytics Integration for POS Simulator

## Overview

This integration allows you to generate transaction metadata from video content using AI-powered person detection. Transactions will only fire when people are actually visible in your RTSP video streams, creating realistic simulations for banking, retail, and QSR environments.

## What This Solves

**Problem**: Random transactions fire regardless of whether people are visible in video  
**Solution**: AI detects people in video → generates transaction cues → POS syncs transactions with activity

## Quick Start

### 1. Analyze Video (Video Analytics App)
```bash
# Start Video Analytics System
cd H:\Coding_Projects\video-analytics-system
npm start
# Open: http://localhost:3000

# Upload video → Enable "Detect People" → Start Analysis → Export JSON
```

### 2. Convert to POS Metadata
```bash
# Option A: Manual conversion
python convert_analytics_to_metadata.py analytics.json video.mp4 retail

# Option B: Convert and auto-install
convert_and_install.bat analytics.json video.mp4 retail
```

### 3. Configure Terminal
```
POS Simulator → Verticals → [Your Vertical] → Terminal Settings
- Video File: video.mp4
- Video Sync Mode: cues
- Save
```

### 4. Start RTSP Stream
Watch transactions fire only when people appear! ✨

## Commands

### Basic Conversion
```bash
python convert_analytics_to_metadata.py <analytics_json> <video_file> <vertical>

# Examples
python convert_analytics_to_metadata.py atm.json atm_lobby.mp4 banking
python convert_analytics_to_metadata.py checkout.json checkout.mp4 retail
python convert_analytics_to_metadata.py counter.json counter.mp4 qsr
```

### Advanced Options
```bash
# Banking with longer separation (ATMs are slower)
python convert_analytics_to_metadata.py atm.json atm_lobby.mp4 banking --min-separation 15

# Retail with custom transaction type
python convert_analytics_to_metadata.py store.json store.mp4 retail --transaction-type purchase

# QSR with specific payment method
python convert_analytics_to_metadata.py counter.json counter.mp4 qsr --payment-method Cash
```

### One-Command Install
```bash
# Converts + installs metadata + copies video automatically
convert_and_install.bat analytics.json video.mp4 banking
```

## Vertical-Specific Settings

### Banking (ATM/Teller)
- **Min Separation**: 10-15 seconds (slower transactions)
- **Transaction Types**: withdrawal, deposit, balance_inquiry, transfer
- **Payment Method**: Cash (ATM), Check (Teller)
- **Use Case**: ATM lobbies, teller windows, branch surveillance

### Retail (Checkout)
- **Min Separation**: 5-7 seconds (medium speed)
- **Transaction Types**: purchase, return
- **Payment Method**: Cash, Credit, Debit (varied)
- **Use Case**: Checkout lanes, POS registers, self-checkout

### QSR (Quick Service Restaurant)
- **Min Separation**: 3-5 seconds (fast service)
- **Transaction Types**: purchase, combo_meal
- **Payment Method**: Cash, Credit, Mobile_Pay
- **Use Case**: Fast food counters, drive-thrus, order pickup

## File Structure

```
pos-sim-ui/
├── convert_analytics_to_metadata.py    ← Main conversion script
├── convert_and_install.bat             ← Automated workflow
├── data/
│   └── verticals/
│       ├── banking/
│       │   └── video_metadata/         ← Install banking metadata here
│       ├── retail/
│       │   └── video_metadata/         ← Install retail metadata here
│       └── qsr/
│           └── video_metadata/         ← Install QSR metadata here
└── videos/                             ← Install videos here
```

## Metadata Format

The conversion script generates JSON in this format:

```json
{
  "video_file": "atm_lobby.mp4",
  "duration": 300.0,
  "fps": 30.0,
  "sync_mode": "cues",
  "transaction_cues": [
    {
      "timestamp": 15.2,
      "transaction_type": "withdrawal",
      "terminal_id": null,
      "items": null,
      "payment_method": "Cash",
      "amount_range": null,
      "description": "2 person(s) detected (confidence: 0.87)"
    }
  ],
  "random_interval": 30.0,
  "description": "Auto-generated from video analytics | 45 transaction cues",
  "generation_info": {
    "generated_at": "2025-01-13T16:00:00",
    "source": "video-analytics-system",
    "vertical_type": "banking"
  }
}
```

## Tuning & Troubleshooting

### Too Many Transactions?
```bash
# Increase minimum separation between transactions
python convert_analytics_to_metadata.py ... --min-separation 10
```

### Too Few Transactions?
```bash
# Decrease minimum separation
python convert_analytics_to_metadata.py ... --min-separation 3

# OR in Video Analytics: Lower confidence threshold (60% → 50%)
```

### Wrong Transaction Types?
```bash
# Specify transaction type explicitly
python convert_analytics_to_metadata.py ... --transaction-type withdrawal
```

### Transactions Not Firing?
1. Check metadata file exists in correct directory
2. Verify terminal configured with correct video filename
3. Ensure "Video Sync Mode" set to "cues"
4. Check POS logs for sync errors

## Batch Processing

### Process Multiple Videos
```bash
# Create batch script
for %%f in (videos\banking\*.mp4) do (
    echo Processing %%f...
    REM 1. Analyze in Video Analytics App (manual step)
    REM 2. Export JSON
    REM 3. Convert and install
    convert_and_install.bat "%%~nf.json" "%%f" banking
)
```

### Organized Workflow
```
1. Organize videos by vertical:
   videos/
   ├── banking/
   ├── retail/
   └── qsr/

2. Upload to Video Analytics App (http://localhost:3000)

3. Analyze each video (enable person detection)

4. Export JSON for each

5. Batch convert:
   for each JSON → run convert_and_install.bat

6. Configure terminals in POS Simulator

7. Test each stream
```

## Integration with Existing Workflow

### Current POS Workflow
1. Create vertical profile
2. Configure terminals
3. Set video files
4. Start RTSP streams

### Enhanced with Video Analytics
1. Create vertical profile
2. **[NEW]** Analyze videos with Video Analytics
3. **[NEW]** Convert detections to metadata
4. Configure terminals with synced metadata
5. Start RTSP streams with realistic transactions! ✨

## Command Reference

### convert_analytics_to_metadata.py
```
Usage: convert_analytics_to_metadata.py <input_json> <video_filename> [vertical] [options]

Required:
  input_json              Video Analytics detection JSON
  video_filename          Name of video file (e.g., video.mp4)
  
Optional:
  vertical                Vertical type: banking, retail, qsr (default: retail)
  --min-separation SEC    Minimum seconds between transactions
  --min-people COUNT      Minimum people to trigger transaction (default: 1)
  --transaction-type TYPE Transaction type (purchase, withdrawal, etc.)
  --payment-method METHOD Payment method (Cash, Credit, Debit, etc.)
  --output FILE           Output file path (default: <input>.metadata.json)

Examples:
  python convert_analytics_to_metadata.py analytics.json video.mp4 retail
  python convert_analytics_to_metadata.py atm.json atm.mp4 banking --min-separation 15
  python convert_analytics_to_metadata.py store.json store.mp4 retail --output custom.json
```

### convert_and_install.bat
```
Usage: convert_and_install.bat <analytics_json> <video_file> <vertical>

Automatically:
  1. Converts analytics JSON to POS metadata
  2. Installs metadata to correct vertical directory
  3. Copies video to videos directory
  4. Shows configuration instructions

Example:
  convert_and_install.bat atm_lobby.json atm_lobby.mp4 banking
```

## Video Requirements

### Recommended Video Specs
- **Format**: MP4, AVI, MOV
- **Resolution**: 720p or higher
- **Frame Rate**: 24-30 FPS
- **Lighting**: Good visibility of people
- **Camera Angle**: Clear view of transaction areas

### Video Quality Impact
- **Good Quality**: 80-90% detection accuracy
- **Poor Lighting**: 50-70% accuracy (may miss people)
- **Obscured View**: Lower accuracy (adjust thresholds)

## Performance Tips

### Video Analytics Processing
- **Detection FPS**: 5 (good balance speed/accuracy)
- **Confidence**: 60% (reduce false positives)
- **Process Time**: ~1-2 minutes per minute of video

### Conversion Script
- **Speed**: <1 second for typical video
- **Memory**: Minimal (JSON parsing only)
- **Batch**: Can process dozens of videos quickly

## Advanced Use Cases

### Multiple Cameras, Same Location
```bash
# Process different angles
convert_and_install.bat cam1.json cam1_angle1.mp4 retail
convert_and_install.bat cam2.json cam1_angle2.mp4 retail

# Configure separate terminals for each camera
# Transactions stagger naturally based on detection
```

### Time-of-Day Patterns
```bash
# Morning footage → morning transactions
convert_and_install.bat morning.json morning.mp4 banking

# Lunch rush → dense transactions
convert_and_install.bat lunch.json lunch.mp4 qsr --min-separation 2

# Evening → slower pace
convert_and_install.bat evening.json evening.mp4 retail --min-separation 8
```

### Training Scenarios
```bash
# Normal operations
convert_and_install.bat normal.json normal.mp4 retail

# Busy periods
convert_and_install.bat busy.json busy.mp4 retail --min-separation 3

# Slow periods  
convert_and_install.bat slow.json slow.mp4 retail --min-separation 12
```

## Documentation Links

- **Integration Plan**: `C:\Users\brand\Desktop\VIDEO_ANALYTICS_POS_INTEGRATION_PLAN.md`
- **Quick Start Guide**: `C:\Users\brand\Desktop\QUICK_START_INTEGRATION.md`
- **Summary**: `C:\Users\brand\Desktop\INTEGRATION_SUMMARY.md`

## Support

### Common Issues
1. **"Module not found"** → Ensure Python 3.x installed
2. **"File not found"** → Check file paths are correct
3. **"No cues generated"** → Lower confidence threshold in Video Analytics
4. **"Transactions not firing"** → Verify sync_mode set to "cues" in terminal config

### Getting Help
1. Check detailed documentation (links above)
2. Review POS Simulator logs
3. Test with sample files first
4. Verify Video Analytics detections before converting

## Version History

- **v1.0** (2025-01-13) - Initial release
  - Basic conversion functionality
  - Vertical-specific defaults
  - Automated installation script
  - Comprehensive documentation

## Future Enhancements

- [ ] API integration (automated workflow)
- [ ] ROI/Zone detection (specific terminals)
- [ ] Activity recognition (ATM vs teller)
- [ ] Real-time processing (live camera feeds)
- [ ] Confidence-based transaction amounts
- [ ] Time-of-day transaction type selection

---

**Ready to get started?** Run the 5-minute test in the Quick Start Guide!
