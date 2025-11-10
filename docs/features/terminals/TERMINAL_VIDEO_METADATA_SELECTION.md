# Terminal Video & Metadata Selection Feature

## Overview

Added comprehensive video and metadata selection dropdowns to the Terminal Settings modal, allowing users to select which video file and metadata file each terminal should use for RTSP streaming and AI-synced transaction playback.

## What Changed

### 1. **New UI Components in Terminal Settings Modal**

#### Video Dropdown

- **Element ID:** `terminalVideoSelect`
- **Purpose:** Select which video file to stream from this terminal
- **Features:**
  - Lists all available videos for the vertical
  - Shows indicator `✓ (N transactions)` if video has metadata
  - Auto-populates with currently assigned video
  - Triggers metadata dropdown update on change

#### Metadata Dropdown

- **Element ID:** `terminalMetadataSelect`
- **Purpose:** Select which metadata file to use for AI-synced transactions
- **Features:**
  - Auto-populates based on selected video
  - Shows available metadata files with transaction counts
  - Displays helpful hints:
    - Green success message if metadata available
    - Orange warning with link to analytics if no metadata
  - Option for "(None - Use random mode)" if user wants random transactions

#### Status Display

- **Element ID:** `metadataStatusAlert`
- **Purpose:** Show real-time status based on selections
- **Shows:**
  - Success alert when AI metadata selected
  - Warning alert when no metadata available
  - Info alert when AI Sync mode activated
  - Secondary alert for Random mode

#### Metadata Details Card

- **Element ID:** `metadataInfoCard`
- **Purpose:** Display detailed information about selected metadata
- **Shows:**
  - Video name
  - Transaction count
  - Video duration
  - Metadata filename

### 2. **New JavaScript Functions**

#### `showTerminalSettings(terminalId, verticalType)`

- Opens the Terminal Settings modal
- Loads video and metadata data in parallel
- Populates both dropdowns with current terminal configuration
- Displays current status

#### `populateTerminalVideoDropdown(videos, selectedVideo)`

- Populates video dropdown with all available videos
- Marks videos that have metadata with ✓ indicator
- Selects currently assigned video

#### `populateTerminalMetadataDropdown(videoFilename, selectedMetadata)`

- Populates metadata dropdown based on selected video
- Shows available metadata files for that video
- Displays helpful hint messages
- Auto-selects currently assigned metadata

#### `onVideoSelectionChange()`

- Triggered when user changes video selection
- Updates metadata dropdown to show metadata for new video
- Clears previous metadata selection
- Updates status display

#### `onMetadataSelectionChange()`

- Triggered when user changes metadata selection
- Updates status display
- Shows metadata details card

#### `updateMetadataStatusDisplay(videoFilename, metadataFilename)`

- Displays appropriate alert messages based on selections
- Shows metadata details card if metadata selected
- Provides guidance for different scenarios

#### `saveTerminalSettings()`

- Updated to save both video and metadata selections
- Validates selections based on transaction mode
- Updates terminal configuration:
  - `video_file`: Selected video filename
  - `transaction_mode`: "random" or "ai_sync"
  - `ai_metadata_file`: Selected metadata filename (only if AI Sync mode)
- Saves to backend via PUT request
- Shows success message with summary
- Reloads vertical display

### 3. **Data Flow**

```
User Opens Terminal Settings
    ↓
Load Video List + Terminal Config (Parallel)
    ↓
Populate Video Dropdown (with current selection)
    ↓
Populate Metadata Dropdown (based on video)
    ↓
Display Status (auto-detect & show info)
    ↓
User Changes Video
    ↓
Update Metadata Dropdown (for new video)
    ↓
Clear Previous Metadata Selection
    ↓
Update Status Display
    ↓
User Selects Metadata
    ↓
Update Status Display
    ↓
Show Metadata Details Card
    ↓
User Saves Settings
    ↓
Validate Selections
    ↓
Update Terminal Config
    ↓
Save to Backend (PUT /api/verticals/{vertical_type})
    ↓
Reload UI + Show Success
```

## Usage Guide

### For Users with 5-10 Terminals

1. **Click Settings Button** on any terminal card

   - Terminal Settings modal opens

2. **Select Video File**

   - Choose from dropdown (all videos listed)
   - Videos with metadata show: `Video Name ✓ (N transactions)`
   - Videos without metadata show: `Video Name`

3. **Select Metadata File** (Auto-populated)

   - If video has metadata: Shows list of available metadata files
   - If no metadata: Shows warning with link to process video
   - Can select "(None)" to use random transaction mode

4. **Choose Transaction Mode**

   - **Random**: Generates random transactions from catalog
   - **AI Sync**: Uses selected metadata for synchronized playback

5. **Save Changes**
   - Validates selections
   - Updates terminal configuration
   - Restarts terminal if needed

### Auto-Population Behavior

- **On Open:** Video and metadata auto-populate from current terminal config
- **On Video Change:** Metadata dropdown updates to show files for that video
- **On Metadata Available:** Green success message + details card shown
- **On No Metadata:** Orange warning + link to Video Analytics page

## Backend Integration

### Terminal Configuration Structure

```json
{
  "terminal_id": "fnb001_tel1",
  "video_file": "Register 1-131-Upgrade Only TnB-20250905.091928-20250905.092037.mp4",
  "transaction_mode": "ai_sync",
  "ai_metadata_file": "video_metadata.json"
}
```

### API Calls

1. **GET** `/api/verticals/{vertical_type}/videos-with-metadata`

   - Loads all videos with their metadata status
   - Returns array of videos with `has_metadata` flag
   - Includes `metadata_files` array for each video

2. **GET** `/api/verticals/{vertical_type}`

   - Loads full vertical configuration
   - Used to find current terminal settings

3. **PUT** `/api/verticals/{vertical_type}`
   - Saves updated terminal configuration
   - Updates `video_file`, `transaction_mode`, `ai_metadata_file`

## Benefits

1. **Multi-Terminal Support**: Easy to configure 5-10 terminals with different videos/metadata
2. **Auto-Detection**: System auto-finds metadata for selected video
3. **Visual Feedback**: Clear indicators and status messages guide user
4. **Validation**: Prevents invalid configurations (e.g., AI sync without metadata)
5. **Flexibility**: Can mix AI Sync and Random modes across terminals
6. **Metadata Discovery**: Direct link to process videos that lack metadata

## Dark Theme Support

All form controls styled for dark theme:

- Video dropdown: Dark background with light text
- Metadata dropdown: Dark background with light text
- Select options: Dark background (#1a1d26) with light text
- Focus states: Cyan border for visibility

## Example Scenarios

### Scenario 1: Terminal with Existing Metadata

1. User opens settings for `fnb001_tel1`
2. Video dropdown shows currently assigned video selected
3. Metadata dropdown shows available metadata file(s) for that video
4. Green success alert: "AI Metadata Selected!"
5. Details card shows transaction count, duration, etc.
6. User can change either video or metadata
7. Save updates configuration

### Scenario 2: Terminal Without Metadata

1. User opens settings for `fnb002_tel2`
2. Video dropdown shows currently assigned video
3. Metadata dropdown shows: "No metadata available for this video"
4. Warning alert with link: "Process this video in Video Analytics"
5. User can:
   - Click link to process video
   - Switch to different video that has metadata
   - Use Random mode instead

### Scenario 3: Changing Video on Terminal

1. User opens settings
2. Changes video from dropdown
3. Metadata dropdown automatically updates
4. If new video has metadata: Shows available files
5. If new video has no metadata: Shows warning
6. Status display updates accordingly
7. Save updates both video and metadata

## Files Modified

- `app/templates/pages/multi-vertical-management.html`
  - Added video and metadata dropdowns
  - Updated modal structure
  - Added new JavaScript functions
  - Removed old auto-detect UI elements
  - Updated save function to handle both selections

## Testing Checklist

- [ ] Open terminal settings modal - loads without errors
- [ ] Video dropdown populated with all videos
- [ ] Metadata dropdown shows files for selected video
- [ ] Changing video updates metadata dropdown
- [ ] Status alerts display correctly
- [ ] Metadata details card shows when metadata selected
- [ ] Save button validates selections
- [ ] Configuration saved to backend correctly
- [ ] Terminal restarts with new video/metadata
- [ ] Works for 5-10 terminals independently
- [ ] Dark theme styling correct
- [ ] Warning message shown when no metadata
- [ ] Link to analytics page works

## Future Enhancements

1. **Batch Update**: Select video/metadata for multiple terminals at once
2. **Metadata Preview**: Show transaction timeline before selecting
3. **Auto-Restart**: Automatically restart terminal after save (optional)
4. **Metadata Validation**: Check metadata compatibility with video before allowing selection
5. **Quick Assign**: One-click "Assign this to all terminals" button
