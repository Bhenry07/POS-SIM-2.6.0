# Critical Issues - TODO List

## 1. Stream Blocking Issue - URGENT

### Problem

RTSP video streams do NOT play when the web server is running. Video only starts working immediately after closing the web server terminal.

## 2. Terminal Start Endpoint 404 Error - HIGH

### Problem

Start All button fails with 404 errors when trying to start retail terminals.

### Error Message

```
Failed to load resource: the server responded with a status of 404 (Not Found)
Error starting terminal FL001Register1: SyntaxError: Unexpected token '<', "<!DOCTYPE "... is not valid JSON
```

### Technical Details

- Endpoint: `/api/terminals/{vertical_type}/{terminal_id}/start`
- Router: `terminal_control.py` is registered in `main.py` line 184
- Issue: Server returns HTML 404 page instead of processing the POST request
- Workaround: Restart server with `stop_all.ps1` then `start_all.ps1`

### Investigation Needed

- Check if router registration is correct
- Verify endpoint path matches frontend calls
- Check for import errors or route conflicts
- Test with individual terminal starts vs Start All button

---

# Stream Blocking Issue Details

## Symptoms

1. Start web server → Start MediaMTX → Start terminal stream
2. ffmpeg process starts but video doesn't play
3. Close web server terminal
4. Video instantly starts playing

## Root Cause Analysis

The web server is blocking ffmpeg from connecting to MediaMTX. Possible causes investigated:

### 1. Threading Lock Contention ✅ FIXED (Didn't solve issue)

- **Problem**: `rtsp_streamer.py` held `threading.Lock` during subprocess creation and I/O
- **Fix Applied**: Moved lock to only protect dictionary operations
- **Result**: Still blocks

### 2. Status Polling Blocking Event Loop ✅ FIXED (Didn't solve issue)

- **Problem**: `list_streams()` called synchronously in async endpoint, blocking every 3 seconds
- **Fix Applied**: Wrapped in `loop.run_in_executor()` to run in thread pool
- **Result**: Still blocks

### 3. Possible Remaining Issues ❌ NOT INVESTIGATED

- **Port/Network contention**: Web server and ffmpeg competing for network resources
- **File handle exhaustion**: Too many open log files (16 terminals = 16 open files)
- **Process limit**: Windows process/thread limits being hit
- **MediaMTX connection limit**: Server not handling multiple simultaneous connections
- **CPU starvation**: Web server consuming too many resources

## Technical Details

### Files Modified

- `app/services/rtsp_streamer.py` (lines 61-90, 87-180)
  - Lock minimized in `list_streams()`
  - Lock minimized in `start_stream()`
- `app/routers/vertical_control.py` (line 228)
  - Added `run_in_executor` for `list_streams()` call
- `app/services/service_manager.py` (lines 218-247)
  - Added `_check_port_listening()` method
  - Added `port_listening` field to MediaMTX status
- `app/templates/pages/multi-vertical-management.html` (lines 1156-1171)
  - Added MediaMTX port listening check before allowing terminal starts

### Debug Evidence

From `Logs/Debug Logs/debug_middleware.log`:

```
Slow request: GET /api/verticals/banking/streams/status took 3-21 seconds
```

From `Logs/RTSP Logs/*.log`:

```
Resumed reading at pts X with rate 1.050 after a lag of 84-86s
```

This shows massive ffmpeg lag (84+ seconds) when trying to stream.

## Workaround

Use `start_all.ps1` which starts MediaMTX first, waits for port 8554, then starts web server. This timing separation prevents the blocking issue.

## Recommended Next Steps

1. **Test resource limits**:

   - Monitor CPU/memory usage during stream start
   - Check Windows handle count: `Get-Process python | Select-Object HandleCount`
   - Test with only 1-2 streams instead of 16

2. **Test network contention**:

   - Run `netstat -ano | findstr 8554` to see MediaMTX connections
   - Check if ffmpeg connections are in `ESTABLISHED` or `CLOSE_WAIT` state

3. **Add diagnostic logging**:

   - Log exact timing when ffmpeg starts and when MediaMTX accepts connection
   - Add connection tracking in MediaMTX logs

4. **Consider architecture change**:

   - Run MediaMTX in separate process group
   - Use process isolation/sandboxing
   - Move to async subprocess management instead of threading

5. **Test with minimal web server**:
   - Disable all middleware temporarily
   - Disable status polling
   - See if streams work with bare uvicorn server

## Priority

**HIGH** - This blocks the primary use case of managing streams via the web UI. Users currently must use `start_all.ps1` script instead of the Services page.

## Related Issues

- Start/Stop All buttons work correctly (MediaMTX validation added)
- Individual terminal start buttons work correctly (MediaMTX validation added)
- Streams work perfectly when using `start_all.ps1`

## Date Created

2025-11-24

## Status

OPEN - Needs deeper investigation into process/network interaction
