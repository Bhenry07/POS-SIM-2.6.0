---
name: Build Main Dashboard with All Sections
about: Create central dashboard with system health, quick stats, activity feed, and analytics
title: "[FEATURE] Main Dashboard Implementation"
labels: feature, dashboard, march-horizon, high-priority
assignees: ""
---

## 🏠 Issue Description

Build a comprehensive main dashboard that serves as the central command center for the POS Simulator application, displaying system health, quick statistics, real-time activity, and key analytics.

## 📋 Priority & Effort

- **Priority**: HIGH 🔴
- **Effort**: 20-25 hours
- **Epic**: March Horizon UI/UX Overhaul (v2.1.0)
- **Sprint**: Sprint 4 (Week 7-8)

## 🎯 Objectives

Create an information-rich dashboard that provides:

1. At-a-glance system health status
2. Key metrics and statistics
3. Real-time activity monitoring
4. Transaction and vertical analytics
5. Quick access to common actions
6. Alerts and notifications

## ✅ Tasks

### Dashboard Page Setup

- [ ] Create `/dashboard` route (set as default landing page after login)
- [ ] Create `dashboard.html` template extending March Horizon sidebar layout
- [ ] Design responsive grid layout for dashboard sections
- [ ] Set up WebSocket connections for real-time updates
- [ ] Style with March Horizon theme

### Section 1: System Health Overview (Top Row)

- [ ] Design system health banner/card
- [ ] **System Status Indicator**
  - Large status icon (🟢 green, 🟡 yellow, 🔴 red)
  - Status text (Operational, Degraded, Down)
  - Based on: API health, database connectivity, RTSP availability
- [ ] **Server Uptime Display**
  - Show days, hours, minutes
  - Format: "15d 6h 32m"
  - Display start time
- [ ] **Current Users Online Counter**
  - Real-time count of active sessions
  - User icons/avatars if available
  - Click to see user list
- [ ] **Active Sessions Counter**
  - Total active user sessions
  - Include idle session count
- [ ] **System Load Average**
  - CPU usage percentage
  - Memory usage percentage
  - Color-coded bars (green/yellow/red)

### Section 2: Quick Stats Grid (Row 2)

- [ ] Design stat card component (reusable)
- [ ] **Total Verticals Card**
  - Count of verticals
  - Active vs inactive breakdown
  - Icon and color
  - Click to navigate to verticals page
- [ ] **Active Terminals Card**
  - Count of active terminals
  - Online vs offline count
  - Status breakdown
  - Click to navigate to terminals
- [ ] **Active RTSP Streams Card**
  - Count of active streams
  - Healthy vs degraded count
  - Bandwidth usage total
  - Click to navigate to streams
- [ ] **Transactions Today Card**
  - Total transaction count
  - Trend indicator (up/down vs yesterday)
  - Total value display
  - Click to navigate to transaction metrics
- [ ] **Active Bad Actors Card**
  - Count of active bad actor profiles
  - Detections today count
  - Alert icon if high activity
  - Click to navigate to bad actors config
- [ ] **Recent Errors Card**
  - Error count (last hour/24 hours)
  - Severity breakdown
  - Alert icon if critical errors
  - Click to navigate to system logs

### Section 3: Real-Time Activity Feed (Left Column)

- [ ] Design activity feed component with scrollable list
- [ ] **Recent Transactions (Last 10)**
  - Display: time, terminal, type, amount, status
  - Color-coded by type
  - Auto-scroll with new transactions
  - Click to see transaction details
- [ ] **Recent User Actions (Last 10)**
  - Display: time, user, action, resource
  - Color-coded by action type
  - Click to see audit log details
- [ ] **System Alerts**
  - Warning and error notifications
  - Timestamp
  - Dismissible alerts
  - Color-coded by severity
- [ ] **Stream Status Changes**
  - Stream started/stopped events
  - Connection issues
  - Quality degradation alerts
- [ ] **Terminal Status Changes**
  - Terminal online/offline events
  - Health score changes
  - Error occurrences
- [ ] Real-time updates via WebSocket
- [ ] Pause/resume feed button

### Section 4: Transaction Overview (Center Panel)

- [ ] Design transaction analytics section
- [ ] **Today's Transaction Graph**
  - Line chart showing transactions over time (hourly buckets)
  - Color-coded by transaction type
  - Hover to see details
  - Zoom and pan functionality
- [ ] **Transaction Breakdown Pie Chart**
  - Pie/donut chart showing percentages
  - Sales, Voids, Refunds, Cancellations, Bad Actors
  - Click segment to filter
  - Show counts and percentages
- [ ] **Peak Transaction Times Heat Map**
  - Heat map showing busy hours
  - Color intensity by transaction volume
  - Hour of day on X-axis
  - Day of week on Y-axis (or single day)
- [ ] **Average Transaction Value Trend**
  - Line chart showing average value over time
  - Compare to previous period
  - Trend indicator

### Section 5: Vertical Performance (Right Column)

- [ ] Design vertical performance section
- [ ] **Verticals Ranked by Activity**
  - List of verticals sorted by transaction count
  - Show transaction count, value, percentage
  - Progress bars for visualization
  - Click to navigate to vertical details
- [ ] **Terminal Distribution**
  - Show terminals per vertical
  - Bar chart or list
  - Online/offline breakdown
- [ ] **Stream Health by Vertical**
  - Show stream status per vertical
  - Health indicators (green/yellow/red)
  - Count of healthy/degraded streams
- [ ] **Transaction Volume by Vertical**
  - Bar chart showing transaction counts
  - Filterable by time period
  - Click to drill down

### Section 6: Quick Actions Bar (Bottom)

- [ ] Design quick actions button bar
- [ ] **Create New Vertical Button**
  - Opens create vertical modal
  - Primary button style
- [ ] **View All Transactions Button**
  - Navigates to transaction audit page
  - Secondary button style
- [ ] **Open Debug Console Button**
  - Navigates to debug console
  - Secondary button style
- [ ] **Manage Users Button**
  - Navigates to user management
  - Secondary button style
- [ ] **System Settings Button**
  - Navigates to settings page
  - Secondary button style

### Section 7: Alerts & Notifications

- [ ] Design alerts panel (dismissible cards)
- [ ] **System Warnings Display**
  - Yellow cards for warnings
  - Dismiss button
  - Timestamp
- [ ] **Failed Streams Alerts**
  - Red cards for failed streams
  - Stream details
  - Restart button
- [ ] **Terminal Errors**
  - Orange cards for terminal issues
  - Error details
  - View logs button
- [ ] **Bad Actor Detections**
  - Purple cards for fraud detections
  - Actor profile info
  - View details button
- [ ] **Upcoming Maintenance Notices**
  - Blue info cards
  - Scheduled time
  - Details about maintenance

### Real-Time Updates

- [ ] Set up WebSocket `/ws/dashboard` endpoint
- [ ] Subscribe to all relevant event types
- [ ] Update counters in real-time
- [ ] Update activity feed in real-time
- [ ] Update charts incrementally (smooth animations)
- [ ] Show "Live" indicator when connected
- [ ] Handle connection drops gracefully

### Backend API

- [ ] Create `/api/dashboard/overview` endpoint
  - Return all quick stats
  - System health status
  - Uptime and load
- [ ] Create `/api/dashboard/activity` endpoint
  - Recent transactions
  - Recent user actions
  - System alerts
  - Stream/terminal status changes
- [ ] Create `/api/dashboard/transactions` endpoint
  - Transaction graph data
  - Pie chart data
  - Heat map data
  - Trend data
- [ ] Create `/api/dashboard/verticals` endpoint
  - Vertical rankings
  - Terminal distribution
  - Stream health
  - Transaction volume
- [ ] Create WebSocket `/ws/dashboard` for real-time
- [ ] Implement efficient data aggregation
- [ ] Add caching where appropriate (short TTL)

### Responsiveness & Layout

- [ ] Desktop layout (1920x1080+)
  - 3-column layout
  - All sections visible
- [ ] Tablet layout (768-1920px)
  - 2-column layout
  - Some sections stacked
- [ ] Mobile layout (<768px)
  - Single column
  - Prioritize most important sections
  - Collapsible sections

## 📦 Deliverables

- [ ] Dashboard page fully implemented
- [ ] All 7 sections complete and functional
- [ ] Real-time updates via WebSocket
- [ ] Responsive design for all screen sizes
- [ ] Quick actions working
- [ ] Alerts and notifications system
- [ ] Backend API endpoints
- [ ] March Horizon styling applied

## ✨ Acceptance Criteria

- [ ] Dashboard loads quickly (<2 seconds)
- [ ] All statistics are accurate and update in real-time
- [ ] System health indicator reflects actual system status
- [ ] Activity feed shows recent events and updates live
- [ ] Charts and graphs render correctly and are interactive
- [ ] Quick stats cards are clickable and navigate correctly
- [ ] Quick actions buttons work correctly
- [ ] Alerts can be dismissed and don't reappear
- [ ] WebSocket connection is stable
- [ ] Dashboard is responsive on mobile, tablet, and desktop
- [ ] March Horizon theme applied consistently
- [ ] Works in light and dark modes
- [ ] Performance is acceptable with heavy data loads

## 💻 Technical Implementation

### API Response Format (Overview)

```json
{
  "system_health": {
    "status": "operational",
    "uptime_seconds": 1296000,
    "users_online": 5,
    "active_sessions": 7,
    "cpu_percent": 45.2,
    "memory_percent": 62.8
  },
  "quick_stats": {
    "total_verticals": 3,
    "active_terminals": 16,
    "active_streams": 16,
    "transactions_today": 1543,
    "active_bad_actors": 2,
    "recent_errors": 3
  },
  "activity": [...],
  "transactions": {...},
  "verticals": [...]
}
```

### WebSocket Event Types

```javascript
{
  "type": "new_transaction",
  "type": "user_action",
  "type": "system_alert",
  "type": "stream_status_change",
  "type": "terminal_status_change",
  "type": "stats_update"
}
```

### Performance Optimization

- Cache dashboard data with short TTL (30-60 seconds)
- Use database views for complex aggregations
- Limit activity feed to last 20 items
- Lazy-load charts (render on scroll)
- Throttle WebSocket updates (max 1 per second)

## 🔗 Dependencies

- Depends on: Design System Cut Sheet (#1)
- Depends on: All metrics systems (#8, #9)
- Related: Transaction Audit (#6)
- Related: User Audit Log (#10)

## 📝 Notes

- Dashboard should be the default landing page after login
- Consider adding customization (users can show/hide sections)
- May want to add "Export Dashboard PDF" functionality
- Consider adding date range selector for historical views
- Charts should use consistent color scheme from design system

## 🔗 Related Issues

- Epic: #[March Horizon UI/UX Overhaul]
- Part of: Dashboard Development
- Related: All metrics issues (#8, #9)
- Related: All debug console issues (#4, #5, #6, #7)

---

**Files to Create**:

- `/app/templates/dashboard.html` (new)
- `/app/routers/dashboard.py` (new)
- `/app/services/dashboard_service.py` (new)
- `/app/static/js/dashboard.js` (new)
- **Branch**: `feature/main-dashboard`
