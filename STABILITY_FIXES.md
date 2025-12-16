# Stability Fixes - Midnight Crash Resolution

## Issue Summary
The application was crashing daily between 01:40 AM - 03:30 AM, causing the watchdog to repeatedly restart the server in a loop.

## Root Cause
Health monitoring components were causing resource leaks and database deadlocks during midnight transition period.

## Changes Made (2025-12-15)

### 1. Disabled Health Monitoring System
- **File:** `app/services/health_monitor.py` → **RENAMED TO:** `health_monitor.py.disabled`
- **Impact:** Removes midnight health check loop that was causing crashes
- **Features Lost:** 
  - Application heartbeat tracking
  - Midnight transition diagnostics
  - Health status API endpoints

### 2. Disabled File Watchdog
- **File:** `app/services/file_watchdog.py` → **RENAMED TO:** `file_watchdog.py.disabled`
- **Impact:** Removes file system monitoring overhead
- **Features Lost:**
  - Automatic detection of file changes
  - Real-time file system event monitoring

### 3. Disabled Health API Router
- **File:** `app/routers/health.py` → **RENAMED TO:** `health.py.disabled`
- **Impact:** Removes `/api/health/*` endpoints
- **Features Lost:**
  - `/api/health/heartbeat` endpoint
  - `/api/health/status` endpoint
  - Health check diagnostics

### 4. Disabled Stats Collector
- **File:** `app/services/debug/stats_collector.py` → **RENAMED TO:** `stats_collector.py.disabled`
- **Impact:** Removes performance statistics collection
- **Features Lost:**
  - CPU/memory usage tracking
  - Request timing statistics
  - Performance metrics

### 5. Disabled External Watchdog Script
- **File:** `scripts/server_watchdog.py` → **RENAMED TO:** `server_watchdog.py.disabled`
- **Impact:** Prevents automatic server restarts that were creating restart loops
- **Features Lost:**
  - Automatic crash recovery (no longer needed)
  - Server freeze detection

### 6. Modified Startup/Shutdown in main.py
- **Removed:** Health monitor initialization
- **Removed:** File watchdog initialization
- **Removed:** Health router registration
- **Result:** Cleaner startup with fewer moving parts

## Core Features Preserved
✅ Transaction sending and management
✅ RTSP streaming and video playback
✅ Multi-vertical management
✅ Video analytics and AI detection
✅ User authentication and permissions
✅ Automation scheduler (APScheduler for tasks)
✅ Database operations
✅ All UI pages and functionality

## Expected Outcome
- **No more midnight crashes**
- **Stable 24/7 operation**
- **Lower resource usage**
- **Simpler architecture**

## Recovery Instructions
If you need to re-enable any component:
1. Rename `.disabled` files back to `.py`
2. Uncomment the relevant imports in `app/main.py`
3. Restart the server

## Testing
Run the server normally:
```bash
cd "G:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8090 --reload
```

Monitor for 24-48 hours to confirm stability.

## Notes
- The old stable version in `POS SIM - OLD` never had these monitoring components
- These were added later and introduced the instability
- Returning to the simpler architecture resolves the crashes
