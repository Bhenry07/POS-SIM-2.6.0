# Video Timeline Player - Testing Console

## Overview
The Video Timeline Player is a comprehensive testing and debugging tool that allows you to visualize video content alongside transaction data, analytics events, alarms, and motion detection in a unified timeline view.

## Features

### 1. **Video Selection by Vertical**
- Filter videos by vertical type (Retail, Banking, QSR)
- Load videos directly from the Video Library
- Automatically loads associated metadata

### 2. **Interactive Video Player**
- Full video playback controls (play/pause, skip forward/backward)
- Video overlay showing current timestamp and vertical info
- Synchronized timeline visualization

### 3. **Event Timeline & Motion Histogram**
- Visual timeline showing all events in the video
- Motion histogram (yellow) showing motion intensity over time
- Event markers color-coded by type:
  - **Transactions** (Green) - POS transactions
  - **Analytics** (Cyan) - AI/ML detections
  - **Alarms** (Red) - System alarms
  - **Motion** (Amber) - Motion events
- Click timeline to seek to specific moments

### 4. **Event Sidebar**
- Tabbed interface for Transactions and Events
- Detailed event information with timestamps
- Click events to jump to that moment in video
- Auto-highlights events near current playback time

### 5. **Statistics Dashboard**
- Real-time counters for:
  - Total transactions
  - Total alarms
  - Total analytics events
  - Total motion events

## Usage

### Accessing the Player
1. Navigate to **Timeline Player (Testing)** in the left sidebar
2. Select a vertical from the dropdown (or choose "All Verticals")
3. Select a video from the filtered list
4. Video will load automatically with metadata

### Metadata Support
The player reads metadata from JSON files in the `staging/analyzed` directory and parses:
- **Transactions**: timestamp, amount, items, description
- **Motion Events**: timestamp, intensity
- **Analytics/Events**: timestamp, type, confidence, severity

If no metadata is found, the player generates synthetic events based on the vertical type for testing purposes.

### Controls
- **Play/Pause**: Large center button or spacebar
- **Skip Backward**: -10 seconds
- **Skip Forward**: +10 seconds
- **Timeline Click**: Seek to any position
- **Event Click**: Jump to event timestamp

## Technical Details

### API Endpoints Used
- `GET /api/video-library/staged` - List all videos in library
- `GET /api/video-library/stream/{video_file}` - Stream video file
- `GET /api/video-library/metadata/{video_file}` - Load metadata JSON

### Metadata Format Expected
```json
{
  "video_file": "sample.mp4",
  "vertical": "retail",
  "duration_seconds": 120,
  "transactions": [
    {
      "timestamp": 30.5,
      "amount": 45.99,
      "item_count": 3,
      "description": "Transaction #1"
    }
  ],
  "motion_events": [
    {
      "timestamp": 15.0,
      "intensity": 75
    }
  ],
  "events": [
    {
      "type": "analytics",
      "timestamp": 45.0,
      "name": "Person Detected",
      "confidence": "95%"
    }
  ]
}
```

### File Locations
- **Template**: `app/templates/pages/video-timeline-player.html`
- **Router**: `app/routers/timeline_player.py`
- **Video API**: `app/routers/video_library.py`
- **Videos**: `staging/analyzed/` directory
- **Metadata**: `staging/analyzed/*_metadata.json` files

## Future Enhancements
- [ ] Export timeline data
- [ ] Add bookmarking/annotation
- [ ] Multi-camera sync
- [ ] Frame-by-frame stepping
- [ ] Speed controls (0.5x, 1x, 2x)
- [ ] Download timeline as PDF/image
- [ ] Real-time event overlay on video
- [ ] Heatmap visualization

## Troubleshooting

### No videos appear
- Ensure videos are in `staging/analyzed/` directory
- Check that vertical assignment is correct in Video Library
- Verify video files are .mp4 format

### Metadata not loading
- Check for `*_metadata.json` file in same directory as video
- Verify JSON format is valid
- Check console for parsing errors
- Player will generate synthetic data if metadata is missing

### Video won't play
- Check video codec (H.264 recommended)
- Ensure browser supports MP4 playback
- Check network tab for streaming errors
- Verify file permissions on video directory

---

**Built for**: POS Sim UI - March Networks Theme
**Version**: 1.0
**Last Updated**: 2025-10-30
