# ✅ Video Analytics Setup Checklist

## Pre-Installation

- [ ] Review `AI_VIDEO_ANALYTICS_COMPLETE.md` for overview
- [ ] Read `ANALYTICS_QUICK_START.md` for quick reference
- [ ] Ensure Python 3.11+ is installed
- [ ] Have at least 10GB free disk space
- [ ] Identify videos to process

---

## Installation Steps

### 1. Install Dependencies (5 minutes)

- [ ] Open terminal in project directory
- [ ] Run: `pip install -r requirements.txt`
- [ ] Wait for packages to install (opencv, ultralytics, torch)
- [ ] Verify no errors occurred

**Expected packages:**
- opencv-python
- ultralytics (YOLOv8)
- torch + torchvision

### 2. Run Database Migration (1 minute)

- [ ] Run: `alembic upgrade head`
- [ ] Verify migration completed successfully
- [ ] Check that new tables were created

**New tables created:**
- video_files
- detection_zones
- detections
- transaction_events
- product_detections
- analytics_jobs

### 3. Start Application (1 minute)

- [ ] Run: `uvicorn app.main:app --reload`
- [ ] Wait for "Application startup complete" message
- [ ] Open browser to http://localhost:8000
- [ ] Verify application loads

### 4. Access Analytics Dashboard (1 minute)

- [ ] Go to: http://localhost:8000/analytics
- [ ] Verify dashboard loads
- [ ] See statistics cards (all showing 0)
- [ ] See "Register Video" button

---

## First Video Test (10 minutes)

### Test with Single Video

- [ ] Click "Register Video" button
- [ ] Enter video file path (e.g., `H:\Videos\test.mp4`)
- [ ] Select vertical type (banking, retail, or qsr)
- [ ] Click "Register"
- [ ] Verify video appears in list
- [ ] Click "Process" button
- [ ] Watch progress bar
- [ ] Wait for "Completed" status
- [ ] Check `data/analytics_output/` for .txt file
- [ ] Open .txt file and verify transaction format

**If successful:** ✅ System is working!  
**If errors:** Check logs and troubleshooting section

---

## Configuration & Tuning (15 minutes)

### Adjust Settings for Your Videos

**Test different frame_skip values:**
- [ ] Process same video with frame_skip=1 (slow, accurate)
- [ ] Process same video with frame_skip=5 (fast, may miss events)
- [ ] Choose optimal value for your needs

**Test confidence threshold:**
- [ ] Start with 0.5 (default)
- [ ] If too few detections, try 0.3-0.4
- [ ] If too many false positives, try 0.6-0.7

**Create custom zones (optional):**
- [ ] Use API to create zone: `/api/analytics/videos/1/zones`
- [ ] Define ATM/teller/POS locations
- [ ] Test with your video
- [ ] Adjust zone coordinates as needed

---

## Batch Processing Setup (30 minutes)

### Prepare for Large-Scale Processing

**Organize videos:**
- [ ] Create directory structure (e.g., `H:\Videos\banking\`)
- [ ] Copy/move videos to appropriate folders
- [ ] Verify all videos are .mp4 format
- [ ] Check total size (e.g., 100GB)

**Test CLI tool:**
- [ ] Run: `python batch_process_videos.py --help`
- [ ] Test with small directory first (2-3 videos)
- [ ] Command: `python batch_process_videos.py H:\Videos\test\ banking`
- [ ] Monitor progress on `/analytics` dashboard
- [ ] Verify output files created

**Set up for overnight batch:**
- [ ] Prepare full video directory
- [ ] Choose optimal settings (frame_skip, confidence)
- [ ] Plan overnight run
- [ ] Set up monitoring (optional)

---

## Integration Testing (20 minutes)

### Test with Existing Systems

**Multi-Vertical Management:**
- [ ] Go to Multi-Vertical Management page
- [ ] Select a vertical (banking, retail, qsr)
- [ ] Use analytics .txt file instead of random transactions
- [ ] Start streaming
- [ ] Verify transactions appear

**Searchlight Format:**
- [ ] Open analytics .txt file
- [ ] Compare with existing transaction .txt files
- [ ] Verify format matches exactly
- [ ] Check timestamp format
- [ ] Verify transaction fields

**Sender System:**
- [ ] Test sending analytics .txt file via sender.py
- [ ] Verify transmission successful
- [ ] Check Command recorder received data

---

## Production Deployment

### Ready for Full-Scale Use

**Batch process all videos:**
- [ ] Run batch processor on full dataset
- [ ] Monitor progress daily
- [ ] Check for errors
- [ ] Validate output quality

**Set up automated workflow:**
- [ ] Create batch processing script
- [ ] Schedule overnight processing
- [ ] Set up monitoring/alerts
- [ ] Document process for team

**Quality assurance:**
- [ ] Review sample of output files
- [ ] Verify transaction accuracy
- [ ] Check timestamps are correct
- [ ] Validate Searchlight compatibility

---

## Documentation Review

**Read key documents:**
- [ ] `ANALYTICS_QUICK_START.md` - Quick reference
- [ ] `VIDEO_ANALYTICS_GUIDE.md` - Complete guide
- [ ] `VIDEO_ANALYTICS_IMPLEMENTATION_SUMMARY.md` - Technical details
- [ ] `AI_VIDEO_ANALYTICS_COMPLETE.md` - Feature overview

**Bookmark important URLs:**
- [ ] Dashboard: http://localhost:8000/analytics
- [ ] API Docs: http://localhost:8000/docs
- [ ] Main App: http://localhost:8000

---

## Troubleshooting Checklist

**Common issues:**
- [ ] YOLO model not found → Downloads automatically on first run
- [ ] Video path not found → Use full absolute path (H:\...)
- [ ] Low detection accuracy → Lower confidence threshold
- [ ] Processing too slow → Increase frame_skip
- [ ] Out of memory → Process fewer videos at once
- [ ] Database error → Run `alembic upgrade head`

**Where to get help:**
- [ ] Check application logs
- [ ] Review `VIDEO_ANALYTICS_GUIDE.md` troubleshooting section
- [ ] Check `/docs` API documentation
- [ ] Review error messages carefully

---

## Verification Tests

### Confirm Everything Works

**Test detection:**
- [ ] Video processes without errors
- [ ] Persons detected in video
- [ ] Bounding boxes make sense
- [ ] Tracking IDs assigned

**Test zones:**
- [ ] Zones created successfully
- [ ] Zones positioned correctly
- [ ] Person-in-zone detected
- [ ] Dwell time triggers transaction

**Test transactions:**
- [ ] Transaction generated when person enters zone
- [ ] Transaction data looks realistic
- [ ] Timestamp synced to video
- [ ] .txt file format correct

**Test export:**
- [ ] .txt file created in `data/analytics_output/`
- [ ] File has correct format
- [ ] Transactions timestamped properly
- [ ] Ready for Searchlight

---

## Success Criteria

### You're Ready When:

✅ Single video processes successfully  
✅ Transactions generated correctly  
✅ .txt files in correct format  
✅ Settings tuned for your videos  
✅ CLI batch tool working  
✅ Integration with existing systems tested  
✅ Documentation reviewed  
✅ Team trained on system  

**When all checked:** 🎉 **You're production-ready!**

---

## Next Steps After Setup

1. ✅ Process initial batch (10-20 videos)
2. ✅ Validate output quality
3. ✅ Adjust settings if needed
4. ✅ Run full batch processing (100GB)
5. ✅ Integrate with Searchlight workflow
6. ✅ Train team on system
7. ✅ Document any custom configurations

---

## Maintenance

**Regular tasks:**
- [ ] Monitor disk space (`data/analytics_output/`)
- [ ] Review processing logs
- [ ] Validate transaction quality
- [ ] Update settings as needed
- [ ] Archive old processed videos

**Performance monitoring:**
- [ ] Check processing speed
- [ ] Monitor detection accuracy
- [ ] Review transaction quality
- [ ] Track system resources

---

## Questions & Support

**Before asking for help:**
1. Check this checklist
2. Review relevant documentation
3. Check application logs
4. Try the troubleshooting section

**Resources:**
- Documentation in repository root
- API docs at `/docs`
- Sample scripts in repository

---

**Setup Date:** _____________  
**Setup By:** _______________  
**Status:** [ ] In Progress  [ ] Complete  [ ] Production Ready

---

Good luck! 🚀 The system is ready for you!
