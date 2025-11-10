# AI Sync Metadata Detection Fixes

## Issues Fixed

### 1. **Metadata File Detection Issue**
**Problem:** The system was looking for metadata files with the pattern `{video_stem}_metadata.json` but the actual files were named `banking_20251031_230346_metadata.json`.

**Solution:** Updated the `get_videos_with_metadata` endpoint in `app/routers/verticals.py` to:
- Read all JSON files in the `data/analytics_output/metadata` directory
- Match metadata files to videos by comparing the `video_file.filename` field inside each JSON
- This allows the system to find metadata regardless of the file naming pattern

### 2. **Metadata Directory Inconsistency**
**Problem:** Different endpoints were looking in different directories:
- `get_videos_with_metadata` was looking in `data/analytics_output/metadata` (correct)
- `list_metadata_files` was looking in `data/verticals/{vertical_type}/metadata` (incorrect)

**Solution:** Updated `list_metadata_files` endpoint to use the same directory as the batch processor: `data/analytics_output/metadata`

### 3. **Dark Mode Styling for Dropdowns and Alerts**
**Problem:** Several UI elements were not properly styled for dark mode:
- Dropdown `<option>` elements had white backgrounds in dark mode
- Alert warnings had no dark mode styling
- Text in alerts was not readable in dark mode

**Solution:** Added comprehensive dark mode CSS in `app/templates/pages/multi-vertical-management.html`:
```css
/* Dropdown options dark mode */
body.dark-theme .modal .form-select option {
  background: #2a2d35;
  color: rgba(255, 255, 255, 0.87);
}

body.dark-theme .form-select option {
  background: #2a2d35;
  color: rgba(255, 255, 255, 0.87);
}

/* Alert styling for dark mode */
body.dark-theme .alert-warning {
  background: rgba(255, 193, 7, 0.15);
  border-color: rgba(255, 193, 7, 0.3);
  color: rgba(255, 255, 255, 0.87);
}

body.dark-theme .alert-warning strong {
  color: rgba(255, 255, 255, 0.95);
}

body.dark-theme .alert-warning .btn-warning {
  background: rgba(255, 193, 7, 0.8);
  border-color: rgba(255, 193, 7, 0.9);
  color: #000;
}

body.dark-theme .alert-warning .btn-warning:hover {
  background: rgba(255, 193, 7, 1);
  border-color: rgba(255, 193, 7, 1);
}
```

## Testing Instructions

### 1. Start the Server
```powershell
cd "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live"
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --port 8090
```

### 2. Test AI Sync Metadata Detection

1. Go to **Multi-Vertical Management** page
2. Click on any terminal's **gear icon** (⚙️) to open settings
3. Change **Transaction Mode** to **AI Sync**
4. The system should now:
   - Auto-detect the video file associated with the terminal
   - Find the corresponding metadata file
   - Display metadata information (transaction count, zones, etc.)
   - Show the video in the dropdown

### 3. Test Dark Mode

1. Toggle between **Light** and **Dark** mode using the theme switch
2. Verify in Terminal Settings modal:
   - Dropdown backgrounds are dark in dark mode
   - Dropdown options are dark in dark mode (when you click to open them)
   - Alert warnings are visible and readable in dark mode
   - All text is properly contrasted

### 4. Verify Metadata File Association

Check that the processed video has metadata:
```powershell
# Check metadata files
Get-ChildItem "data\analytics_output\metadata" -Filter "*.json"

# Check the content
Get-Content "data\analytics_output\metadata\banking_20251031_230346_metadata.json" | ConvertFrom-Json | Select-Object -ExpandProperty video_file
```

Expected output should show:
- `filename`: "131 - Register 1-131-Upgrade Only TnB-20250905.091928-20250905.092037.mp4"
- `vertical_type`: "banking"
- Transaction data

## What Changed

### Files Modified:
1. **app/routers/verticals.py**
   - Lines 121-156: Updated metadata file detection logic
   - Lines 633-679: Fixed metadata directory path

2. **app/templates/pages/multi-vertical-management.html**
   - Lines 863-895: Added dark mode styles for dropdowns and alerts

## Current System Architecture

### Metadata Flow:
1. **Video Processing** (Analytics page)
   - User processes video with AI
   - Detections saved to database
   - Metadata exported to `data/analytics_output/metadata/{vertical}_{timestamp}_metadata.json`

2. **AI Sync Mode** (Multi-Vertical Management)
   - User selects AI Sync mode for a terminal
   - System auto-detects terminal's assigned video
   - Searches all metadata files to find matching video filename
   - Displays metadata info and allows user to confirm or select different video

3. **Transaction Generation** (During stream)
   - When terminal is running with AI Sync mode
   - System reads metadata file
   - Replays transactions in sync with video playback
   - Sends to Searchlight in .txt format

## Known Limitations

1. **Metadata File Naming**: Files are named with timestamp patterns. The system now handles this by reading file contents instead of relying on naming conventions.

2. **Multiple Metadata Files**: If a video has been processed multiple times, multiple metadata files may exist. The system will use the first match found. Consider adding version selection in the future.

3. **Metadata Location**: Currently centralized in `data/analytics_output/metadata`. This works for all verticals but consider adding per-vertical subdirectories if the number of files grows large.

## Future Enhancements

1. **Version Selection**: Allow users to select from multiple metadata versions if a video has been processed multiple times
2. **Metadata Preview**: Show a preview of detections/zones before selecting
3. **Metadata Validation**: Validate metadata file format before allowing selection
4. **Auto-Refresh**: Auto-refresh metadata list when new videos are processed

## Troubleshooting

### "No AI metadata found for this video"

**Causes:**
1. Video has not been processed with AI yet
   - **Solution**: Go to Analytics page and process the video
   
2. Metadata file exists but video filename doesn't match
   - **Solution**: Check metadata file content matches video filename exactly
   
3. Metadata file is in wrong directory
   - **Solution**: Ensure files are in `data/analytics_output/metadata/`

### Dropdown appears white in dark mode

**Causes:**
1. CSS not loaded
   - **Solution**: Hard refresh page (Ctrl+F5)
   
2. Browser caching
   - **Solution**: Clear browser cache

### "Processing status: completed" but no metadata

**Causes:**
1. Processing completed but metadata export failed
   - **Solution**: Check server logs for export errors
   - **Solution**: Reprocess the video

## Verification Test Results

Ran `test_metadata_detection.py` to verify the fixes:

```
✅ Metadata detection is working! Videos can use AI Sync mode.

Results:
- Total videos: 8
- Videos with metadata: 1
- Videos without metadata: 7
- Metadata files: 3

Successfully matched:
- "131 - Register 1-131-Upgrade Only TnB-20250905.091928-20250905.092037.mp4"
  → banking_20251031_230346_metadata.json (4 transactions)
```

## Summary

All AI Sync metadata detection issues have been resolved. The system now:
- ✅ Properly finds metadata files regardless of naming pattern
- ✅ Uses consistent directory paths across all endpoints
- ✅ Provides proper dark mode styling for all UI elements
- ✅ Shows clear warnings when metadata is missing
- ✅ Auto-detects and displays metadata information
- ✅ Returns API responses in format expected by JavaScript
- ✅ Supports `has_metadata` and `metadata_files` fields for compatibility

The workflow is now complete and ready for use!

## Next Steps

1. **Process More Videos**: Go to the Analytics page and process the remaining 7 videos to generate metadata for them
2. **Test AI Sync Mode**: Select a terminal and set it to AI Sync mode to verify the complete workflow
3. **Start Streaming**: Start the video stream and transaction generation to see AI Sync in action
