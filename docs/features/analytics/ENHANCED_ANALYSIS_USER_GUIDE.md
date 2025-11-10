# Enhanced Analysis User Guide

## How to Start Analysis with Custom Zones

### Step 1: Choose Analysis Type

Navigate to **Enhanced Analysis** page and select the **"Custom Zones"** tab.

### Step 2: Select Video for Zone Setup

1. **Choose Vertical**: Select from Banking 🏦, QSR 🍔, or Retail 🛒
2. **Select Video**: Click on any video from the grid that appears
3. **Video Player Loads**: The video player will appear with timeline controls

### Step 3: Draw Detection Zones

1. **Choose Drawing Mode**:

   - **"Draw Polygon Zone"** - Click points to create custom shapes
   - **"Draw Rectangle"** - Click and drag for rectangular zones

2. **Use Video Timeline**:

   - Use the timeline slider to scrub through the video
   - Find the perfect frame showing your transaction area
   - Use -10s/+10s buttons for fine positioning

3. **Create Zones**:
   - **Polygon Mode**: Click points around your transaction area, right-click to finish
   - **Rectangle Mode**: Click and drag to create rectangular zones

### Step 4: Configure Zone Properties

1. **Zone Name**: Give your zone a descriptive name (e.g., "Main Counter")
2. **Zone Type**: Choose from ATM, Teller Window, Service Counter, etc.
3. **Timing**: Set minimum and maximum transaction times
4. **Save Zone**: Click "Save Zone" to add it to your analysis

### Step 5: Run Analysis

1. **Verify Zones**: Check that your zones are listed in "Zones Configured"
2. **Set Duration**: Optionally set maximum analysis duration
3. **Start Analysis**: Click "Start Custom Analysis" button
4. **Monitor Progress**: Watch the analysis progress and results

## Analysis Types Available

### 1. Single Video Analysis

- Select one specific video
- Uses default detection zones
- Quick analysis for individual videos

### 2. Batch Analysis

- Analyze all videos in a vertical
- Processes multiple videos automatically
- Great for bulk analysis

### 3. Custom Zones Analysis ⭐ **NEW**

- Draw your own detection zones
- Use polygon or rectangle shapes
- Video timeline for precise positioning
- Most flexible and accurate option

## Tips for Best Results

### Zone Drawing Tips

- **Use Multiple Points**: For polygons, use enough points to accurately outline your transaction area
- **Avoid Overlaps**: Don't create overlapping zones unless intentional
- **Match Real Areas**: Draw zones that match actual customer service areas
- **Test Different Frames**: Use the timeline to verify zones work across different lighting/angles

### Video Selection Tips

- **Choose Representative Videos**: Pick videos that show typical transaction scenarios
- **Check Video Quality**: Ensure the video is clear and shows the full transaction area
- **Consider Lighting**: Videos with consistent lighting work best

### Analysis Settings

- **Min/Max Times**: Set realistic transaction duration ranges
- **Zone Types**: Choose appropriate zone types for accurate detection
- **Duration Limits**: Set analysis duration to avoid processing entire long videos

## Troubleshooting

### "Custom zones won't load"

- ✅ **FIXED**: Added missing video path storage
- ✅ **FIXED**: Analysis options now show after video selection

### Video Won't Play

- Check that the video file exists and is accessible
- Verify the vertical type matches the video location
- Try selecting a different video

### Zones Not Saving

- Ensure you click "Save Zone" after configuring properties
- Check that zone has valid coordinates
- Verify zone name is not empty

### Analysis Won't Start

- Ensure at least one zone is defined
- Check that video is properly loaded
- Verify all required fields are filled

## API Endpoints

The system uses these key endpoints:

- `/api/enhanced-analysis/video-files/{vertical}` - Get videos for a vertical
- `/api/enhanced-analysis/analyze` - Start analysis
- `/api/enhanced-analysis/status/{analysis_id}` - Check analysis status
- `/api/videos/stream/{video_path}` - Stream video for zone drawing

## Recent Fixes Applied ✅

1. **Added missing `custom-video-path` input field** - Fixed zone loading issue
2. **Show analysis options after video load** - Now displays step 4 automatically
3. **Enhanced video player integration** - Full timeline control with seeking
4. **Polygon zone support** - Click-to-create custom shaped zones
5. **Improved error handling** - Better user feedback and error messages

Your enhanced analysis system is now fully functional with polygon zone drawing and video timeline control! 🎉
