# Midnight Freeze Issue - Root Cause Analysis

## Problem
The application stops responding at exactly 12:00 AM (midnight) every night. RTSP streams continue running, but the web server and transaction processing freeze.

## Root Causes Identified

### 1. **APScheduler Misfire Grace Time (PRIMARY SUSPECT)**
**Location:** `app/services/automation/scheduler.py`

**Problem:**
- Configured with `misfire_grace_time=1` (1 second)
- This is extremely aggressive and can cause APScheduler to try catching up on jobs at midnight
- APScheduler's internal thread may block checking for missed jobs when the date changes

**Fix Applied:**
- Changed `misfire_grace_time` to `None` (don't catch up on missed jobs)
- Added `ThreadPoolExecutor` with `max_workers=3` to prevent blocking
- Reduced APScheduler logging to WARNING level to reduce I/O overhead

### 2. **Stats Collector Date Check Lock Contention (SECONDARY)**
**Location:** `app/services/debug/stats_collector.py`

**Problem:**
- `_check_daily_reset()` is called on EVERY transaction (potentially 100s per second)
- At midnight when date changes, multiple threads hit the lock simultaneously
- Creates a stampede effect where hundreds of threads are waiting for the same lock

**Fix Applied:**
- Implemented double-check locking pattern (check before lock, then check after lock)
- Early return if no reset needed (avoids unnecessary lock acquisition)
- Enhanced logging to track when reset happens

### 3. **Insufficient Logging Around Midnight**
**Problem:**
- No way to diagnose what's happening at midnight
- Logs don't capture the exact sequence of events

**Fix Applied:**
- Created dedicated midnight diagnostic logger (`app/utils/midnight_logger.py`)
- Logs only active between 23:45 and 00:15 to avoid log spam
- Captures system state (thread counts, event loop status)
- Integrated into health monitor's midnight check loop

## Changes Made

### Files Modified:
1. **app/services/automation/scheduler.py**
   - Changed misfire_grace_time from 1 to None
   - Added ThreadPoolExecutor with 3 workers
   - Reduced APScheduler log level to WARNING

2. **app/services/debug/stats_collector.py**
   - Implemented double-check locking pattern
   - Early return optimization
   - Enhanced logging for date changes

3. **app/services/health_monitor.py**
   - Integrated midnight diagnostic logging
   - More detailed logging around midnight transition
   - System state logging every 30 seconds near midnight

### Files Created:
1. **app/utils/midnight_logger.py**
   - Dedicated logger for midnight diagnostics
   - Writes to `logs/midnight_diagnostics.log`
   - Only logs between 23:45 and 00:15

## Testing

### Next Midnight (Automatic Test)
1. The server will run through midnight with enhanced logging
2. Check these logs after 00:15:
   - `logs/midnight_diagnostics.log` - Detailed midnight events
   - `logs/pos_sim_ui.log` - Main application log
   - Look for:
     - "MIDNIGHT CROSSING DETECTED" message
     - "MIDNIGHT TRANSITION COMPLETE" message
     - Any errors or warnings during transition

### Manual Simulation Test
Run this test to simulate midnight conditions:
```bash
python test_midnight_simulation.py
```

## What to Look For

### Signs of Success:
- Logs show "MIDNIGHT TRANSITION COMPLETE: System still responsive"
- Web server continues accepting requests at 00:01
- Transactions continue processing after midnight
- No ERROR level logs in midnight_diagnostics.log

### Signs of Failure:
- Logs stop at exactly 00:00
- "HEARTBEAT_FAILED" in midnight_diagnostics.log
- Server becomes unresponsive
- Lock contention errors in stats_collector

## Additional Recommendations

### If Problem Persists:
1. **Check Windows Task Scheduler**
   - Look for tasks that run at midnight
   - Disable any non-essential midnight tasks

2. **Disable APScheduler Temporarily**
   - Comment out `scheduler.start()` in `app/main.py` line 785
   - If server works through midnight, APScheduler is confirmed culprit

3. **Increase Health Check Frequency**
   - Change `await asyncio.sleep(30)` to `await asyncio.sleep(10)` in health_monitor.py
   - More frequent monitoring around midnight

4. **Check System Resources**
   - Monitor CPU/memory usage around midnight
   - Check if antivirus or backup software runs at midnight

## Prevention

### Implemented Safeguards:
1. ✅ APScheduler configured to not catch up on missed jobs
2. ✅ Thread pool limits to prevent resource exhaustion
3. ✅ Double-check locking to reduce contention
4. ✅ Enhanced logging for diagnostics
5. ✅ Health monitor actively checks system at midnight

### Future Improvements:
- [ ] Add circuit breaker pattern for failing components
- [ ] Implement graceful degradation if scheduler fails
- [ ] Add automatic recovery mechanism
- [ ] Create dashboard alert for midnight failures

## Expected Behavior After Fix

At midnight (00:00:00):
1. Date change detected by health monitor ✓
2. Stats collector resets daily counters (single thread) ✓
3. APScheduler internal check (non-blocking) ✓
4. Heartbeat updated successfully ✓
5. Transaction processing continues uninterrupted ✓
6. RTSP streams continue streaming ✓
7. Web server continues accepting connections ✓

## Monitoring

Check logs daily at 00:15 to ensure:
- `midnight_diagnostics.log` shows successful transition
- No ERROR entries between 23:45 and 00:15
- All components report healthy after midnight

**Last Updated:** 2025-12-15
**Status:** Fixes applied, awaiting next midnight for validation
