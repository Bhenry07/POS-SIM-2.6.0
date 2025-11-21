# Utility Scripts

Organized utility scripts for development, deployment, and maintenance.

## Structure

### `/database` - Database Management

- `check_db.py` - Database health check
- `check_tables.py` - Table structure validation
- `check_transactions.py` - Transaction data validation
- `cleanup_profiles.py` - Profile cleanup utility
- `init_db_profiles.py` - Initialize user profiles
- `verify_users.py` - User verification utility
- `create_user_bhenry.py` - Create specific user
- `add_legacy_perm.py` - Add legacy permissions
- `add_ux_testing_perm.py` - Add UX testing permissions
- `fix_admin_profile_protection.py` - Fix admin protection

**Usage:**

```bash
# Check database health
python scripts/database/check_db.py

# Initialize profiles
python scripts/database/init_db_profiles.py

# Add permissions
python scripts/database/add_legacy_perm.py
```

### `/deployment` - Build & Deployment

- `build.bat` - Windows build script
- `build_exe.bat` - Build executable
- `build_exe.ps1` - PowerShell build script
- `convert_and_install.bat` - Convert and install
- `setup.bat` - Windows setup
- `setup.ps1` - PowerShell setup
- `package.ps1` - Package application
- `Dockerfile` - Docker container definition

**Usage:**

```bash
# Build application
.\scripts\deployment\build.bat

# Package for distribution
.\scripts\deployment\package.ps1

# Docker build
docker build -f scripts/deployment/Dockerfile -t pos-sim .
```

### `/development` - Development Tools

- `activate_venv.ps1` - Activate virtual environment
- `setup_venv.ps1` - Setup virtual environment
- `start_all.bat` / `start_all.ps1` - Start all services
- `stop_all.bat` / `stop_all.ps1` - Stop all services
- `restart_all.ps1` - Restart all services
- `restart_server.ps1` - Restart server only
- `start_mediamtx.bat` - Start RTSP server
- `start_webapp.bat` - Start web application
- `capture_logs.ps1` - Capture system logs
- `migrate_logs.ps1` - Migrate log files

**Usage:**

```powershell
# Start development environment
.\scripts\development\start_all.ps1

# Stop all services
.\scripts\development\stop_all.ps1

# Capture logs for debugging
.\scripts\development\capture_logs.ps1
```

### `/github` - GitHub Integration

- `create-github-issues.ps1` - Create GitHub issues
- `create-github-issues.sh` - Bash version
- `create-issues-simple.ps1` - Simplified issue creation
- `create-roadmap-issues.ps1` - Create roadmap issues
- `create-and-add-to-project.ps1` - Create and add to project

**Usage:**

```powershell
# Create issues from roadmap
.\scripts\github\create-roadmap-issues.ps1

# Add issues to project
.\scripts\github\create-and-add-to-project.ps1
```

### `/analysis` - Video & Data Analysis

- `batch_process_videos.py` - Batch video processing
- `check_detections_bbox.py` - Bounding box validation
- `check_metadata.ps1` - Metadata validation
- `check_rtsp_hardware.py` - RTSP hardware check
- `check_videos.py` - Video file validation
- `debug_analysis.py` - Analysis debugging
- `debug_detection.py` - Detection debugging
- `debug_proper_zones.py` - Zone debugging
- `demo_auto_detection.py` - Auto-detection demo
- `enhanced_analysis_cli.py` - CLI analysis tool
- `reprocess_video.py` - Reprocess video files
- `create_video_cue_review.py` - Create cue reviews
- `CONVERSION_TEMPLATE.py` - Conversion template
- `convert_analytics_to_metadata.py` - Convert analytics
- `convert_transactions_to_metadata.py` - Convert transactions
- `improved_analysis_results.json` - Analysis results

**Usage:**

```bash
# Batch process videos
python scripts/analysis/batch_process_videos.py

# Enhanced analysis CLI
python scripts/analysis/enhanced_analysis_cli.py --video path/to/video.mp4

# Convert analytics to metadata
python scripts/analysis/convert_analytics_to_metadata.py
```

## Quick Reference

### Common Operations

**Start Development:**

```powershell
.\scripts\development\setup_venv.ps1
.\scripts\development\start_all.ps1
```

**Database Setup:**

```bash
python scripts/database/init_db_profiles.py
python scripts/database/check_db.py
```

**Video Processing:**

```bash
python scripts/analysis/batch_process_videos.py --input videos/ --output data/
```

**Create Issues:**

```powershell
.\scripts\github\create-roadmap-issues.ps1 -token $env:GITHUB_TOKEN
```

## Notes

- All PowerShell scripts require PowerShell 5.1+
- Python scripts require dependencies from `requirements.txt`
- Database scripts modify the database - backup before use
- Analysis scripts may require GPU for optimal performance
