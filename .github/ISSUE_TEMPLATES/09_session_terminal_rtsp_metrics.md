---
name: Implement Session, Terminal, and RTSP Stream Metrics
about: Build comprehensive status tracking for sessions, terminals, and RTSP streams
title: "[FEATURE] Session, Terminal & RTSP Metrics System"
labels: feature, metrics, march-horizon, high-priority
assignees: ""
---

## 📊 Issue Description

Implement comprehensive metrics tracking system for user sessions, terminal status, and RTSP stream health with real-time monitoring and historical data.

## 📋 Priority & Effort

- **Priority**: HIGH 🔴
- **Effort**: 12-15 hours
- **Epic**: March Horizon UI/UX Overhaul (v2.1.0)
- **Sprint**: Sprint 3 (Week 5-6)

## 🎯 Objectives

Build complete monitoring system for sessions, terminals, and RTSP streams with real-time status updates, health indicators, and uptime tracking.

## ✅ Tasks

### 🕐 Session Metrics Implementation

#### Frontend UI

- [ ] Create session metrics dashboard section
- [ ] Design session info card
- [ ] Create session history table
- [ ] Style with March Horizon theme

#### Session Tracking Features

- [ ] Current session start time display
- [ ] Session duration counter (real-time, HH:MM:SS format)
- [ ] User activity tracking (last action performed)
- [ ] Last action timestamp display
- [ ] Idle time warning indicator (visual alert after 5 mins idle)
- [ ] Session history table (last 20 sessions)
  - Start time, end time, duration, user, IP, status
- [ ] Active sessions counter (all users)
- [ ] Concurrent users display

#### Backend API

- [ ] Create `/api/metrics/sessions/current` endpoint
- [ ] Create `/api/metrics/sessions/history` endpoint
- [ ] Create `/api/metrics/sessions/active` endpoint
- [ ] Implement session tracking service
- [ ] Track user activity events
- [ ] Calculate idle time
- [ ] Store session history in database

---

### 🖥️ Terminal Metrics Implementation

#### Frontend UI

- [ ] Create terminal metrics dashboard section
- [ ] Design terminal status cards/grid
- [ ] Create terminal list table with status indicators
- [ ] Build terminal details modal
- [ ] Add terminal health score visualization
- [ ] Style with March Horizon theme

#### Terminal Tracking Features

- [ ] Active terminals counter (real-time)
- [ ] Terminal uptime tracking per terminal (HH:MM:SS)
- [ ] Terminal status indicators:
  - 🟢 Active (green) - running and processing transactions
  - 🟡 Idle (yellow) - running but no recent transactions
  - 🔴 Offline (red) - not responding
  - ⚠️ Error (orange) - running with errors
- [ ] Terminals by vertical breakdown (grouped view)
- [ ] Terminal health scores (0-100)
  - Based on: uptime, error rate, transaction success rate, response time
- [ ] Last transaction time per terminal
- [ ] Terminal error logs viewer (last 10 errors per terminal)
- [ ] Terminal start/stop history

#### Terminal List Table

- [ ] Columns: Name, Site, Vertical, Status, Uptime, Health Score, Last Transaction, Actions
- [ ] Sortable columns
- [ ] Filter by status
- [ ] Filter by vertical
- [ ] Search by terminal name
- [ ] Click terminal to open details modal

#### Terminal Details Modal

- [ ] Terminal info (name, site, vertical, IP)
- [ ] Current status with uptime
- [ ] Health score breakdown
- [ ] Recent transactions (last 10)
- [ ] Error log (last 10 errors)
- [ ] RTSP stream status (if applicable)
- [ ] Restart/stop terminal buttons (admin only)

#### Backend API

- [ ] Create `/api/metrics/terminals/overview` endpoint
- [ ] Create `/api/metrics/terminals/list` endpoint
- [ ] Create `/api/metrics/terminals/{id}/details` endpoint
- [ ] Create `/api/metrics/terminals/{id}/health` endpoint
- [ ] Create WebSocket `/ws/metrics/terminals` for real-time
- [ ] Implement terminal health scoring algorithm
- [ ] Track terminal uptime
- [ ] Track terminal errors
- [ ] Store terminal status history

---

### 📹 RTSP Stream Metrics Implementation

#### Frontend UI

- [ ] Create RTSP stream metrics dashboard section
- [ ] Design stream status grid/cards
- [ ] Create stream list table with health indicators
- [ ] Build stream details modal
- [ ] Add stream quality visualization
- [ ] Style with March Horizon theme

#### Stream Tracking Features

- [ ] Active RTSP streams counter (real-time)
- [ ] Stream uptime tracking per stream (HH:MM:SS)
- [ ] Stream health status indicators:
  - 🟢 Good (green) - stable connection, good frame rate
  - 🟡 Warning (yellow) - degraded quality or intermittent issues
  - 🔴 Error (red) - connection lost or critical issues
- [ ] Bandwidth usage per stream (Mbps)
- [ ] Frame rate monitoring (FPS)
- [ ] Connection quality metrics
  - Packet loss percentage
  - Latency (ms)
  - Jitter (ms)
- [ ] Streams by vertical breakdown
- [ ] Stream start/stop history
- [ ] Stream error log

#### Stream List Table

- [ ] Columns: Stream ID, Terminal, Vertical, Status, Uptime, FPS, Bandwidth, Quality, Actions
- [ ] Sortable columns
- [ ] Filter by status
- [ ] Filter by vertical
- [ ] Search by stream ID or terminal
- [ ] Click stream to open details modal

#### Stream Details Modal

- [ ] Stream info (ID, URL, terminal, vertical)
- [ ] Current status with uptime
- [ ] Connection quality metrics
- [ ] Bandwidth usage graph (last hour)
- [ ] Frame rate graph (last hour)
- [ ] Recent events (start, stop, errors)
- [ ] Restart/stop stream buttons (admin only)
- [ ] View stream button (opens video player)

#### Backend API

- [ ] Create `/api/metrics/rtsp/overview` endpoint
- [ ] Create `/api/metrics/rtsp/list` endpoint
- [ ] Create `/api/metrics/rtsp/{id}/details` endpoint
- [ ] Create `/api/metrics/rtsp/{id}/quality` endpoint
- [ ] Create WebSocket `/ws/metrics/rtsp` for real-time
- [ ] Implement stream quality monitoring
- [ ] Track stream bandwidth and frame rate
- [ ] Track stream uptime and errors
- [ ] Store stream metrics history

---

### Real-Time Updates

- [ ] Set up WebSocket connections for all three metric types
- [ ] Implement efficient data broadcasting
- [ ] Handle connection drops and reconnection
- [ ] Throttle updates to prevent flooding (max 1 update per second)
- [ ] Update only changed data (delta updates)

### Unified Metrics Dashboard

- [ ] Create main metrics page with all three sections
- [ ] Summary cards at top (session count, terminal count, stream count)
- [ ] Tabbed interface or scrollable sections
- [ ] Quick stats overview
- [ ] Alerts section for issues
- [ ] Auto-refresh controls

## 📦 Deliverables

- [ ] Session metrics system fully implemented
- [ ] Terminal metrics system fully implemented
- [ ] RTSP stream metrics system fully implemented
- [ ] Unified metrics dashboard page
- [ ] Real-time updates via WebSocket
- [ ] Backend API endpoints for all metrics
- [ ] March Horizon styling applied

## ✨ Acceptance Criteria

### Session Metrics

- [ ] Session duration updates in real-time
- [ ] Idle warning appears after 5 minutes of inactivity
- [ ] Session history displays correctly
- [ ] Active sessions counter is accurate

### Terminal Metrics

- [ ] Terminal status indicators are accurate and update in real-time
- [ ] Uptime counters are correct
- [ ] Health scores are calculated and displayed
- [ ] Terminal list is filterable and searchable
- [ ] Terminal details modal shows complete information

### RTSP Stream Metrics

- [ ] Stream status indicators are accurate
- [ ] Bandwidth and frame rate metrics are correct
- [ ] Stream health status reflects actual quality
- [ ] Stream list is filterable and searchable
- [ ] Stream details modal shows complete information

### General

- [ ] All metrics work in light and dark modes
- [ ] WebSocket updates are smooth and don't cause UI lag
- [ ] Performance is good with 50+ terminals and streams
- [ ] March Horizon theme applied consistently

## 💻 Technical Implementation

### Session Metrics Data Model

```python
{
  "session_id": "uuid",
  "user_id": 1,
  "username": "admin",
  "start_time": "ISO8601",
  "duration_seconds": 3600,
  "last_activity": "ISO8601",
  "idle_seconds": 120,
  "ip_address": "192.168.1.100",
  "status": "active"
}
```

### Terminal Metrics Data Model

```python
{
  "terminal_id": "T001",
  "name": "Terminal 1",
  "vertical": "FirstNational Bank",
  "status": "active",
  "uptime_seconds": 86400,
  "health_score": 95,
  "last_transaction": "ISO8601",
  "error_count": 2,
  "transaction_success_rate": 99.5
}
```

### RTSP Stream Metrics Data Model

```python
{
  "stream_id": "FNBN01_Teller1",
  "url": "rtsp://...",
  "terminal": "Terminal 1",
  "vertical": "FirstNational Bank",
  "status": "good",
  "uptime_seconds": 86400,
  "bandwidth_mbps": 2.5,
  "fps": 30,
  "packet_loss_percent": 0.1,
  "latency_ms": 50,
  "quality_score": 98
}
```

## 🔗 Dependencies

- Depends on: Design System Cut Sheet (#1)
- Depends on: Existing terminal and RTSP infrastructure

## 📝 Notes

- Session tracking requires middleware to update last activity time
- Terminal health score algorithm needs to be well-defined
- RTSP stream quality monitoring may require integration with MediaMTX or stream analysis tools
- Consider adding alerts for degraded streams or offline terminals

## 🔗 Related Issues

- Epic: #[March Horizon UI/UX Overhaul]
- Part of: Status Tracking & Metrics System
- Related: #8 (Transaction Metrics)
- Related: #12 (Dashboard) - metrics will feed into dashboard

---

**Files to Create**:

- `/app/templates/metrics_dashboard.html` (new)
- `/app/routers/metrics.py` (new or extend)
- `/app/services/session_metrics.py` (new)
- `/app/services/terminal_metrics.py` (new)
- `/app/services/rtsp_metrics.py` (new)
- `/app/static/js/metrics_dashboard.js` (new)
- **Branch**: `feature/status-metrics`
