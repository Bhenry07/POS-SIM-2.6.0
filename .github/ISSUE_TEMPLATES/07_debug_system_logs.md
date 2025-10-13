---
name: Debug Console - System Logs Tab Implementation
about: Build System Logs tab with live log streaming and advanced filtering
title: "[FEATURE] Debug Console - System Logs Tab"
labels: feature, debug-console, march-horizon, high-priority
assignees: ""
---

## 📋 Issue Description

Implement a comprehensive System Logs tab in the Debug Console with live log streaming, advanced filtering, search, and log file viewing capabilities.

## 📋 Priority & Effort

- **Priority**: HIGH 🔴
- **Effort**: 6-8 hours
- **Epic**: March Horizon UI/UX Overhaul (v2.1.0)
- **Sprint**: Sprint 2 (Week 3-4)

## 🎯 Objectives

Build a powerful log viewing system that allows administrators to view live logs, search historical logs, filter by various criteria, and download log files for analysis.

## ✅ Tasks

### Frontend UI

- [ ] Create System Logs tab in debug.html
- [ ] Design filter/control bar
- [ ] Create log viewer area with auto-scroll
- [ ] Build log entry styling (color-coded by level)
- [ ] Add search functionality
- [ ] Create log file viewer/selector
- [ ] Style with March Horizon theme

### Live Log Streaming

- [ ] Create WebSocket connection for live logs
- [ ] Display logs in real-time as they arrive
- [ ] Auto-scroll to bottom (with toggle option)
- [ ] Pause/Resume streaming button
- [ ] Clear display button
- [ ] Handle connection drops and reconnection
- [ ] Buffer logs when paused

### Log Level Filtering

- [ ] Show all logs by default
- [ ] Filter by DEBUG (gray/muted)
- [ ] Filter by INFO (blue)
- [ ] Filter by WARNING (yellow/amber)
- [ ] Filter by ERROR (red)
- [ ] Filter by CRITICAL (red with bold)
- [ ] Multi-select filter (show multiple levels)
- [ ] Filter counter (X of Y logs shown)

### Search Functionality

- [ ] Search input field
- [ ] Search through displayed logs (client-side)
- [ ] Highlight matching text in logs
- [ ] Show match count
- [ ] Previous/Next match navigation
- [ ] Case-sensitive option
- [ ] Regular expression option
- [ ] Clear search button

### Source Filtering

- [ ] Filter by source/logger name
- [ ] Predefined sources: app, database, rtsp, api, auth, transaction, system
- [ ] Multi-select source filter
- [ ] Show/hide source in log display

### Timestamp Filtering

- [ ] Filter by date range
- [ ] Filter by time range
- [ ] Last 5 minutes quick filter
- [ ] Last 15 minutes quick filter
- [ ] Last hour quick filter
- [ ] Last 24 hours quick filter
- [ ] Custom range selector

### Log Display

- [ ] Color-coded log levels
  - DEBUG: Gray (#6b7280)
  - INFO: Blue (#3b82f6)
  - WARNING: Amber (#f59e0b)
  - ERROR: Red (#ef4444)
  - CRITICAL: Red bold (#dc2626)
- [ ] Timestamp column
- [ ] Log level badge/icon
- [ ] Source/logger name
- [ ] Log message
- [ ] Expandable for long messages
- [ ] Copy log entry button
- [ ] Line numbers (optional toggle)

### Log File Viewer

- [ ] List available log files
- [ ] Show file size and last modified
- [ ] Select log file to view
- [ ] Load and display file contents
- [ ] Pagination for large files (1000 lines per page)
- [ ] Apply same filters to file content
- [ ] Download log file button

### Auto-Refresh Controls

- [ ] Auto-refresh toggle (on/off)
- [ ] Refresh interval selector (1s, 2s, 5s, 10s, 30s)
- [ ] Manual refresh button
- [ ] Last updated timestamp display

### Download Functionality

- [ ] Download current filtered logs button
- [ ] Download specific log file
- [ ] Download all logs (ZIP)
- [ ] Export as .txt or .log format
- [ ] Include timestamp in filename

### Backend API

- [ ] Create WebSocket `/ws/logs` for live streaming
  - Send logs as they occur
  - Support filtering on server side
  - Implement throttling to prevent flooding
- [ ] Create `/api/debug/logs/files` endpoint (list log files)
- [ ] Create `/api/debug/logs/file/{filename}` endpoint (get file content)
- [ ] Create `/api/debug/logs/search` endpoint (search historical logs)
- [ ] Create `/api/debug/logs/download/{filename}` endpoint
- [ ] Implement log file rotation handling
- [ ] Add proper error handling

### Logging Configuration

- [ ] Ensure all app components use proper logging
- [ ] Configure log format (timestamp, level, source, message)
- [ ] Set up log rotation (size-based and time-based)
- [ ] Configure retention policy (keep last 7 days)
- [ ] Separate log files by source if needed

## 📦 Deliverables

- [ ] System Logs tab fully implemented in Debug Console
- [ ] Live log streaming via WebSocket
- [ ] All filtering options functional
- [ ] Search functionality working
- [ ] Log file viewer implemented
- [ ] Download functionality working
- [ ] Backend API endpoints created
- [ ] March Horizon styling applied

## ✨ Acceptance Criteria

- [ ] Live logs stream in real-time without lag
- [ ] Can filter by log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- [ ] Can filter by source/logger
- [ ] Can filter by timestamp/date range
- [ ] Search highlights matching text
- [ ] Color-coding makes different log levels easy to distinguish
- [ ] Can pause/resume log streaming
- [ ] Auto-scroll works and can be toggled
- [ ] Can view historical log files
- [ ] Can download logs (current view or full files)
- [ ] Performance is good with 1000+ logs displayed
- [ ] WebSocket connection is stable and reconnects on failure
- [ ] March Horizon theme applied consistently
- [ ] Works in light and dark modes

## 💻 Technical Implementation

### WebSocket Log Message Format

```json
{
  "timestamp": "2025-10-12T14:30:45.123Z",
  "level": "INFO",
  "source": "app.routers.transactions",
  "message": "Transaction TXN-123456 completed successfully",
  "extra": {
    "transaction_id": "TXN-123456",
    "amount": 125.5
  }
}
```

### Log Format in Files

```
2025-10-12 14:30:45,123 [INFO] app.routers.transactions - Transaction TXN-123456 completed successfully
2025-10-12 14:30:46,234 [ERROR] app.services.rtsp - Failed to connect to stream FNBN01_Teller1: Connection timeout
```

### Performance Considerations

- Limit displayed logs to last 1000 entries (configurable)
- Use virtual scrolling for large log lists
- Throttle WebSocket messages if too many logs generated
- Debounce search input (300ms)
- Lazy-load log files (paginated)

### Security Considerations

- Sanitize log content before displaying (prevent XSS)
- Require admin/debug permission to access
- Don't log sensitive data (passwords, tokens, PII)
- Log access to this tool in audit log

## 🔗 Dependencies

- Depends on: Design System Cut Sheet (#1)
- Related: Application logging setup

## 📝 Notes

Python logging libraries:

- Use standard `logging` module
- Consider `logging.handlers.RotatingFileHandler` for log rotation
- Use `logging.handlers.QueueHandler` for async logging

Frontend considerations:

- Use ANSI color code parsing if logs include colors
- Consider virtual scrolling library for performance (e.g., `react-virtualized` equivalent)
- Implement efficient DOM updates for streaming logs

## 🔗 Related Issues

- Epic: #[March Horizon UI/UX Overhaul]
- Part of: Debug Console Full Build-Out
- Related: #4 (Network Tools), #5 (Monitoring), #6 (Transaction Audit)
- Related: User Audit Log (#13)

---

**Files to Create/Modify**:

- `/app/templates/debug.html` (modify - add System Logs tab)
- `/app/routers/debug_logs.py` (new)
- `/app/services/log_handler.py` (new)
- `/app/static/js/debug_system_logs.js` (new)
- **Branch**: `feature/debug-system-logs`
