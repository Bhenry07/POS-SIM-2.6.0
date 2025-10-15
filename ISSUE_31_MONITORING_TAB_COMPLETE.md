# Issue #31: Monitoring Tab - Implementation Complete

## Summary

Successfully implemented the System Monitoring tab in the Debug Console with real-time system metrics, health checks, and process monitoring capabilities.

## Date

2025-06-XX

## Features Implemented

### 1. System Metrics Dashboard (6 Metric Cards)

- **CPU Usage Card**

  - Real-time CPU percentage with gradient background (blue)
  - Core count display
  - Visual progress bar

- **Memory Card**

  - Memory usage percentage with gradient background (teal)
  - Used/Total GB display
  - Visual progress bar

- **Disk Usage Card**

  - Disk usage percentage with gradient background (yellow)
  - Used/Total GB display
  - Visual progress bar

- **Network Card**

  - Total bytes sent/received with gradient background (purple)
  - Upload and download statistics

- **Processes Card**

  - Total process count with gradient background (red)
  - Running vs sleeping process breakdown

- **System Health Card**
  - Healthy service count display (dark gradient)
  - Summary of any unhealthy services

### 2. Process Filter Toggle

- **All Button**: Shows top 50 system processes sorted by CPU/memory
- **App Button**: Filters to show only application processes:
  - python, uvicorn, mediamtx, ffmpeg, ffprobe, node
- Visual feedback with gradient backgrounds on active filter
- Automatically refreshes process list when toggled

### 3. Manual Refresh Button

- Refreshes all monitoring data with one click
- Updates system metrics, health checks, and process list
- Shows loading state during refresh
- Adds debug log entry on completion

### 4. Auto-Refresh Toggle

- **Start**: Enables automatic refresh every 5 seconds
- **Stop**: Disables automatic refresh
- Visual feedback (play/stop icon and color change)
- Performs immediate refresh when started
- **NO countdown timer** (as requested by user)
- Adds debug log entries on start/stop

### 5. Service Health Checks

- Displays status of critical services:
  - FastAPI Server
  - Database Connection
  - File System Access
  - Target Host Connectivity
- Visual indicators (green checkmark or red X)
- Response time display for each check
- Color-coded status cards

### 6. Process Table

- Scrollable table (max-height: 400px)
- Columns: PID, Process Name, User, Status, CPU %, Memory %
- Sortable by: CPU, Memory, Name, PID
- Manual filter input for process name search
- Theme-aware styling (dark mode)
- Running/sleeping status badges

## Backend API Endpoints (Previously Added)

### GET /api/debug/monitoring/system-metrics

Returns comprehensive system metrics:

```json
{
  "cpu": {"percent": 25.5, "count": 8},
  "memory": {"total": ..., "available": ..., "percent": 50.0, "used": ...},
  "disk": {"total": ..., "used": ..., "free": ..., "percent": 50.0},
  "network": {"bytes_sent": ..., "bytes_recv": ...},
  "processes": {"total": 150, "running": 5, "sleeping": 145}
}
```

### GET /api/debug/monitoring/processes

Returns process list with filtering and sorting:

- Query parameters: `sort_by`, `limit`, `filter`
- Returns: PID, name, username, status, CPU%, memory%

### GET /api/debug/monitoring/health-checks

Returns health status of critical services:

- Each check includes: name, status, message, response_time_ms
- Services checked: server, database, filesystem, network

## JavaScript Functions Implemented

1. **loadSystemMetrics()** - Fetches and displays system metrics in cards
2. **loadHealthChecks()** - Fetches and displays service health status
3. **loadProcessList()** - Fetches and displays process table with current filters
4. **refreshMonitoring()** - Refreshes all monitoring data
5. **toggleAutoRefresh()** - Starts/stops 5-second auto-refresh interval
6. **setProcessFilter(filter)** - Switches between 'all' and 'app' process views
7. **formatBytes(bytes)** - Helper function to format byte values

## Design Features

### Visual Design

- Gradient backgrounds on metric cards (different color per metric)
- Dark theme consistent with debug console
- Responsive grid layout (Bootstrap)
- Icon-based visual hierarchy
- Color-coded health status indicators

### User Experience

- **NO auto-load on tab open** (as requested)
- **NO countdown timer** (as requested)
- Manual control through Refresh button
- Optional Auto-Refresh with 5-second interval
- Process filtering for focused monitoring
- Smooth transitions and visual feedback

### Technical Implementation

- Uses CSS variables for theming (--text-primary, --card-bg, etc.)
- Async/await for API calls
- Error handling with console logging
- Progress bars with smooth transitions
- Scrollable containers for large datasets

## Files Modified

### app/templates/pages/debug.html

- **Lines 1065-1303**: Added complete monitoring section HTML
  - 6 metric cards with gradients
  - All/App filter buttons
  - Refresh and Auto-Refresh buttons
  - Service health checks display
  - Process table with filters
- **Lines 2620-2857**: Added monitoring JavaScript functions
  - All data loading functions
  - Refresh and auto-refresh logic
  - Process filter toggling
  - Helper utilities

### app/routers/debug.py (Previously Added)

- Added 3 monitoring endpoints after traceroute tool
- Uses psutil library for system metrics
- Implements process filtering and sorting
- Health check logic for multiple services

## Testing Notes

### Prerequisites

- Server must be running on port 8090
- User must be authenticated (login required)
- psutil==5.9.8 must be installed

### Test Scenarios

1. **Manual Refresh**: Click Refresh button, verify all data updates
2. **Auto-Refresh**: Toggle on, verify data updates every 5 seconds, toggle off
3. **All Filter**: Click All button, verify top 50 processes displayed
4. **App Filter**: Click App button, verify only app processes shown
5. **Process Sort**: Change sort dropdown, verify table reorders
6. **Process Filter**: Type process name, verify table filters
7. **Health Checks**: Verify all 4 services show status
8. **Metric Cards**: Verify all 6 cards display real data

### Expected Behavior

- Monitoring tab does NOT auto-load data when opened
- User must click Refresh or Auto-Refresh to load data
- No countdown timer displayed during auto-refresh
- All/App filter only affects process table
- Process table scrolls when more than ~10 processes
- Theme colors apply consistently

## Dependencies

- psutil==5.9.8 (system metrics)
- aiohttp==3.10.5 (HTTP testing)
- Bootstrap 5 (UI framework)
- Bootstrap Icons (icon fonts)

## Known Limitations

- Auto-refresh interval fixed at 5 seconds (no user configuration)
- Process table limited to top 50 processes
- Network metrics show cumulative since boot (not per-second rate)
- Disk metrics show primary drive only

## Future Enhancements (Out of Scope)

- Configurable auto-refresh interval
- Historical data charts/graphs
- Export monitoring data to CSV
- Alert thresholds for metrics
- Real-time per-second network rates
- Multiple disk monitoring

## Completion Status

✅ Issue #31: Monitoring Tab - **COMPLETE**

### What Was Implemented

- Real-time system monitoring metrics
- Manual refresh functionality
- Auto-refresh toggle (5-second interval)
- All/App process filter
- Service health checks
- Scrollable process table
- Dark theme styling

### What Was Excluded (Per User Request)

- ❌ Auto-load when tab opens
- ❌ Countdown timer display
- ❌ Auto-initialization on page load

## Next Steps

1. Test monitoring tab in live environment
2. Verify all metrics display correctly
3. Proceed to Issue #32: Transaction Audit Tab
4. Proceed to Issue #33: System Logs Tab

---

## Technical Notes for Maintenance

### Adding New Metrics

1. Update backend endpoint in `debug.py` to include new metric
2. Add new metric card in HTML (follow existing gradient pattern)
3. Update `loadSystemMetrics()` function to populate new card

### Modifying Auto-Refresh Interval

Change line in `toggleAutoRefresh()`:

```javascript
monitoringAutoRefreshInterval = setInterval(() => {
  refreshMonitoring();
}, 5000); // Change 5000 to desired milliseconds
```

### Adding New Health Checks

1. Update `health-checks` endpoint in `debug.py`
2. Health check list will automatically display new checks

### Customizing Process Filters

Modify filter string in `loadProcessList()`:

```javascript
url += "&filter=python,uvicorn,mediamtx,ffmpeg,ffprobe,node";
// Add or remove process names as needed
```
