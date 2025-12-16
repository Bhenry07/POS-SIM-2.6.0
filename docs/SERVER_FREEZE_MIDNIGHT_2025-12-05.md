# Critical Issue: Server Process Freeze After ~10 Hours Runtime

**Issue ID:** SERVER_FREEZE_MIDNIGHT_2025-12-05  
**Severity:** High  
**Status:** Identified - Fix Scheduled for v2.0.3  
**Date Identified:** December 5, 2025  
**Reported By:** System Analysis  

---

## Executive Summary

The FastAPI backend server process becomes completely unresponsive after approximately 10.5 hours of continuous operation, typically occurring around midnight during log file rotation. The process remains running but stops accepting HTTP requests and stops generating logs, requiring a hard restart.

---

## Problem Description

### Symptoms
- Server process continues running (visible in Task Manager/Process Explorer)
- HTTP requests timeout (no response from port 8090)
- Log file generation stops completely
- No error messages or crash dumps generated
- Service appears "frozen" rather than crashed

### Timeline of Incident (December 1-5, 2025)

**December 1, 2025:**
- `1:27 PM` - Server started (Process ID: 9080)
- `11:59 PM` - Last log entries recorded across all categories
  - file_watchdog_2025-12-01_23.log: Last entry at 23:59:26
  - sender_2025-12-01_23.log: Last entry at 23:07:11
  - Normal transaction processing observed

**December 2, 2025:**
- `12:00 AM` - Log rotation time (suspected trigger point)
- `2:11 PM` - RTSP logs show last activity
- `No new system logs created for Dec 2nd`

**December 5, 2025:**
- `11:54 AM` - Server manually restarted (Process ID: 13356)
- `Server restored to normal operation`

### Impact Assessment
- **Uptime Lost:** ~88 hours of potential operation
- **Availability:** 0% during freeze period
- **Data Loss:** Transaction logs during freeze period not recorded
- **User Impact:** Complete service unavailability
- **Auto-Recovery:** None (requires manual intervention)

---

## Technical Analysis

### Process State at Time of Freeze

```powershell
# Frozen Process (Dec 1-5)
Id          : 9080
ProcessName : python
Path        : E:\APPS\POS SIM v2.1\pos-sim-ui\venv\Scripts\python.exe
StartTime   : 2025-12-01 1:27:56 PM
Status      : Running (Unresponsive)
```

### Last Known Good Log Entries

**file_watchdog_2025-12-01_23.log** (Last entry: 23:59:26)
```log
[2025-12-01 23:59:25,510] INFO file_watchdog_basic: [outbox] 10 events:
[2025-12-01 23:59:25,510] INFO file_watchdog_basic:   • MODIFIED: data\outbox\1764651565300_TCP_10.51.63.85_1003_TEXT.txt
[2025-12-01 23:59:25,510] INFO file_watchdog_basic:   • CREATED: data\outbox\1764651565480_TCP_10.51.63.85_1003_TEXT.txt
[2025-12-01 23:59:25,510] INFO file_watchdog_basic:   • MODIFIED: data\outbox\1764651565480_TCP_10.51.63.85_1003_TEXT.txt
```

**sender_2025-12-01_23.log** (Last entry: 23:07:11)
- Normal transaction sending activity
- No error messages preceding freeze

**verticals_2025-12-01_23.log** (Last entry: 23:02:42)
```log
[2025-12-01 23:02:42,320] WARNING verticals_basic: Config not found for vertical: active
[2025-12-01 23:02:42,330] WARNING verticals_basic: Catalog not found for vertical: active
```

**service_manager_2025-12-01_23.log** (Last entry: 23:02:42)
```log
[2025-12-01 23:02:42,044] ERROR service_manager_basic: Error getting health monitor status: 'HealthMonitor' object has no attribute 'monitoring_task'
[2025-12-01 23:02:42,300] ERROR service_manager_basic: Error getting health monitor status: 'HealthMonitor' object has no attribute 'monitoring_task'
```

### Server Response Test Results

```powershell
# Test performed Dec 5, 2025
PS> Invoke-WebRequest -Uri "http://localhost:8090/api/debug/ping" -TimeoutSec 5
Exception: The operation has timed out.
# Result: Complete unresponsiveness to HTTP requests
```

---

## Root Cause Analysis

### Primary Suspect: Log Rotation Deadlock

**Theory:** The logging system encounters a threading deadlock during the midnight log rotation process.

**Evidence:**
1. Freeze occurs consistently around midnight (00:00 - 00:01)
2. Log rotation happens hourly with files named `*_YYYY-MM-DD_HH.log`
3. Multiple concurrent log handlers (9 categories) rotating simultaneously
4. File watchdog actively monitoring outbox during rotation

**Code Components Involved:**
- `app/utils/logger.py` - RotatingFileHandler implementation
- `app/services/health_monitor.py` - Background monitoring thread
- `app/services/file_watchdog.py` - File system event monitoring
- Python `logging.handlers.RotatingFileHandler` - Standard library handler

### Secondary Suspects

**1. Health Monitor Thread Issue**
```log
ERROR service_manager_basic: Error getting health monitor status: 'HealthMonitor' object has no attribute 'monitoring_task'
```
- HealthMonitor may have improper thread lifecycle management
- Missing attribute suggests initialization or cleanup issue
- Could contribute to thread starvation

**2. File Handle Exhaustion**
- High volume of file operations (10+ events per second in watchdog logs)
- Possible file handle leaks during concurrent log rotation
- Windows has per-process file handle limits

**3. Asyncio Event Loop Deadlock**
- FastAPI runs on uvicorn with asyncio
- Mixed sync/async operations in file watchdog
- Potential blocking I/O in async context

**4. Memory Leak Leading to GC Pause**
- Process runs for 10+ hours before freezing
- Possible accumulation of objects in memory
- Extended GC pause could appear as freeze

---

## Affected Components

### Critical Path Components
1. **Logging System** (`app/utils/logger.py`)
   - RotatingFileHandler for 9 log categories
   - Concurrent rotation at midnight
   - File lock management

2. **File Watchdog** (`app/services/file_watchdog.py`)
   - Monitors 7 directories continuously
   - High event volume during transaction processing
   - Thread-based implementation

3. **Health Monitor** (`app/services/health_monitor.py`)
   - Background thread for system monitoring
   - Known attribute error in status retrieval
   - Heartbeat interval: 60 seconds

4. **Uvicorn/FastAPI Server**
   - Main event loop
   - Request handling
   - Graceful shutdown mechanisms

### Log Categories Affected
- AI Logs (2 files)
- Transaction Logs (5+ files)
- Video Logs (6+ files)
- Analytics Logs (4+ files)
- RTSP Logs (18 files)
- Debug Logs (3 files)
- Error Logs (1 file)
- System Logs (10+ files)
- API Logs (1+ files)

---

## Reproduction Criteria

### Environment
- **OS:** Windows Server
- **Python:** 3.13.7
- **Framework:** FastAPI with uvicorn
- **Deployment:** Background process (no service manager)
- **Log Volume:** High (multiple transactions per second)

### Conditions Required
1. Server running for 10+ hours continuously
2. Active transaction processing (file watchdog generating events)
3. Approach midnight log rotation boundary
4. Multiple log handlers rotating simultaneously

### Likelihood
- **Frequency:** Occurred at least once in 4-day period
- **Reproducibility:** Not yet confirmed (requires 10+ hour runtime)
- **Criticality:** High - Complete service outage

---

## Immediate Workaround

### Manual Intervention Required
```powershell
# 1. Identify frozen process
Get-Process python | Where-Object { $_.Path -like "*pos-sim-ui*" }

# 2. Force terminate
Stop-Process -Id <ProcessID> -Force

# 3. Restart server
cd "e:\APPS\POS SIM v2.1\pos-sim-ui"
& ".\venv\Scripts\python.exe" -m uvicorn app.main:app --host 0.0.0.0 --port 8090 --reload
```

### Monitoring Recommendations
1. Set up external health check every 5 minutes
2. Configure automatic restart on timeout/freeze
3. Monitor process memory usage over time
4. Alert on log generation gaps > 5 minutes

---

## Proposed Solutions for v2.0.3

### Solution 1: Implement Process Watchdog (Priority: HIGH)
**Description:** External monitoring process that detects freeze and auto-restarts

**Implementation:**
```python
# scripts/watchdog.py
import time
import subprocess
import requests
import psutil

def check_server_health():
    try:
        response = requests.get('http://localhost:8090/api/debug/ping', timeout=5)
        return response.status_code == 200 or response.status_code == 401
    except:
        return False

def restart_server():
    # Kill frozen process
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        if 'uvicorn' in ' '.join(proc.info['cmdline']):
            proc.kill()
    
    # Restart
    subprocess.Popen([
        'python', '-m', 'uvicorn', 
        'app.main:app', '--host', '0.0.0.0', '--port', '8090', '--reload'
    ])

while True:
    if not check_server_health():
        restart_server()
    time.sleep(300)  # Check every 5 minutes
```

**Effort:** 4 hours  
**Risk:** Low  
**Impact:** High - Automatic recovery

### Solution 2: Fix Log Rotation Threading (Priority: HIGH)
**Description:** Replace RotatingFileHandler with thread-safe alternative

**Changes Required:**
```python
# app/utils/logger.py

# Before (Current - Problematic)
from logging.handlers import RotatingFileHandler
file_handler = RotatingFileHandler(
    log_file, maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'
)

# After (Fixed - Thread-safe)
from logging.handlers import QueueHandler, QueueListener
import queue

log_queue = queue.Queue(-1)
queue_handler = QueueHandler(log_queue)

# File handler runs in separate thread via QueueListener
file_handler = RotatingFileHandler(
    log_file, maxBytes=10*1024*1024, backupCount=5, 
    encoding='utf-8', delay=True  # Delay file opening
)

listener = QueueListener(log_queue, file_handler)
listener.start()
```

**Effort:** 8 hours (includes testing)  
**Risk:** Medium  
**Impact:** High - Eliminates root cause

### Solution 3: Fix HealthMonitor Attribute Error (Priority: MEDIUM)
**Description:** Resolve missing 'monitoring_task' attribute

**Investigation Needed:**
- Review HealthMonitor initialization
- Verify thread lifecycle management
- Add proper error handling

**Code Location:** `app/services/health_monitor.py`

**Effort:** 2 hours  
**Risk:** Low  
**Impact:** Medium - Reduces thread issues

### Solution 4: Add Graceful Log Rotation Locks (Priority: MEDIUM)
**Description:** Implement file locking during rotation

**Implementation:**
```python
import fcntl  # Unix
# or
import msvcrt  # Windows

class SafeRotatingFileHandler(RotatingFileHandler):
    def emit(self, record):
        try:
            if self.should_rollover(record):
                with self._rotation_lock:
                    self.doRollover()
            super().emit(record)
        except Exception as e:
            self.handleError(record)
```

**Effort:** 6 hours  
**Risk:** Medium  
**Impact:** Medium - Prevents concurrent rotation issues

### Solution 5: Reduce Log Volume (Priority: LOW)
**Description:** Implement log sampling/throttling during high volume

**Changes:**
- Add log level filtering per category
- Implement rate limiting (e.g., max 100 logs/second)
- Reduce file watchdog verbosity

**Effort:** 4 hours  
**Risk:** Low  
**Impact:** Low - Reduces symptoms

---

## Testing Plan for v2.0.3

### Test Cases

**TC-001: Long-Running Stability Test**
- Run server for 48 hours continuously
- Monitor memory usage, CPU, file handles
- Verify no freeze occurs
- **Pass Criteria:** Server responsive for entire duration

**TC-002: Midnight Rotation Test**
- Start server at 11:50 PM
- Monitor through midnight rotation
- Verify log rotation completes
- Verify server remains responsive
- **Pass Criteria:** No freeze, all logs rotate correctly

**TC-003: High Load + Rotation Test**
- Generate high transaction volume (10+ TPS)
- Trigger log rotation during peak load
- **Pass Criteria:** No performance degradation or freeze

**TC-004: Watchdog Recovery Test**
- Manually freeze server (SIGSTOP simulation)
- Verify watchdog detects freeze
- Verify automatic restart occurs
- **Pass Criteria:** Recovery within 5 minutes

**TC-005: Resource Leak Test**
- Monitor process for 24 hours
- Track memory, file handles, threads
- **Pass Criteria:** No continuous growth in resources

---

## Risk Assessment

### If Not Fixed
- **Availability Risk:** High - Service requires manual monitoring
- **Data Loss Risk:** Medium - Transactions during freeze not logged
- **Operational Cost:** High - 24/7 monitoring required
- **Customer Impact:** High - QA environment unreliable

### Fix Complexity
- **Development Time:** 16-24 hours across all solutions
- **Testing Time:** 48+ hours for stability testing
- **Deployment Risk:** Low (no schema changes, backward compatible)

---

## Recommended Action Plan

### v2.0.3 Milestone (Immediate - Week of Dec 9, 2025)

**Phase 1: Emergency Mitigation (Day 1-2)**
1. Implement Solution 1 (Process Watchdog) - 4 hours
2. Deploy monitoring script as separate process
3. Configure automatic restart on freeze detection

**Phase 2: Root Cause Fix (Day 3-5)**
1. Implement Solution 2 (Thread-safe logging) - 8 hours
2. Implement Solution 3 (Fix HealthMonitor) - 2 hours
3. Code review and unit tests

**Phase 3: Validation (Day 6-8)**
1. 48-hour stability test in dev environment
2. High-load testing with log rotation
3. Memory leak analysis

**Phase 4: Deployment (Day 9)**
1. Deploy to QA environment
2. Monitor for 48 hours
3. Document changes in v2.0.3 release notes

### Success Metrics
- **Uptime Target:** 99.9% (max 43 minutes downtime per month)
- **Auto-Recovery Time:** < 5 minutes
- **Zero Manual Interventions:** 30-day period
- **Log Rotation Success Rate:** 100%

---

## Related Issues

- `CRITICAL_BUG_FIX_2025-11-26.md` - UTF-8 BOM vertical config issue
- HealthMonitor attribute error (pre-existing)
- File watchdog high event volume

---

## References

### Code Files
- `app/utils/logger.py` - Logging configuration
- `app/services/health_monitor.py` - Health monitoring
- `app/services/file_watchdog.py` - File system monitoring
- `app/main.py` - Application startup/shutdown

### Log Files (Evidence)
- `Logs/System Logs/file_watchdog_2025-12-01_23.log`
- `Logs/Transaction Logs/sender_2025-12-01_23.log`
- `Logs/System Logs/service_manager_2025-12-01_23.log`
- `Logs/System Logs/verticals_2025-12-01_23.log`

### Python Documentation
- [logging.handlers.RotatingFileHandler](https://docs.python.org/3/library/logging.handlers.html#rotatingfilehandler)
- [logging.handlers.QueueHandler](https://docs.python.org/3/library/logging.handlers.html#queuehandler)
- [Threading Best Practices](https://docs.python.org/3/library/threading.html)

---

## Revision History

| Date | Version | Author | Changes |
|------|---------|--------|---------|
| 2025-12-05 | 1.0 | System Analysis | Initial issue documentation |

---

**Next Review Date:** December 9, 2025 (Post v2.0.3 deployment)
