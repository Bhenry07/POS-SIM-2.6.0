# Improved Video Workflow - Design Document

## Overview
Separate video analysis from vertical assignment for better organization and flexibility.

## Workflow Stages

### Stage 1: Upload & Analyze
**Location**: Video Analysis / Bulk Upload
**Purpose**: Process videos without vertical context
**Storage**: `data/video_staging/`

```
User Actions:
1. Upload videos (drag & drop)
2. Click "Analyze All Videos"
3. AI processes and generates metadata
4. Videos saved to staging area

Output:
- Video files in staging/analyzed/
- Metadata files with cues
- Ready for assignment
```

### Stage 2: Review & Assign
**Location**: NEW PAGE - "Video Library"
**Purpose**: Review analyzed videos and assign to verticals
**Storage**: Still in `data/video_staging/analyzed/`

```
User Actions:
1. View list of analyzed videos
2. Review metadata quality:
   - Cue count
   - Duration
   - Sync mode
   - Quality score (based on detection confidence)
3. Preview video (optional)
4. Select target vertical
5. Click "Assign to Vertical"
6. Video + metadata moved to vertical folder

Output:
- Video in data/verticals/{vertical}/videos/
- Metadata in same location
- Ready for terminal configuration
```

### Stage 3: Configure Verticals
**Location**: Multi-Vertical Management
**Purpose**: Use assigned videos in terminal configuration
**Storage**: `data/verticals/{vertical}/videos/`

```
User Actions:
1. Go to vertical configuration
2. Navigate to Terminals tab
3. Select video from dropdown (shows only assigned videos)
4. Video metadata automatically loaded
5. Terminal fires transactions at cues

No Change:
- This part works as-is
- Just uses videos from vertical's folder
```

## Directory Structure

### Before (Current)
```
data/
└── verticals/
    ├── retail/
    │   └── videos/
    │       ├── video1.mp4
    │       └── video1_metadata.json
    └── banking/
        └── videos/
            ├── video2.mp4
            └── video2_metadata.json

Problem: Must know vertical before analyzing
```

### After (Improved)
```
data/
├── video_staging/
│   ├── raw/                    ← Uploaded (not analyzed)
│   │   └── new_upload.mp4
│   ├── analyzed/               ← Analyzed (not assigned)
│   │   ├── retail_store.mp4
│   │   ├── retail_store_metadata.json
│   │   ├── bank_teller.mp4
│   │   └── bank_teller_metadata.json
│   └── archived/               ← Old/rejected videos
│       └── bad_quality.mp4
└── verticals/
    ├── retail/
    │   └── videos/
    │       ├── retail_store.mp4      ← Moved after assignment
    │       └── retail_store_metadata.json
    └── banking/
        └── videos/
            ├── bank_teller.mp4       ← Moved after assignment
            └── bank_teller_metadata.json

Benefit: Analyze first, assign later
```

## API Endpoints

### New Endpoints Needed

#### 1. List Staged Videos
```python
GET /api/video-library/staged

Response:
{
  "videos": [
    {
      "filename": "retail_store.mp4",
      "duration": 7200,
      "cues_detected": 42,
      "quality_score": 0.85,
      "analyzed_at": "2025-10-28T12:00:00Z",
      "status": "analyzed"
    }
  ]
}
```

#### 2. Assign Video to Vertical
```python
POST /api/video-library/assign

Body:
{
  "video_file": "retail_store.mp4",
  "target_vertical": "retail"
}

Response:
{
  "success": true,
  "message": "Video assigned to retail",
  "new_path": "data/verticals/retail/videos/retail_store.mp4"
}
```

#### 3. Get Video Metadata Preview
```python
GET /api/video-library/metadata/{video_file}

Response:
{
  "video_file": "retail_store.mp4",
  "duration": 7200,
  "fps": 30,
  "cues": 42,
  "sync_mode": "cue-based",
  "sample_cues": [
    {"timestamp": 125.5, "type": "sale", "payment": "credit_card"},
    {"timestamp": 458.2, "type": "sale", "payment": "cash"}
  ]
}
```

#### 4. Re-analyze Video
```python
POST /api/video-library/reanalyze

Body:
{
  "video_file": "retail_store.mp4"
}

Response:
{
  "success": true,
  "message": "Video queued for re-analysis"
}
```

#### 5. Archive/Delete Video
```python
POST /api/video-library/archive

Body:
{
  "video_file": "bad_quality.mp4"
}

Response:
{
  "success": true,
  "message": "Video archived"
}
```

## Updated Bulk Analysis Page

### Changes to bulk-video-analysis.html

**Before**: User selects vertical, then uploads
**After**: User uploads, analyzes, THEN assigns

```html
<!-- Remove vertical selection from upload page -->
<!-- Add after analysis completes: -->

<div class="assignment-section">
  <h3>Assign Videos to Verticals</h3>
  
  <div class="video-assignment-list">
    <div class="assignment-item">
      <span>retail_store.mp4 (42 cues)</span>
      <select class="vertical-selector">
        <option value="">Select Vertical...</option>
        <option value="retail">Retail</option>
        <option value="banking">Banking</option>
        <option value="qsr">QSR</option>
      </select>
      <button onclick="assignVideo('retail_store.mp4')">Assign</button>
    </div>
  </div>
</div>
```

## New Page: Video Library

**Route**: `/video-library`
**Purpose**: Central hub for video management

### Features

1. **Tabs**:
   - Staged (analyzed, not assigned)
   - Assigned (organized by vertical)
   - Archived (rejected/old videos)

2. **Video Cards**:
   - Thumbnail preview
   - Metadata summary
   - Quality score
   - Actions (assign, re-analyze, archive, delete)

3. **Filters**:
   - By duration
   - By cue count
   - By quality score
   - By date analyzed

4. **Bulk Actions**:
   - Assign multiple to same vertical
   - Re-analyze multiple
   - Archive multiple

## Benefits Summary

### For Users
✅ **Flexibility**: Analyze first, decide vertical later
✅ **Organization**: Central library of all videos
✅ **Quality Control**: Review before assigning
✅ **Reusability**: One video can be tested in multiple verticals

### For System
✅ **Separation**: Analysis logic separate from assignment
✅ **Scalability**: Easy to add new verticals
✅ **Maintainability**: Clearer code organization
✅ **Performance**: Only analyzed videos in verticals (no raw uploads)

## Migration Path

### For Existing Videos

```python
# Migration script to move existing videos to new structure
def migrate_existing_videos():
    for vertical in list_verticals():
        video_dir = f"data/verticals/{vertical}/videos"
        
        for video_file in list_videos(video_dir):
            # Check if already has metadata
            metadata_file = video_file.replace('.mp4', '_metadata.json')
            
            if exists(metadata_file):
                # Already analyzed, keep in vertical
                print(f"✓ {video_file} already in {vertical}")
            else:
                # Not analyzed, move to staging
                move_to_staging(video_file, 'raw')
                print(f"→ {video_file} moved to staging for analysis")
```

### For Users

1. **Existing verticals**: Continue working as-is
2. **New uploads**: Use staging workflow
3. **Re-organization**: Optional migration tool

## Implementation Priority

### Phase 1 (High Priority)
1. ✅ Create staging directory structure
2. ✅ Update bulk upload to save to staging
3. ✅ Create video library page (basic)
4. ✅ Implement assign endpoint
5. ✅ Update vertical config to show only assigned videos

### Phase 2 (Medium Priority)
1. Add quality scoring
2. Add video preview
3. Add filters and search
4. Add bulk actions
5. Migration tool for existing videos

### Phase 3 (Nice to Have)
1. Video thumbnails
2. Advanced metadata editing
3. Video comparison tool
4. Usage analytics

## File Structure

```
New files to create:
- app/templates/pages/video-library.html
- app/routers/video_library.py
- app/services/video_staging_manager.py
- app/services/video_quality_scorer.py

Modified files:
- app/templates/pages/bulk-video-analysis.html (remove vertical selector)
- app/routers/video_analysis.py (save to staging)
- app/main.py (add video-library route)
```

## Next Steps

1. Review this design document
2. Confirm approach
3. Implement Phase 1
4. Test workflow
5. Deploy

---

**This workflow makes SO much more sense!** 🎯
- Upload → Analyze → Review → Assign → Use
- vs Current: Upload → Must pick vertical → Analyze → Stuck there
