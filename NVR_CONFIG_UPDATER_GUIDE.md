# NVR Config Updater - Usage Guide

## Overview

This script automatically extracts all camera RTSP streams from your POS Simulator app's vertical configurations and updates your NVR (Network Video Recorder) XML config file.

## What It Does

1. **Reads** all terminal/camera configurations from `data/verticals/*/config.json`
2. **Extracts** camera names, RTSP URLs, and metadata
3. **Generates** proper XML camera blocks with unique UUIDs
4. **Updates** your NVR config file with all cameras at once

## Usage

### Basic Usage

Update an NVR config with all cameras from all verticals:

```powershell
python nvr_config_updater.py "C:\Users\brand\Desktop\test_config_2cam.xml"
```

This creates: `test_config_2cam_updated.xml`

### Specify Output Path

```powershell
python nvr_config_updater.py "C:\Users\brand\Desktop\test_config_2cam.xml" -o "C:\Users\brand\Desktop\new_config.xml"
```

### Load Specific Verticals Only

```powershell
# Only banking cameras
python nvr_config_updater.py "C:\Users\brand\Desktop\test_config_2cam.xml" -v banking

# Banking and retail cameras
python nvr_config_updater.py "C:\Users\brand\Desktop\test_config_2cam.xml" -v banking retail
```

### Preview Cameras Before Updating

```powershell
python nvr_config_updater.py "C:\Users\brand\Desktop\test_config_2cam.xml" -s
```

## Example Output

```
🔍 Loading cameras from POS app...

✓ Loaded 3 cameras from banking
✓ Loaded 4 cameras from retail
✓ Loaded 2 cameras from qsr

📷 Total cameras loaded: 9

📝 Adding 9 cameras to config...
  ✓ Added: Teller Window 1 (rtsp://127.0.0.1:8554/banking/fnb001_tel1)
  ✓ Added: Teller Window 2 (rtsp://127.0.0.1:8554/banking/fnb001_tel2)
  ✓ Added: Lobby ATM (rtsp://127.0.0.1:8554/banking/fnb001_atm1)
  ...

✅ Updated config saved to: C:\Users\brand\Desktop\test_config_2cam_updated.xml
📷 Total cameras in config: 9

🎉 Done!
```

## Camera Information Extracted

For each camera, the script captures:

- **Name**: Terminal name (e.g., "Teller Window 1")
- **Terminal ID**: Unique identifier (e.g., "FNB001_Teller1")
- **Camera ID**: Camera identifier (e.g., "cam_fnb001_tel1")
- **RTSP URL**: Full streaming URL (e.g., "rtsp://127.0.0.1:8554/banking/fnb001_tel1")
- **Site Name**: Branch/location name
- **Vertical Type**: Business type (banking, retail, qsr)
- **Terminal Type**: Type of terminal (Teller, ATM, Register, POS)

## Integration with Your Workflow

### Step 1: Configure Cameras in POS App

Update your vertical configs in `data/verticals/[vertical]/config.json` with all your terminals and RTSP URLs.

### Step 2: Run the Updater

```powershell
python nvr_config_updater.py "path\to\your\nvr_config.xml"
```

### Step 3: Upload to NVR

Upload the generated `*_updated.xml` file to your NVR/recorder system.

## Use as Python Module

You can also import and use programmatically:

```python
from nvr_config_updater import NVRConfigUpdater

# Create updater
updater = NVRConfigUpdater()

# Load cameras
updater.load_cameras_from_verticals(['banking', 'retail'])

# Print summary
updater.print_camera_summary()

# Update config
updater.update_nvr_config(
    "C:\\path\\to\\nvr_config.xml",
    "C:\\path\\to\\output_config.xml"
)
```

## Benefits

✅ **No Manual Entry**: No more typing RTSP URLs one at a time  
✅ **Consistent**: All cameras follow the same XML structure  
✅ **Fast**: Add 50+ cameras in seconds instead of hours  
✅ **Error-Free**: Eliminates typos and copy-paste mistakes  
✅ **Repeatable**: Easily regenerate configs when you add new terminals  
✅ **Flexible**: Choose specific verticals or load all at once

## Troubleshooting

**"No cameras loaded"**

- Check that vertical config files exist in `data/verticals/[vertical]/config.json`
- Ensure each terminal has `rtsp_url` field

**"CAMERAS section not found"**

- Verify the NVR config XML has a `<CAMERAS>` tag
- Check XML is not corrupted

**Output file not created**

- Check write permissions on output directory
- Ensure output path is valid

## Notes

- The script generates unique UUIDs for each camera
- Default empty password is used (can be changed in NVR after upload)
- All cameras are set to "enabled" by default
- Cameras are indexed sequentially (0, 1, 2, ...)
