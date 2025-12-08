# Visual Troubleshooting Guide

**Last Updated:** December 5, 2025  
**Version:** 2.0.3

---

## Table of Contents

1. [Server Freeze Issues](#server-freeze-issues)
2. [Performance Problems](#performance-problems)
3. [Upload Failures](#upload-failures)
4. [API 404 Errors](#api-404-errors)
5. [Logging Issues](#logging-issues)
6. [Service Status Problems](#service-status-problems)

---

## 🔴 Server Freeze Issues

### Symptoms

```
Server Running Normal ──► Midnight Approaches ──► Server Freezes
     |                          |                       |
     |                          |                       |
[00:00:00]               [23:58:00]              [00:00:01]
  Active                  Active                  Frozen

Console Output:
✅ INFO: Server running
✅ INFO: Requests processing normally
✅ INFO: 23:59:59 - Last successful request
⏸️  [FREEZE - No output]
⏸️  [FREEZE - No output]
⏸️  [FREEZE - No output]
```

### Visual Diagnosis

```
┌─────────────────────────────────────────────────────────┐
│              MIDNIGHT FREEZE DIAGNOSIS                  │
└─────────────────────────────────────────────────────────┘

Step 1: Check Log Rotation Time
================================
Look in: Logs/System Logs/

Files with timestamps around midnight?
├─ system_logs.log          ◄─── Current file
├─ system_logs.log.1        ◄─── Rotated file
├─ system_logs.log.2
└─ system_logs.log.3

If rotation stuck:
- File locked (in use by multiple threads)
- No .1 file created
- Main log file stuck at ~10MB


Step 2: Check Thread Dump
================================
Look for:

Thread State: BLOCKED
Waiting on: <FileHandler rotation lock>

Multiple threads blocked on same lock = DEADLOCK ❌


Step 3: Check Logs Before Freeze
================================
Last entries show:

[23:59:58] INFO: Processing request
[23:59:59] INFO: Processing request
[23:59:59] DEBUG: Checking file rotation...
[00:00:00] ◄─── NOTHING (frozen)
```

### Solution Applied

```
BEFORE (Problematic):
═════════════════════════════════════════════

Thread 1                    Thread 2
   |                           |
   ├─► Check file size         ├─► Check file size
   |   (10MB - needs rotate)   |   (10MB - needs rotate)
   |                           |
   ├─► Start rotation          ├─► Start rotation
   |   (no lock)               |   (no lock)
   |                           |
   ├─► Rename file             ├─► Rename file
   |   ❌ CONFLICT!            |   ❌ CONFLICT!
   |                           |
   └─► DEADLOCK                └─► DEADLOCK


AFTER (Fixed):
═════════════════════════════════════════════

Thread 1                    Thread 2
   |                           |
   ├─► Check file size         ├─► Check file size
   |   (10MB - needs rotate)   |   (10MB - needs rotate)
   |                           |
   ├─► Acquire LOCK ✅         ├─► Try LOCK (wait...)
   |                           |
   ├─► Double-check size       |
   |   (still needs rotate)    |
   |                           |
   ├─► Perform rotation        |
   |   ✅ Success              |
   |                           |
   ├─► Release LOCK            |
   |                           └─► Acquire LOCK ✅
   |                               |
   └─► Continue                    ├─► Double-check
                                   |   (already rotated)
                                   |
                                   ├─► Skip rotation ✅
                                   |
                                   └─► Release LOCK
```

### Quick Fix Verification

```bash
# Check if server survives midnight
# Run this BEFORE midnight:

# Terminal 1: Monitor server
tail -f Logs/System\ Logs/system_logs.log

# Terminal 2: Monitor file rotation
watch -n 1 'ls -lh Logs/System\ Logs/system_logs.log*'

# Terminal 3: Test requests during rotation
while true; do
    curl -s http://localhost:8090/api/health
    sleep 1
done

Expected Output at Midnight:
[23:59:59] INFO: Request completed
[00:00:00] INFO: Rotating log file...        ◄─── NEW!
[00:00:00] INFO: Log rotation complete       ◄─── NEW!
[00:00:01] INFO: Request completed           ◄─── NO FREEZE!
```

---

## ⚡ Performance Problems

### Symptoms

```
NORMAL PERFORMANCE:
═══════════════════════════════════════
Request:  [█] 150ms  ✅ Fast
Response: {"data": "..."}


SLOW PERFORMANCE (Before Fix):
═══════════════════════════════════════
Request:  [████████████████████████] 2.3s  ❌ Slow
Request:  [██████████████████████████] 2.8s  ❌ Slow
Request:  [████████████████████████████████] 3.5s  ❌ Very Slow

User Experience: Pages take 2-13 seconds to load
```

### Visual Diagnosis

```
┌─────────────────────────────────────────────────────────┐
│           SLOW PERFORMANCE DIAGNOSIS                    │
└─────────────────────────────────────────────────────────┘

Step 1: Check Browser Network Tab
==================================
Look for requests taking >1 second:

Request                     Time      Status
/api/verticals/status      2.3s      200 OK    ◄─── TOO SLOW
/api/services/status       2.8s      200 OK    ◄─── TOO SLOW
/api/log-config/stats      3.1s      200 OK    ◄─── TOO SLOW


Step 2: Check Console for Warnings
===================================
Look for:

⚠️ Slow request: /api/verticals/status took 2348ms
⚠️ Slow request: /api/services/status took 2891ms

Multiple warnings = Performance issue ❌


Step 3: Check Server Logs
===================================
Look in: Logs/API Logs/api_logs.log

[12:34:56] INFO: Processing request to /api/verticals/status
[12:34:56] DEBUG: Logging message...
[12:34:56] DEBUG: Queue processing...        ◄─── CLUE!
[12:34:56] DEBUG: Listener checking message...
[12:34:56] DEBUG: Listener checking message...
[12:34:56] DEBUG: Listener checking message...
[12:34:58] INFO: Request completed (2.3s)   ◄─── TOO SLOW!

Repeated "checking" messages = Queue bottleneck
```

### Root Cause Visualization

```
THE QUEUE BOTTLENECK:
═════════════════════════════════════════════════════

Your Request ──► API Handler ──► Queue Handler ──► Queue
                                                      │
                                                      │
                    ┌─────────────────────────────────┴─────────────┐
                    │          Shared Queue                          │
                    │  [msg1, msg2, msg3, msg4, msg5, ...]          │
                    └────────────────┬──────────────────────────────┘
                                     │
        ┌────────────────────────────┼────────────────────────────┐
        │                            │                            │
        ▼                            ▼                            ▼
┌───────────────┐          ┌───────────────┐          ┌───────────────┐
│ API Listener  │          │System Listener│          │Error Listener │
│               │          │               │          │               │
│ For EACH msg: │          │ For EACH msg: │          │ For EACH msg: │
│ ❌ Is it API? │          │ ❌ Is it System?│         │ ❌ Is it Error?│
│ (NO - skip)   │          │ (NO - skip)   │          │ (NO - skip)   │
│ (NO - skip)   │          │ (NO - skip)   │          │ (NO - skip)   │
│ (YES - write!)│          │ (NO - skip)   │          │ (NO - skip)   │
└───────────────┘          └───────────────┘          └───────────────┘

TOTAL: 9 Listeners × Every Message = 9× Processing

If 1000 messages/sec:
- Queue receives: 1000 msgs
- Each listener checks: 1000 msgs
- Total checks: 9000 checks/sec
- Result: MASSIVE SLOWDOWN ❌
```

### Solution Applied

```
AFTER FIX - Direct Handler with Cache:
═════════════════════════════════════════════════════

Your Request ──► API Handler ──► Logger (category="API")
                                      │
                                      ▼
                              ┌───────────────┐
                              │ Handler Cache │
                              │ Check:        │
                              │ key=("API",*) │
                              └───────┬───────┘
                                      │
                        ┌─────────────┴─────────────┐
                        │ Cache Hit?                │
                        └─────┬──────────────┬──────┘
                              │              │
                         Yes  │              │ No
                              ▼              ▼
                    ┌─────────────┐  ┌─────────────┐
                    │ Use Cached  │  │ Create New  │
                    │ Handler ✅  │  │ Handler     │
                    └──────┬──────┘  │ Add to Cache│
                           │         └──────┬──────┘
                           └────────────────┘
                                    │
                                    ▼
                        ┌───────────────────┐
                        │ ThreadSafe        │
                        │ RotatingFile      │
                        │ Handler           │
                        └─────────┬─────────┘
                                  │
                                  ▼
                            [API_logs.log]

RESULT:
- No Queue ✅
- Direct Write ✅
- Handler Reuse ✅
- Fast (<200ms) ✅
```

### Performance Testing

```bash
# Test request performance
# Run this to verify fix:

# Terminal 1: Time API requests
for i in {1..10}; do
    time curl -s http://localhost:8090/api/verticals/status
done

Expected Output (After Fix):
real    0m0.150s    ✅ Fast
real    0m0.142s    ✅ Fast
real    0m0.158s    ✅ Fast

Before Fix:
real    0m2.345s    ❌ Slow
real    0m2.891s    ❌ Slow
real    0m3.124s    ❌ Slow


# Terminal 2: Monitor memory
watch -n 1 'ps aux | grep python'

Expected: Stable memory (~150MB)
Before Fix: Growing memory (~300MB+)
```

---

## 📤 Upload Failures

### Symptoms Flow

```
User Action Flow:
═════════════════════════════════════════════

1. Click "Upload Videos" Button
   ├─► Modal Opens ✅
   └─► Shows drag-drop zone ✅

2. Select Video File
   ├─► File appears in list ✅
   └─► Shows file size ✅

3. Click "Upload"
   ├─► Progress bar starts ✅
   └─► Progress stops at 0% ❌

4. Error Message:
   "Upload failed: [error message]"
```

### Common Upload Errors

#### Error 1: Invalid File Type

```
┌─────────────────────────────────────────┐
│ ❌ Upload failed:                       │
│ "Only video files are allowed"          │
└─────────────────────────────────────────┘

CAUSE:
File extension: .txt, .pdf, .zip, etc.
Expected: .mp4, .avi, .mov, .mkv

SOLUTION:
Only select video files:
✅ video.mp4
✅ recording.avi
✅ stream.mov
❌ document.pdf
❌ archive.zip
```

#### Error 2: File Too Large

```
┌─────────────────────────────────────────┐
│ ❌ Upload failed:                       │
│ "File exceeds 500MB limit"               │
└─────────────────────────────────────────┘

File Size Check:
════════════════════════════════════════

Your File:    [████████████████████] 650MB ❌
Maximum:      [█████████████░░░░░░░] 500MB

SOLUTION:
1. Compress video:
   - Lower resolution (1080p → 720p)
   - Reduce bitrate
   - Use H.264 codec

2. Use video editor to trim length

3. Use online compressor
```

#### Error 3: Invalid Vertical

```
┌─────────────────────────────────────────┐
│ ❌ 400 Bad Request:                     │
│ "Invalid vertical type: 'store'"        │
└─────────────────────────────────────────┘

Valid Verticals:
✅ banking
✅ qsr
✅ retail
❌ store
❌ shop
❌ restaurant

SOLUTION:
Navigate to correct vertical page before uploading
```

#### Error 4: Disk Space

```
┌─────────────────────────────────────────┐
│ ❌ 500 Internal Server Error:           │
│ "No space left on device"               │
└─────────────────────────────────────────┘

Disk Space Check:
═══════════════════════════════════════

Available: [██░░░░░░░░░░░░░░] 2.5GB ❌
Required:  [████████████████] 15GB

SOLUTION:
1. Check disk space:
   Windows: dir /s data\verticals

2. Delete old videos:
   data\verticals\banking\videos\
   data\verticals\qsr\videos\
   data\verticals\retail\videos\

3. Clean up other large files
```

### Upload Success Verification

```
SUCCESSFUL UPLOAD FLOW:
═════════════════════════════════════════════

Client Side:
┌─────────────────────────────────────────┐
│ ✅ Uploading: video.mp4                 │
│ [████████████████████████] 100%         │
│ ✅ Upload complete!                     │
└─────────────────────────────────────────┘

Server Logs (API Logs):
[12:34:56] INFO: Received upload request for banking
[12:34:56] INFO: File: video.mp4 (15.2MB)
[12:34:56] INFO: Validating file type: video/mp4 ✅
[12:34:56] INFO: Creating directory: data/verticals/banking/videos/
[12:34:57] INFO: Saving file to: banking/videos/video.mp4
[12:34:58] INFO: Upload successful: video.mp4 ✅

File System:
data/
└── verticals/
    └── banking/
        └── videos/
            └── video.mp4  ◄─── NEW FILE ✅

Verification:
1. Check file exists:
   ls data/verticals/banking/videos/video.mp4 ✅

2. Check file size:
   size = 15.2MB ✅

3. Check video playable:
   Open in video player ✅
```

---

## 🔍 API 404 Errors

### Error Pattern Recognition

```
SERVER LOGS:
═══════════════════════════════════════════

Normal Requests (200 OK):
INFO: 127.0.0.1 - "GET /api/verticals HTTP/1.1" 200 OK
INFO: 127.0.0.1 - "GET /api/services/status HTTP/1.1" 200 OK

ERROR Requests (404 Not Found):
INFO: 127.0.0.1 - "GET /api/log-config/statistics HTTP/1.1" 404 Not Found  ❌
INFO: 127.0.0.1 - "GET /api/verticals/active HTTP/1.1" 404 Not Found      ❌
INFO: 127.0.0.1 - "GET /api/log-config/statistics HTTP/1.1" 404 Not Found  ❌
INFO: 127.0.0.1 - "GET /api/verticals/active HTTP/1.1" 404 Not Found      ❌

Pattern: Same 2 endpoints repeatedly failing
```

### Route Conflict Visualization

```
PROBLEM: Route Order Matters!
═══════════════════════════════════════════════════════

Router 1: verticals_router (prefix: /api/verticals)
├─ GET /                  ◄─── Matches /api/verticals
├─ GET /{vertical_type}   ◄─── Matches /api/verticals/anything
└─ ...

Request: GET /api/verticals/active
                            ^^^^^^
                            Treated as vertical_type parameter!

Flow:
┌────────────────────────────────────────┐
│ Request: /api/verticals/active         │
└─────────────┬──────────────────────────┘
              │
              ▼
┌────────────────────────────────────────┐
│ Router: /api/verticals                 │
└─────────────┬──────────────────────────┘
              │
              ▼
┌────────────────────────────────────────┐
│ Match: GET /{vertical_type}            │
│        vertical_type = "active"        │
└─────────────┬──────────────────────────┘
              │
              ▼
┌────────────────────────────────────────┐
│ Function: get_vertical_details("active")│
└─────────────┬──────────────────────────┘
              │
              ▼
┌────────────────────────────────────────┐
│ Load vertical config for "active"      │
│ ❌ Not Found!                          │
│ Return 404                             │
└────────────────────────────────────────┘


SOLUTION: Specific Routes BEFORE Parameterized Routes
═══════════════════════════════════════════════════════

Router 1: verticals_router (prefix: /api/verticals)
├─ GET /                  ◄─── List all verticals
├─ GET /active            ◄─── NEW! Specific route first
└─ GET /{vertical_type}   ◄─── Catch-all last

Request: GET /api/verticals/active
                            ^^^^^^
                            Now matches /active specifically!

Flow:
┌────────────────────────────────────────┐
│ Request: /api/verticals/active         │
└─────────────┬──────────────────────────┘
              │
              ▼
┌────────────────────────────────────────┐
│ Router: /api/verticals                 │
└─────────────┬──────────────────────────┘
              │
              ▼
┌────────────────────────────────────────┐
│ Match: GET /active ✅                  │
│        (Exact match!)                  │
└─────────────┬──────────────────────────┘
              │
              ▼
┌────────────────────────────────────────┐
│ Function: get_active_vertical()        │
└─────────────┬──────────────────────────┘
              │
              ▼
┌────────────────────────────────────────┐
│ Return active vertical info ✅         │
│ Status: 200 OK                         │
└────────────────────────────────────────┘
```

### Testing API Endpoints

```bash
# Test if endpoints are working
# Run these commands:

# Test 1: Log Statistics
curl http://localhost:8090/api/log-config/statistics

Expected (After Fix):
{
  "success": true,
  "categories": {
    "API Logs": {"count": 12, "path": "Logs/API Logs"},
    ...
  }
}

Before Fix:
{
  "detail": "Not Found"  ❌
}


# Test 2: Active Vertical
curl http://localhost:8090/api/verticals/active

Expected (After Fix):
{
  "success": true,
  "active": true,
  "vertical_type": "banking",
  "chain_name": "Chase Bank",
  ...
}

Before Fix:
{
  "detail": "Not Found"  ❌
}


# Test 3: Verify No Conflicts
curl http://localhost:8090/api/verticals/banking

Expected (Should still work):
{
  "config": {...},
  "catalog": {...},
  "summary": {...}
}  ✅
```

---

## 📝 Logging Issues

### Missing Log Entries

```
SYMPTOM: Expected log entries not appearing
═══════════════════════════════════════════════════

Expected:
[12:34:56] INFO: Processing request
[12:34:57] DEBUG: Validation successful
[12:34:58] INFO: Request completed

Actual:
[12:34:56] INFO: Processing request
[12:34:58] INFO: Request completed
           ^^^^^^ Missing DEBUG line!

DIAGNOSIS:
┌────────────────────────────────────────┐
│ Check Log Level:                       │
│                                        │
│ Current: INFO                          │
│ Needed:  DEBUG                         │
│                                        │
│ INFO level hides DEBUG messages ❌     │
└────────────────────────────────────────┘

SOLUTION:
Change log level in debug_config.json:
{
  "log_level": "debug"   ← Change from "info"
}
```

### Log File Not Rotating

```
SYMPTOM: Log file growing too large
═══════════════════════════════════════════════════

Check file size:
$ ls -lh Logs/API\ Logs/api_logs.log
-rw-r--r--  1 user  staff   150MB  Dec 5 12:34 api_logs.log
                            ^^^^^^ TOO LARGE!

Expected maximum: 10MB
Current size: 150MB

DIAGNOSIS:
┌────────────────────────────────────────┐
│ Rotation Not Happening                 │
│                                        │
│ Expected files:                        │
│ ✅ api_logs.log        (current)       │
│ ❌ api_logs.log.1      (missing!)      │
│ ❌ api_logs.log.2      (missing!)      │
│                                        │
│ Rotation lock may be stuck             │
└────────────────────────────────────────┘

SOLUTION:
1. Restart application:
   - Properly closes all log handlers
   - Releases all locks
   - Fresh start

2. Check for orphaned processes:
   ps aux | grep python
   Kill any orphaned processes

3. Manually rotate if needed:
   mv api_logs.log api_logs.log.1
   (App will create new api_logs.log)
```

### Permission Errors

```
SYMPTOM: Cannot write to log file
═══════════════════════════════════════════════════

Error Message:
PermissionError: [Errno 13] Permission denied:
'Logs/API Logs/api_logs.log'

DIAGNOSIS:
┌────────────────────────────────────────┐
│ File Permissions Issue                 │
│                                        │
│ Check file owner:                      │
│ $ ls -l Logs/API\ Logs/                │
│                                        │
│ -rw-------  1 root  staff  10MB ...    │
│               ^^^^                     │
│               Wrong owner!             │
└────────────────────────────────────────┘

SOLUTION (Windows):
1. Right-click Logs folder
2. Properties → Security
3. Add your user with Full Control

SOLUTION (Linux/Mac):
$ sudo chown -R $USER:$USER Logs/
$ chmod -R 755 Logs/
```

---

## 🔧 Service Status Problems

### Health Monitor Unknown Status

```
SYMPTOM: Dashboard shows "Unknown" for Health Monitor
═══════════════════════════════════════════════════

Dashboard Display:
┌────────────────────────────────────────┐
│ Service Status:                        │
│                                        │
│ 🟢 File Watchdog    Running            │
│ 🟢 APScheduler      Running            │
│ 🟡 Health Monitor   Unknown  ❌        │
│ 🟢 RTSP Manager     Running            │
└────────────────────────────────────────┘

DIAGNOSIS:
┌────────────────────────────────────────┐
│ Code checking wrong attribute name     │
│                                        │
│ service_manager.py line 285:           │
│                                        │
│ if hasattr(monitor, 'monitoring_task'):│
│                      ^^^^^^^^^^^^^^^^  │
│                      WRONG NAME!       │
│                                        │
│ Should be: 'monitor_task'              │
└────────────────────────────────────────┘

Visual Check:
WRONG:
┌──────────────┐
│ Health       │
│ Monitor      │──► Has attribute: monitor_task ✅
│ Object       │
└──────────────┘
       │
       └─► Check for: monitoring_task ❌
           Not found → return "Unknown"

CORRECT:
┌──────────────┐
│ Health       │
│ Monitor      │──► Has attribute: monitor_task ✅
│ Object       │
└──────────────┘
       │
       └─► Check for: monitor_task ✅
           Found → return "Running"
```

### Service Restart Failure

```
SYMPTOM: Service won't restart after manual stop
═══════════════════════════════════════════════════

Sequence:
1. Stop Service ──► Success ✅
2. Start Service ──► Failed ❌

Error: "Service already running"
But status shows: "Stopped"

DIAGNOSIS:
┌────────────────────────────────────────┐
│ Orphaned Process Still Running         │
│                                        │
│ Process tree:                          │
│ python (parent) ✅ Stopped             │
│ └─ service_worker (child) ❌ Running   │
│                                        │
│ Parent stopped but child still active  │
└────────────────────────────────────────┘

SOLUTION:
1. Check for orphaned processes:

   Windows:
   tasklist | findstr python

   Linux/Mac:
   ps aux | grep python

2. Kill orphaned processes:

   Windows:
   taskkill /PID <process_id> /F

   Linux/Mac:
   kill -9 <process_id>

3. Restart service:
   Should now start successfully ✅
```

---

## 🎯 Quick Reference: Common Issues

### Issue Decision Tree

```
┌─────────────────────────────────────────┐
│ What's Your Problem?                    │
└─────────────┬───────────────────────────┘
              │
    ┌─────────┼─────────┐
    │                   │
    ▼                   ▼
┌──────────┐      ┌──────────┐
│ Server   │      │ Upload   │
│ Frozen?  │      │ Failed?  │
└────┬─────┘      └────┬─────┘
     │                 │
     ▼                 ▼
  Midnight?       File Type?
  ├─ Yes → Log Rotation Issue
  └─ No → Check Performance
              │
              ▼
         Slow Requests?
         ├─ Yes → Queue Bottleneck
         └─ No → Check Logs

    ┌──────────┐
    │  404     │
    │ Errors?  │
    └────┬─────┘
         │
         ▼
    Check Endpoint
    ├─ /api/log-config/statistics
    │  └─ Should return log counts
    └─ /api/verticals/active
       └─ Should return active vertical
```

### Status Indicators

```
┌─────────────────────────────────────────┐
│ Quick Status Check                      │
└─────────────────────────────────────────┘

🟢 All Green   = System Healthy ✅
🟡 Some Yellow = Minor Issues ⚠️
🔴 Any Red     = Critical Issue ❌

Dashboard Checks:
├─ Services Status     🟢
├─ Active Verticals    🟢
├─ Recent Errors       🟢 (count: 0)
├─ System Resources    🟢 (CPU <80%)
└─ Log Statistics      🟢 (files found)

If any red:
1. Check error logs immediately
2. Review recent changes
3. Check system resources
4. Consider restart if needed
```

---

**Last Updated:** December 5, 2025  
**Maintained By:** Development Team  
**For Urgent Issues:** Check error logs first
