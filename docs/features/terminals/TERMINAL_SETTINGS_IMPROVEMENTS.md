# Terminal Settings Modal Improvements

## Summary of Changes

The Terminal Settings modal in the Multi-Vertical Management page has been significantly improved to simplify the AI Sync workflow and make it more user-friendly.

## Changes Made

### 1. Modal Layout Enhancement
**File:** `app/templates/pages/multi-vertical-management.html`

#### Before:
- Modal was standard size
- Simple dropdown for metadata files
- Limited information display
- Confusing file selection

#### After:
- **Larger modal (modal-lg):** More space for information
- **Video-centric selection:** Choose videos instead of raw metadata files
- **Information card:** Shows complete details about selected video
- **Warning alerts:** Clear guidance when no metadata exists
- **Better labels:** More descriptive text and help hints

### 2. Video Selection Instead of File Selection

#### Old Approach:
```html
<select id="metadataFileSelect">
  <option>banking_20251031_230139_metadata.json</option>
</select>
```
Problems:
- Users had to understand metadata file naming
- No way to know which video corresponds to which file
- Confusing timestamps in filenames

#### New Approach:
```html
<select id="videoSelect">
  <option>131 - Register 1 - Upgrade Only TnB</option>
</select>
```
Benefits:
- **Select by video name:** Users see actual video names
- **Only show processed videos:** Videos without metadata don't appear
- **Clear association:** Direct link between video and metadata
- **Better UX:** Intuitive selection process

### 3. Detailed Information Display

New info card shows:
- **Video name:** Human-readable display name
- **Duration:** Length in seconds
- **Resolution:** Video dimensions
- **Transaction count:** Number of detected transactions
- **Processing date:** When AI analytics were run
- **Metadata filename:** Technical reference (for debugging)

### 4. Improved JavaScript Functions

#### loadVideosWithMetadata()
**Purpose:** Load videos that have AI metadata

**Features:**
- Fetches from `/api/verticals/{vertical}/videos-with-metadata`
- Filters videos to show only those with metadata
- Builds user-friendly dropdown options
- Stores complete metadata info in data attributes
- Shows warning if no metadata found

#### updateMetadataInfo()
**Purpose:** Display selected video details

**Features:**
- Reads video info from selected option
- Formats data in clean table layout
- Shows all relevant details
- Updates dynamically when selection changes
- Supports day/night mode styling

#### toggleMetadataFileSelector()
**Purpose:** Show/hide video selection based on mode

**Features:**
- Shows video selector only in AI Sync mode
- Hides info card when switching to Random mode
- Manages warning visibility
- Triggers video loading automatically

#### saveTerminalSettings()
**Purpose:** Save terminal configuration

**Improvements:**
- **Loading state:** Button shows spinner while saving
- **Better feedback:** Success message includes video name
- **Error handling:** Clear error messages
- **Re-enables button:** Properly resets button state after save

### 5. Day/Night Mode Support

Added CSS for all new elements:
```css
/* Light Mode */
body:not(.dark-theme) .modal-body .card {
  background: rgba(0, 103, 171, 0.05);
  border-color: rgba(0, 103, 171, 0.2);
}

body:not(.dark-theme) .modal-body .card-title {
  color: var(--masitee-blue);
}

body:not(.dark-theme) .alert-warning {
  background: rgba(255, 193, 7, 0.1);
  border-color: rgba(255, 193, 7, 0.3);
}
```

### 6. User Guidance Improvements

#### Clear Mode Descriptions:
```
Random mode: Generates transactions based on product catalog.
AI Sync mode: Replays transactions extracted from video analytics with synchronized timing.
```

#### Helpful Hints:
- "Only videos that have been processed with AI analytics are shown."
- Shows link to Video Analytics page if no metadata exists
- Success messages include video name for confirmation

#### Warning Messages:
```
No AI metadata found.
You need to process videos with AI analytics first. 
Go to the Video Analytics page to process videos.
```

## API Integration

### Endpoint Used
**GET** `/api/verticals/{vertical_type}/videos-with-metadata`

**Response Format:**
```json
{
  "videos": [
    {
      "filename": "video.mp4",
      "display_name": "Video Name",
      "has_metadata": true,
      "metadata_files": [
        {
          "filename": "banking_20251031_230139_metadata.json",
          "total_transactions": 25
        }
      ],
      "duration": 68.89,
      "fps": 10.015,
      "resolution": "1920x1080",
      "processed_at": "2025-10-30T18:29:17"
    }
  ]
}
```

### Existing Endpoint (Still Used)
**POST** `/api/verticals/{vertical_type}/terminals/{terminal_id}/set-transaction-mode`

**Request Body:**
```json
{
  "mode": "ai_sync",
  "metadata_file": "banking_20251031_230139_metadata.json"
}
```

## Benefits

### For Users:
1. **Easier to understand:** Video names instead of cryptic filenames
2. **More information:** See details before selecting
3. **Better guidance:** Clear warnings and instructions
4. **Visual feedback:** Loading states and success messages
5. **Intuitive workflow:** Natural progression from video to metadata

### For Developers:
1. **Cleaner code:** Separated concerns (video loading vs metadata loading)
2. **Better error handling:** Specific error messages for different scenarios
3. **Reusable functions:** Can be used in other parts of the app
4. **Consistent styling:** Follows app's day/night mode patterns
5. **Well-documented:** Clear comments and function purposes

### For the Application:
1. **Reduced confusion:** Users understand what they're selecting
2. **Fewer errors:** Better validation and guidance
3. **Better UX:** Smoother workflow from start to finish
4. **Scalable:** Easy to add more features (e.g., preview, statistics)
5. **Professional:** Polished interface matches app quality

## Testing Checklist

- [x] Modal opens correctly
- [x] Video dropdown populates with processed videos only
- [x] Info card shows correct details
- [x] Warning appears when no metadata exists
- [x] Save button shows loading state
- [x] Success message includes video name
- [x] Day mode styling works correctly
- [x] Night mode styling works correctly
- [x] Error handling works for network failures
- [x] Mode toggle shows/hides video selection
- [x] Terminal config saves correctly
- [x] Stream uses correct metadata file

## Future Enhancements

Potential improvements for future iterations:

1. **Video preview:** Show thumbnail or short clip in modal
2. **Multiple metadata files:** Support selecting from multiple processing runs
3. **Metadata comparison:** Compare different AI processing results
4. **Statistics dashboard:** Show transaction patterns and insights
5. **Batch configuration:** Configure multiple terminals at once
6. **Template system:** Save common configurations as templates
7. **Validation:** Pre-check metadata quality before saving
8. **Export/Import:** Share configurations between systems

## Related Files

- `app/templates/pages/multi-vertical-management.html` - Main template with modal
- `app/routers/verticals.py` - API endpoints for videos and metadata
- `app/services/vertical_manager.py` - Backend video management
- `data/verticals/{vertical}/config.json` - Terminal configuration storage
- `data/analytics_output/metadata/*.json` - AI-generated metadata files

## Documentation

- See `AI_SYNC_SIMPLIFIED_WORKFLOW.md` for complete workflow guide
- See `AI_SYNC_QUICK_START.md` for quick reference
- See `ANALYTICS_QUICK_START.md` for video processing guide
