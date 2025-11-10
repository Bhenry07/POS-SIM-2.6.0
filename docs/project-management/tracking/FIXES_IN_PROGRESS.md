# Analytics Feed System - Fixes in Progress

## Overview
You have a complete AI Video Analytics system that detects persons/objects and generates transactions. You also need the **Analytics Feeds Bridge System** to connect AI output to the Multi-Vertical system for streaming to Searchlight.

## Current Issues Being Fixed

### 1. ✅ Template Path Issue - FIXED
**Error**: `jinja2.exceptions.TemplateNotFound: sidebar_layout.html`
**Fix**: Updated analytics_feeds.html to use correct path: `layouts/sidebar_layout.html`

### 2. ✅ Missing Package - FIXED
**Error**: `ModuleNotFoundError: No module named 'lap'`
**Fix**: Package `lap>=0.5.12` is already installed

### 3. ⚠️ AsyncSession Database Errors - IN PROGRESS
**Error**: Multiple database-related errors:
- `'AsyncSession' object has no attribute 'query'` 
- `'AsyncSession' object has no attribute 'bulk_save_objects'`
- `cannot commit transaction - SQL statements in progress`

**Root Cause**: Mixing async/sync database operations incorrectly

**Fixes Applied**:
- Updated `get_db()` to only commit when there's an active transaction
- Analytics router already uses async `select()` statements correctly
- Batch processor uses async operations

### 4. ProcessingStatus JSON Serialization - FIXED
**Error**: `Object of type ProcessingStatus is not JSON serializable`
**Fix**: Updated list_videos endpoint to return plain list instead of JSONResponse wrapper

## System Architecture

```
Current Flow:
1. Videos in data/verticals/{vertical}/videos/ 
2. AI Analytics processes videos → JSON metadata
3. [MISSING] Analytics Feed Bridge → Searchlight .txt format
4. Multi-Vertical System streams RTSP + transactions
5. March Networks Searchlight recorder

What You Have:
✅ Steps 1-2: AI Analytics (Complete)
✅ Steps 4-5: Multi-Vertical Streaming (Complete)  
🚧 Step 3: Analytics Feed Bridge (Being Built)
```

## Analytics Feeds Workflow

### Stage 1: Video Processing (WORKING)
1. Upload videos to `data/verticals/banking/videos/`
2. Click "Scan Videos" to discover files
3. Select video and click "Register"
4. Click "Process" to run AI detection
5. View detections and generated transactions

### Stage 2: Feed Creation (IN PROGRESS)
1. Navigate to `/analytics-feeds`
2. Click "Create Feed"
3. Select a processed video
4. Configure terminal settings (RTSP URL, transaction endpoint)
5. Click "Start Feed" to begin streaming

### Stage 3: Streaming (TO BE TESTED)
- Video streams via RTSP (reusing existing Multi-Vertical RTSP streamer)
- Transactions sent to Searchlight in .txt format
- Metadata synchronized with video playback

## Files Modified

1. `app/templates/analytics_feeds.html` - Fixed template path
2. `app/utils/database.py` - Fixed async session management
3. `app/routers/analytics.py` - Fixed JSON serialization

## Next Steps

1. Test video processing workflow
2. Test feed creation
3. Verify RTSP streaming works
4. Confirm transactions are sent to Searchlight
5. Add progress indicators for processing
6. Add stop/cancel buttons

## Key Endpoints

### Analytics (AI Processing)
- `GET /analytics` - Analytics UI page
- `GET /api/analytics/videos` - List registered videos
- `GET /api/analytics/scan-videos/{vertical}` - Scan for video files
- `POST /api/analytics/videos/register` - Register video
- `POST /api/analytics/videos/{id}/process` - Process video

### Analytics Feeds (Bridge System)
- `GET /analytics-feeds` - Feeds management UI
- `GET /api/analytics-feeds` - List all feeds
- `POST /api/analytics-feeds` - Create new feed
- `POST /api/analytics-feeds/{id}/start` - Start streaming
- `POST /api/analytics-feeds/{id}/stop` - Stop streaming
- `DELETE /api/analytics-feeds/{id}` - Delete feed

## Testing Checklist

- [ ] Can scan videos in vertical directory
- [ ] Can register video file
- [ ] Can process video with AI detection
- [ ] Can view detections in database
- [ ] Can create analytics feed from processed video
- [ ] Can start feed streaming
- [ ] Can stop feed streaming
- [ ] Can delete feed configuration
- [ ] Transactions are sent in correct Searchlight format
- [ ] Video and transactions are synchronized

## Known Limitations

1. Only banking vertical has default zones (ATM, Teller)
2. Retail/QSR vertical detection zones need to be added
3. Object detection (products) not yet implemented
4. No real-time processing yet (batch only)

## Documentation

See these files for more details:
- `BRIDGE_SYSTEM_README.md` - Complete bridge system overview
- `ANALYTICS_BRIDGE_STATUS.md` - Implementation status
- `docs/technical/AI_ANALYTICS_BRIDGE_DESIGN.md` - Technical design
- `docs/guides/ANALYTICS_WORKFLOW_GUIDE.md` - User workflow

---

**Status**: Fixes in progress - Testing required
**Date**: 2025-10-30
