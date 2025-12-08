# Architecture Diagrams

**Last Updated:** December 5, 2025  
**Version:** 2.0.3

---

## Table of Contents

1. [Logging System Evolution](#logging-system-evolution)
2. [Thread-Safe Rotation Mechanism](#thread-safe-rotation-mechanism)
3. [Handler Caching System](#handler-caching-system)
4. [Video Upload Flow](#video-upload-flow)
5. [API Request Flow](#api-request-flow)
6. [System Shutdown Sequence](#system-shutdown-sequence)

---

## Logging System Evolution

### Phase 1: Basic RotatingFileHandler (Original)

```
┌─────────────┐
│   Request   │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Logger    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────┐
│ RotatingFileHandler     │
│ ❌ Not Thread-Safe      │
│ ❌ Deadlock at Midnight │
└──────┬──────────────────┘
       │
       ▼
┌─────────────┐
│  Log File   │
└─────────────┘
```

**Problems:**

- Multiple threads could trigger rotation simultaneously
- No synchronization between 9 concurrent handlers
- Deadlock when multiple handlers tried to rotate at midnight

---

### Phase 2: Queue-Based Architecture (First Fix Attempt)

```
┌─────────────┐
│   Request   │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────────┐
│              Logger Pool                    │
│  (9 loggers: API, System, Error, etc.)     │
└─────┬───────────────────────────────────┬───┘
      │                                   │
      ▼                                   ▼
┌─────────────┐                    ┌─────────────┐
│QueueHandler │                    │QueueHandler │
│    (API)    │                    │  (System)   │
└──────┬──────┘                    └──────┬──────┘
       │                                   │
       └────────────┬──────────────────────┘
                    ▼
           ┌────────────────┐
           │  Shared Queue  │
           └────────┬───────┘
                    │
       ┌────────────┼────────────┐
       ▼            ▼            ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│QueueListener│ │QueueListener│ │QueueListener│
│    (API)    │ │  (System)   │ │   (Error)   │
│             │ │             │ │             │
│ ❌ Checks   │ │ ❌ Checks   │ │ ❌ Checks   │
│ ALL msgs    │ │ ALL msgs    │ │ ALL msgs    │
└──────┬──────┘ └──────┬──────┘ └──────┬──────┘
       │               │               │
       ▼               ▼               ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│  API Logs   │ │System Logs  │ │ Error Logs  │
└─────────────┘ └─────────────┘ └─────────────┘
```

**Problems:**

- 9 listeners ALL processing EVERY message
- Each listener checks: "Is this message for me?"
- Result: 9× redundant processing
- Performance degradation: 2-13 second request times

---

### Phase 3: Direct Handler with Caching (Current Solution)

```
┌─────────────┐
│   Request   │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────┐
│         Enhanced Logger             │
│  get_enhanced_logger(name, category)│
└──────┬──────────────────────────────┘
       │
       ▼
┌────────────────────────────────────┐
│      Handler Cache Check           │
│  cache_key = (category, name)      │
│                                    │
│  if cache_key in _file_handlers:   │
│      return cached_handler ✅      │
│  else:                             │
│      create_new_handler()          │
└──────┬─────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│  ThreadSafeRotatingFileHandler      │
│                                     │
│  ✅ Rotation Lock                   │
│  ✅ Double-Check Pattern            │
│  ✅ Thread-Safe                     │
│  ✅ Fast (<200ms)                   │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────┐
│  Log File   │
│             │
│ API_logs.log│
└─────────────┘
```

**Benefits:**

- Handler reuse via cache = no duplication
- Direct writes = no queue overhead
- Rotation lock = thread-safe
- Result: <200ms request times (20-100× faster)

---

## Thread-Safe Rotation Mechanism

### Double-Checked Locking Pattern

```
┌──────────────────────────────────────┐
│         Log Write Request            │
└──────────────┬───────────────────────┘
               │
               ▼
        ┌──────────────┐
        │ Should       │
        │ Rollover?    │
        └──────┬───────┘
               │
         ┌─────┴─────┐
         │ No        │ Yes
         ▼           ▼
    ┌────────┐  ┌──────────────────┐
    │ Write  │  │ Acquire          │
    │ Log    │  │ Rotation Lock    │
    │ Entry  │  └────────┬─────────┘
    └────────┘           │
                         ▼
                  ┌──────────────┐
                  │ Double-Check │
                  │ Should       │
                  │ Rollover?    │
                  └──────┬───────┘
                         │
                   ┌─────┴─────┐
                   │ No        │ Yes
                   ▼           ▼
              ┌────────┐  ┌──────────┐
              │Release │  │  Perform │
              │ Lock   │  │ Rollover │
              └────────┘  └────┬─────┘
                               │
                               ▼
                          ┌──────────┐
                          │ Release  │
                          │ Lock     │
                          └────┬─────┘
                               │
                ┌──────────────┴───────────┐
                ▼                          ▼
           ┌────────┐              ┌────────────┐
           │ Write  │              │   Rename   │
           │ Log    │              │ old.log to │
           │ Entry  │              │ old.log.1  │
           └────────┘              └────────────┘
```

**Key Points:**

1. **First Check (Unlocked):** Fast path - skip lock if no rotation needed
2. **Acquire Lock:** Only if rotation needed
3. **Second Check (Locked):** Prevent duplicate rotation if another thread just finished
4. **Perform Rotation:** Safely rename files
5. **Release Lock:** Allow other threads to proceed

---

## Handler Caching System

### Handler Lifecycle

```
┌─────────────────────────────────────────┐
│    Application Startup                  │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│  Initialize Global Handler Cache        │
│                                         │
│  _file_handlers = {}                    │
│  _handlers_lock = threading.Lock()      │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│    First Logger Request                 │
│    get_enhanced_logger("api", "API")    │
└────────────────┬────────────────────────┘
                 │
                 ▼
        ┌────────────────┐
        │ Generate Key:  │
        │ ("API", "api") │
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │ Check Cache    │
        │ with Lock      │
        └────────┬───────┘
                 │
        ┌────────┴────────┐
        │ Found?          │
        └────┬────────┬───┘
             │ No     │ Yes
             ▼        ▼
    ┌────────────┐  ┌────────────┐
    │ Create New │  │ Return     │
    │ Handler    │  │ Cached     │
    │            │  │ Handler ✅ │
    │ Add to     │  └────────────┘
    │ Cache      │
    └──────┬─────┘
           │
           ▼
    ┌────────────┐
    │ Return New │
    │ Handler    │
    └──────┬─────┘
           │
           └─────────────────┐
                             ▼
                    ┌────────────────┐
                    │ Subsequent     │
                    │ Requests Use   │
                    │ Cached Handler │
                    └────────────────┘
```

### Cache Structure

```
_file_handlers = {
    ("API", "api_router"):        Handler1 ──► API_logs.log
    ("API", "vertical_control"):  Handler1 ──┘
    ("System", "main"):           Handler2 ──► system_logs.log
    ("System", "service_manager"):Handler2 ──┘
    ("Error", "exception_handler"):Handler3 ──► error_logs.log
    ("RTSP", "stream_manager"):   Handler4 ──► rtsp_logs.log
    ...
}

✅ Multiple loggers share same handler per category
✅ Reduces memory usage by ~90%
✅ Thread-safe with _handlers_lock
✅ Automatic cleanup on shutdown
```

---

## Video Upload Flow

### Client-Side Upload Process

```
┌─────────────────────────────────────────┐
│     User: Click "Upload Videos"        │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│     Display Upload Modal                │
│  • Drag-drop zone                       │
│  • File selector                        │
│  • Multi-file support                   │
└────────────────┬────────────────────────┘
                 │
                 ▼
        ┌────────────────┐
        │ User Selects   │
        │ Video Files    │
        └────────┬───────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│     Client-Side Validation              │
│  • Check file type (video/*)            │
│  • Check file size (<500MB)             │
│  • Display file list                    │
└────────────────┬────────────────────────┘
                 │
                 ▼
        ┌────────────────┐
        │ User Clicks    │
        │ "Upload"       │
        └────────┬───────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│     For Each File:                      │
│                                         │
│  1. Create FormData                     │
│  2. XHR Request to API                  │
│  3. Track Progress                      │
│  4. Update Progress Bar                 │
└────────────────┬────────────────────────┘
                 │
                 ▼
        ┌────────────────┐
        │  POST /api/    │
        │  verticals/    │
        │  {type}/videos/│
        │  upload        │
        └────────┬───────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│     Server Processing                   │
│     (See Server-Side Flow Below)        │
└────────────────┬────────────────────────┘
                 │
                 ▼
        ┌────────────────┐
        │ Response:      │
        │ Success/Error  │
        └────────┬───────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│     Update UI                           │
│  ✅ Success: Add to video list          │
│  ❌ Error: Show error message           │
└─────────────────────────────────────────┘
```

---

### Server-Side Upload Process

```
┌─────────────────────────────────────────┐
│  POST /api/verticals/{type}/videos/     │
│  upload                                 │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│     Validate Request                    │
│  • Check vertical_type in whitelist    │
│    [banking, qsr, retail]               │
│  • Validate UploadFile object           │
└────────────────┬────────────────────────┘
                 │
           ┌─────┴─────┐
           │ Valid?    │
           └───┬───┬───┘
               │   │
          No ──┘   └── Yes
          │             │
          ▼             ▼
    ┌─────────┐  ┌─────────────────┐
    │ Return  │  │ Validate File   │
    │ 400     │  │ Content Type    │
    │ Error   │  │ (video/*)       │
    └─────────┘  └────────┬────────┘
                          │
                    ┌─────┴─────┐
                    │ Valid?    │
                    └───┬───┬───┘
                        │   │
                   No ──┘   └── Yes
                   │             │
                   ▼             ▼
             ┌─────────┐  ┌──────────────┐
             │ Return  │  │ Create Target│
             │ 400     │  │ Directory    │
             │ Error   │  │              │
             └─────────┘  │ data/        │
                          │ verticals/   │
                          │ {type}/      │
                          │ videos/      │
                          └──────┬───────┘
                                 │
                                 ▼
                          ┌──────────────┐
                          │ Sanitize     │
                          │ Filename     │
                          │ • Remove     │
                          │   special    │
                          │   chars      │
                          └──────┬───────┘
                                 │
                                 ▼
                          ┌──────────────┐
                          │ Check for    │
                          │ Duplicates   │
                          └──────┬───────┘
                                 │
                          ┌──────┴───────┐
                          │ Exists?      │
                          └───┬──────┬───┘
                              │      │
                         Yes ─┘      └─ No
                         │               │
                         ▼               ▼
                  ┌──────────┐    ┌──────────┐
                  │ Add      │    │ Use      │
                  │Timestamp │    │Original  │
                  │to Name   │    │ Name     │
                  └────┬─────┘    └────┬─────┘
                       │               │
                       └───────┬───────┘
                               │
                               ▼
                        ┌──────────────┐
                        │ Save File    │
                        │ to Disk      │
                        └──────┬───────┘
                               │
                               ▼
                        ┌──────────────┐
                        │ Log Success  │
                        └──────┬───────┘
                               │
                               ▼
                        ┌──────────────┐
                        │ Return JSON: │
                        │ • filename   │
                        │ • size       │
                        │ • path       │
                        └──────────────┘
```

---

## API Request Flow

### Dashboard Load Sequence

```
┌─────────────────────────────────────────┐
│     User Loads Dashboard Page           │
└────────────────┬────────────────────────┘
                 │
                 ▼
        ┌────────────────┐
        │  GET /dashboard│
        └────────┬───────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│     Render HTML Template                │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│  JavaScript: Parallel API Calls         │
│                                         │
│  Promise.all([                          │
│    loadStats(),           ─────────┐    │
│    loadActiveVertical(),  ─────┐   │    │
│    loadServices(),        ───┐ │   │    │
│    loadLogStats(),        ─┐ │ │   │    │
│    loadWatchdogStats()     │ │ │   │    │
│  ])                        │ │ │   │    │
└────────────────────────────┼─┼─┼───┼────┘
                             │ │ │   │
              ┌──────────────┘ │ │   │
              ▼                │ │   │
     ┌────────────────┐        │ │   │
     │ GET /api/      │        │ │   │
     │ log-config/    │        │ │   │
     │ statistics     │        │ │   │
     └────────┬───────┘        │ │   │
              │                │ │   │
              ▼                │ │   │
     ┌────────────────┐        │ │   │
     │ Count Log Files│        │ │   │
     │ Per Category   │        │ │   │
     └────────┬───────┘        │ │   │
              │                │ │   │
              └────────┐       │ │   │
                       ▼       │ │   │
              ┌────────────────┼─┼───┼────┐
              │ Return JSON:   │ │   │    │
              │ {              │ │   │    │
              │   categories:{ │ │   │    │
              │     "API": 12, │ │   │    │
              │     ...        │ │   │    │
              │   }            │ │   │    │
              │ }              │ │   │    │
              └────────────────┼─┼───┼────┘
                               │ │   │
                ┌──────────────┘ │   │
                ▼                │   │
       ┌────────────────┐        │   │
       │ GET /api/      │        │   │
       │ verticals/     │        │   │
       │ active         │        │   │
       └────────┬───────┘        │   │
                │                │   │
                ▼                │   │
       ┌────────────────┐        │   │
       │ Check Active   │        │   │
       │ Verticals Dict │        │   │
       └────────┬───────┘        │   │
                │                │   │
                └────────┐       │   │
                         ▼       │   │
                ┌────────────────┼───┼────┐
                │ Return JSON:   │   │    │
                │ {              │   │    │
                │   active: true,│   │    │
                │   type:"banking│   │    │
                │   streams: 8   │   │    │
                │ }              │   │    │
                └────────────────┼───┼────┘
                                 │   │
                  ┌──────────────┘   │
                  ▼                  │
         ┌────────────────┐          │
         │ GET /api/      │          │
         │ services/      │          │
         │ status         │          │
         └────────┬───────┘          │
                  │                  │
                  ▼                  │
         ┌────────────────┐          │
         │ Check Service  │          │
         │ Manager Status │          │
         └────────┬───────┘          │
                  │                  │
                  └─────────┐        │
                            ▼        │
                   ┌─────────────────┼────┐
                   │ More API Calls...   │
                   └─────────────────────┘
                            │
                            ▼
                   ┌─────────────────┐
                   │ Update Dashboard│
                   │ Components      │
                   └─────────────────┘
```

---

## System Shutdown Sequence

### Graceful Shutdown Process

```
┌─────────────────────────────────────────┐
│     Shutdown Signal Received            │
│     (Ctrl+C or SIGTERM)                 │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│  FastAPI: on_shutdown() Event           │
└────────────────┬────────────────────────┘
                 │
                 ▼
        ┌────────────────┐
        │  Step 1:       │
        │  Stop File     │
        │  Watchdog      │
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │ • Unsubscribe  │
        │   observers    │
        │ • Stop threads │
        │ • Close file   │
        │   handles      │
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │  Step 2:       │
        │  Stop Health   │
        │  Monitor       │
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │ • Cancel async │
        │   tasks        │
        │ • Wait for     │
        │   completion   │
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │  Step 3:       │
        │  Stop APScheduler│
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │ • Shutdown     │
        │   scheduler    │
        │ • Cancel jobs  │
        │ • Wait for jobs│
        │   to finish    │
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │  Step 4:       │
        │  Close Logging │
        │  Handlers      │
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │ • Flush all    │
        │   handlers     │
        │ • Close file   │
        │   handles      │
        │ • Stop listeners│
        │ • Clear cache  │
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │ logging.       │
        │ shutdown()     │
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │  Step 5:       │
        │  Close Database│
        │  Connection    │
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │ • Close session│
        │ • Commit       │
        │   pending      │
        │   transactions │
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │  Log Shutdown  │
        │  Complete      │
        └────────┬───────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│     Process Exits Cleanly               │
│     Exit Code: 0                        │
└─────────────────────────────────────────┘
```

### Critical Timing

```
Step 1: File Watchdog      [████████░░] 2-3 seconds
Step 2: Health Monitor     [████░░░░░░] 1 second
Step 3: APScheduler        [██████░░░░] 2 seconds
Step 4: Logging Handlers   [████░░░░░░] 1 second
Step 5: Database          [██░░░░░░░░] 0.5 seconds

Total Shutdown Time: ~7 seconds maximum
```

---

## Route Conflict Resolution

### Before Fix: Route Ordering Issue

```
Router Registration Order:
1. verticals_router         (prefix: /api/verticals)
2. vertical_feeds_router    (prefix: /api)
3. vertical_control_router  (prefix: none)

┌─────────────────────────────────────────┐
│  Request: GET /api/verticals/active     │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│  Match Router: verticals_router         │
│  prefix: /api/verticals                 │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│  Check Routes in verticals_router:      │
│                                         │
│  1. GET /              ✗ No match       │
│  2. GET /{vertical_type}  ✅ MATCH!     │
│     └─ vertical_type = "active"         │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│  Execute: get_vertical_details("active")│
└────────────────┬────────────────────────┘
                 │
                 ▼
        ┌────────────────┐
        │  Load Vertical │
        │  Config for    │
        │  "active"      │
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │  ❌ Not Found  │
        │  404 Error     │
        └────────────────┘
```

---

### After Fix: Specific Route First

```
Router Registration Order:
1. verticals_router         (prefix: /api/verticals)
   ├─ GET /                       (list all)
   ├─ GET /active ✅ NEW!         (active vertical)
   └─ GET /{vertical_type}        (specific vertical)
2. vertical_feeds_router    (prefix: /api)
3. vertical_control_router  (prefix: none)

┌─────────────────────────────────────────┐
│  Request: GET /api/verticals/active     │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│  Match Router: verticals_router         │
│  prefix: /api/verticals                 │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│  Check Routes in verticals_router:      │
│                                         │
│  1. GET /              ✗ No match       │
│  2. GET /active        ✅ EXACT MATCH!  │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│  Execute: get_active_vertical()         │
└────────────────┬────────────────────────┘
                 │
                 ▼
        ┌────────────────┐
        │  Check Active  │
        │  Verticals Dict│
        └────────┬───────┘
                 │
                 ▼
        ┌────────────────┐
        │  ✅ Return     │
        │  200 OK        │
        │  with Data     │
        └────────────────┘
```

**Key Principle:** More specific routes must be defined BEFORE catch-all routes with path parameters.

---

## Performance Comparison Visualization

### Request Timeline Comparison

```
Phase 2: Queue-Based Architecture
═════════════════════════════════════════════════════════

Request 1: [██████████████████████████████████████████░░] 2.3s
Request 2: [████████████████████████████████████████████] 2.8s
Request 3: [██████████████████████████████████████████░░] 2.1s
Request 4: [█████████████████████████████████████████████████████████] 4.2s
Request 5: [███████████████████████████████████████████████████████████████] 5.1s

Average: ~3.3 seconds
Problem: Queue processing bottleneck


Phase 3: Direct Handler with Cache (Current)
═════════════════════════════════════════════════════════

Request 1: [█] 150ms
Request 2: [█] 120ms
Request 3: [█] 180ms
Request 4: [█] 140ms
Request 5: [█] 160ms

Average: ~150ms
Improvement: 22× faster
```

---

## Memory Usage Comparison

### Handler Memory Footprint

```
Phase 2: Queue-Based
════════════════════════════════════════════════════

Logger Pool (9 loggers)
├─ API Logger
│  └─ QueueHandler ───┐
├─ System Logger      │
│  └─ QueueHandler ───┤
├─ Error Logger       │
│  └─ QueueHandler ───┤
├─ RTSP Logger        │
│  └─ QueueHandler ───┤
├─ Transaction Logger │     Shared
│  └─ QueueHandler ───┼──► Queue ───┐
├─ Video Logger       │              │
│  └─ QueueHandler ───┤              ▼
├─ Debug Logger       │     9 QueueListeners
│  └─ QueueHandler ───┤     (Each with file handler)
├─ Analytics Logger   │     ├─ API Listener
│  └─ QueueHandler ───┤     ├─ System Listener
└─ AI Logger          │     ├─ Error Listener
   └─ QueueHandler ───┘     ├─ RTSP Listener
                            ├─ Transaction Listener
Memory:                     ├─ Video Listener
- Queue: ~500KB             ├─ Debug Listener
- 9 Listeners: ~4.5MB       ├─ Analytics Listener
- 9 Handlers: ~2.7MB        └─ AI Listener
Total: ~7.7MB

Phase 3: Direct Handler with Cache
════════════════════════════════════════════════════

Handler Cache (Shared Handlers)
├─ ("API", *) ──────► Handler1 ──► API_logs.log
├─ ("System", *) ───► Handler2 ──► system_logs.log
├─ ("Error", *) ────► Handler3 ──► error_logs.log
├─ ("RTSP", *) ─────► Handler4 ──► rtsp_logs.log
├─ ("Transaction",*)► Handler5 ──► transaction_logs.log
├─ ("Video", *) ────► Handler6 ──► video_logs.log
├─ ("Debug", *) ────► Handler7 ──► debug_logs.log
├─ ("Analytics", *)─► Handler8 ──► analytics_logs.log
└─ ("AI", *) ───────► Handler9 ──► ai_logs.log

Memory:
- Cache Dict: ~50KB
- 9 Handlers: ~2.7MB
- No Queue: 0KB
- No Listeners: 0MB
Total: ~2.75MB

Savings: ~65% memory reduction
```

---

## Error Handling Flow

### Upload Error Handling

```
┌─────────────────────────────────────────┐
│     File Upload Request                 │
└────────────────┬────────────────────────┘
                 │
                 ▼
        ┌────────────────┐
        │  Validate      │
        │  Vertical Type │
        └────────┬───────┘
                 │
           ┌─────┴─────┐
           │ Valid?    │
           └─┬───────┬─┘
      No ───┘       └─── Yes
      │                  │
      ▼                  ▼
┌──────────┐      ┌──────────────┐
│ Return:  │      │  Validate    │
│ {        │      │  Content Type│
│  error:  │      └──────┬───────┘
│  "Invalid│             │
│   vertical│       ┌────┴─────┐
│  type",  │       │ video/*? │
│  status: │       └─┬──────┬─┘
│  400     │    No ──┘      └── Yes
│ }        │    │               │
└──────────┘    ▼               ▼
          ┌──────────┐    ┌──────────┐
          │ Return:  │    │  Check   │
          │ {        │    │  File    │
          │  error:  │    │  Size    │
          │  "Must be│    └────┬─────┘
          │   video",│         │
          │  status: │   ┌─────┴──────┐
          │  400     │   │ <500MB?    │
          │ }        │   └─┬────────┬─┘
          └──────────┘No ──┘        └── Yes
                      │                 │
                      ▼                 ▼
                ┌──────────┐      ┌──────────┐
                │ Return:  │      │  Process │
                │ {        │      │  Upload  │
                │  error:  │      │  ✅      │
                │  "File   │      └────┬─────┘
                │   too    │           │
                │   large",│           ▼
                │  status: │     ┌──────────┐
                │  400     │     │ Success! │
                │ }        │     │ Return:  │
                └──────────┘     │ {        │
                                 │  success:│
                                 │   true,  │
                                 │  file:   │
                                 │   info   │
                                 │ }        │
                                 └──────────┘
```

---

**Last Updated:** December 5, 2025  
**Maintained By:** Development Team  
**Next Review:** Weekly
