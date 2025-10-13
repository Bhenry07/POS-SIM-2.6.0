---
name: Debug Console - Monitoring Tab Implementation
about: Build Monitoring tab with real-time system metrics and health dashboards
title: "[FEATURE] Debug Console - Monitoring Tab"
labels: feature, debug-console, march-horizon, high-priority
assignees: ""
---

## 📊 Issue Description

Implement a comprehensive Monitoring tab in the Debug Console with real-time system metrics, performance graphs, and health monitoring.

## 📋 Priority & Effort

- **Priority**: HIGH 🔴
- **Effort**: 8-10 hours
- **Epic**: March Horizon UI/UX Overhaul (v2.1.0)
- **Sprint**: Sprint 2 (Week 3-4)

## 🎯 Objectives

Build a real-time monitoring dashboard that displays system health, performance metrics, and resource usage with live updating graphs and statistics.

## ✅ Tasks

### Frontend UI

- [ ] Create Monitoring tab in debug.html
- [ ] Design dashboard grid layout (responsive)
- [ ] Set up Chart.js or similar library for graphs
- [ ] Create WebSocket connection for real-time updates
- [ ] Add auto-refresh toggle and interval selector
- [ ] Style with March Horizon theme

### Metric 1: CPU Usage Graph

- [ ] Real-time line chart showing CPU usage %
- [ ] Time window selector (1m, 5m, 15m, 1h)
- [ ] Display current, average, and peak values
- [ ] Color-coded thresholds (green <60%, yellow 60-80%, red >80%)
- [ ] Per-core breakdown option
- [ ] Update via WebSocket every 1-2 seconds

### Metric 2: Memory Usage Graph

- [ ] Real-time line chart showing memory usage
- [ ] Display used, available, and total memory
- [ ] Show percentage utilization
- [ ] Display swap usage if applicable
- [ ] Memory breakdown (Python process, cache, etc.)
- [ ] Color-coded warning levels

### Metric 3: Disk I/O Monitoring

- [ ] Read/Write speed graphs
- [ ] Display IOPS (operations per second)
- [ ] Show disk usage percentage per partition
- [ ] Display free space available
- [ ] Color-coded disk space warnings

### Metric 4: Network Throughput Graph

- [ ] Real-time upload/download speed graph
- [ ] Display bytes sent/received
- [ ] Show packet counts
- [ ] Display errors and dropped packets
- [ ] Per-interface breakdown if multiple interfaces

### Metric 5: Active Process List

- [ ] Table of running processes
- [ ] Show PID, name, CPU %, memory %, uptime
- [ ] Sort by CPU, memory, or name
- [ ] Search/filter functionality
- [ ] Highlight POS-related processes
- [ ] Kill process option (admin only)

### Metric 6: Service Health Checks

- [ ] Display status of key services (database, RTSP, API)
- [ ] Green/Yellow/Red status indicators
- [ ] Last check timestamp
- [ ] Response time for each service
- [ ] Restart service button (admin only)
- [ ] Service logs quick link

### Metric 7: Database Connection Pool Stats

- [ ] Active connections count
- [ ] Idle connections count
- [ ] Pool size and max size
- [ ] Connection wait time
- [ ] Query execution time stats
- [ ] Slow query count and examples

### Metric 8: Cache Hit/Miss Rates

- [ ] Cache hit rate percentage
- [ ] Cache miss rate percentage
- [ ] Total cache entries
- [ ] Cache memory usage
- [ ] Most accessed cache keys
- [ ] Clear cache button (admin only)

### Metric 9: API Response Time Metrics

- [ ] Average response time by endpoint
- [ ] 95th/99th percentile response times
- [ ] Request count per endpoint
- [ ] Error rate per endpoint
- [ ] Slowest endpoints table
- [ ] Response time trend graph

### Metric 10: Error Rate Graphs

- [ ] Error count over time (line chart)
- [ ] Errors by type (bar chart)
- [ ] Errors by endpoint
- [ ] Recent error log (last 20)
- [ ] Error severity breakdown
- [ ] Link to full System Logs tab

### Backend API

- [ ] Create `/api/debug/monitoring/metrics` endpoint
- [ ] Create WebSocket `/ws/monitoring` for real-time updates
- [ ] Implement system metrics collection (psutil)
- [ ] Implement service health checks
- [ ] Implement database metrics collection
- [ ] Implement cache metrics collection
- [ ] Implement API metrics collection
- [ ] Add historical data storage (last 1 hour)
- [ ] Add proper error handling

### Real-Time Updates

- [ ] Set up WebSocket connection from frontend
- [ ] Implement server-side metric broadcasting
- [ ] Handle connection drops and reconnection
- [ ] Throttle updates to prevent flooding
- [ ] Add client-side data buffering

## 📦 Deliverables

- [ ] Monitoring tab fully implemented in Debug Console
- [ ] All 10 metrics displaying correctly
- [ ] Real-time updates via WebSocket
- [ ] Backend API endpoints created
- [ ] March Horizon styling applied

## ✨ Acceptance Criteria

- [ ] All 10 monitoring metrics work and update in real-time
- [ ] Graphs render smoothly without lag
- [ ] WebSocket connection is stable
- [ ] Data is accurate and matches system stats
- [ ] Auto-refresh can be toggled on/off
- [ ] Refresh interval can be adjusted (1s, 2s, 5s, 10s)
- [ ] March Horizon theme applied consistently
- [ ] Works in light and dark modes
- [ ] Graphs are responsive and look good on all screen sizes
- [ ] No memory leaks from continuous updates

## 💻 Technical Implementation

### Libraries/Tools

- **Frontend**: Chart.js for graphs, WebSocket API
- **Backend**: `psutil` for system metrics, `asyncio` for async operations
- **Database**: Store historical metrics (rolling 1-hour window)

### WebSocket Message Format

```json
{
  "type": "metrics_update",
  "timestamp": "ISO8601",
  "cpu": { "percent": 45.2, "per_core": [40, 50, 45, 48] },
  "memory": { "percent": 62.5, "used": 5242880, "total": 8388608 },
  "disk": { "read_speed": 1024000, "write_speed": 512000 },
  "network": { "upload": 102400, "download": 204800 },
  "processes": [...],
  "services": {...},
  "database": {...},
  "cache": {...},
  "api": {...},
  "errors": {...}
}
```

## 🔗 Dependencies

- Depends on: Design System Cut Sheet (#1)
- Related: Debug Console base structure

## 📝 Notes

- Use `psutil` Python library for system metrics
- Consider using time-series database for historical data (or SQLite with rolling cleanup)
- Implement rate limiting to prevent performance impact from monitoring
- Add option to export metrics data as CSV/JSON

## 🔗 Related Issues

- Epic: #[March Horizon UI/UX Overhaul]
- Part of: Debug Console Full Build-Out
- Related: #4 (Network Tools), #6 (Transaction Audit), #7 (System Logs)

---

**Files to Create/Modify**:

- `/app/templates/debug.html` (modify - add Monitoring tab)
- `/app/routers/debug_monitoring.py` (new)
- `/app/services/system_metrics.py` (new)
- `/app/static/js/debug_monitoring.js` (new)
- **Branch**: `feature/debug-monitoring`
