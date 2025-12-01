# POS Simulator Services Architecture

## Overview

The POS Simulator consists of multiple interconnected services that handle different aspects of the system. This document provides a comprehensive overview of each service, their responsibilities, and interactions.

---

## Service Categories

### 1. Streaming Services

#### MediaMTX RTSP Server

- **Type**: External Process
- **Port**: 8554 (RTSP), 8888 (HLS), 8889 (WebRTC)
- **Status Endpoint**: `/api/services/mediamtx/status`
- **Control Endpoints**:
  - POST `/api/services/mediamtx/start`
  - POST `/api/services/mediamtx/stop`
  - POST `/api/services/mediamtx/restart`

**Responsibilities**:

- Streams video content via RTSP protocol
- Provides HLS and WebRTC streaming capabilities
- Manages multiple concurrent video streams
- Handles stream path routing and configuration

**Configuration**:

- Config file: `mediamtx/mediamtx.yml`
- Executable: `mediamtx/mediamtx.exe`

**Dependencies**:

- Vertical simulators (provide stream sources)
- FFmpeg (video encoding/transcoding)

---

#### Vertical Feed Manager

- **Type**: Internal Service
- **Location**: `app/services/vertical_feed_manager.py`

**Responsibilities**:

- Manages video feeds for each retail vertical
- Coordinates FFmpeg processes for stream encoding
- Maps video files to RTSP stream paths
- Handles feed lifecycle (start/stop/status)

**Key Methods**:

```python
start_feed(vertical_name: str, video_path: str, stream_name: str)
stop_feed(vertical_name: str, stream_name: str)
get_active_feeds() -> Dict[str, List[str]]
```

---

### 2. Monitoring Services

#### Health Monitor

- **Type**: Internal Async Task
- **Status Endpoint**: `/api/services/health-monitor/status`
- **Control Endpoint**: POST `/api/services/health-monitor/restart`

**Responsibilities**:

- Monitors system health metrics
- Sends email alerts for critical issues
- Tracks application heartbeat
- Monitors service availability
- Detects transaction processing stalls
- Checks RTSP stream health

**Alert Configuration**:

- Primary email: `smtp_test_email` in config
- Additional recipients: `additional_recipients` (comma-separated)
- SMTP settings: `smtp_host`, `smtp_port`, `smtp_username`, `smtp_password`

**Alert Types**:

- **Critical**: System failures, service crashes
- **Warning**: Degraded performance, missed heartbeats
- **Info**: Service restarts, configuration changes

**Monitoring Intervals**:

- Heartbeat: Every 60 seconds
- Stream checks: Every 60 seconds
- Transaction timeout: 5 minutes

---

#### File Watchdog

- **Type**: Internal Service
- **Status Endpoint**: `/api/services/file-watchdog/status`
- **Control Endpoint**: POST `/api/services/file-watchdog/restart`

**Responsibilities**:

- Watches filesystem directories for changes
- Detects file creation, modification, deletion
- Triggers automation workflows
- Logs file system activity

**Watched Directories**:

- `data/outbox/` - Outgoing transaction files
- `data/automation/` - Automation triggers
- `data/video_staging/` - Uploaded videos
- Additional directories as configured

**Event Statistics**:

- Available via `/api/services/file-watchdog/status`
- Includes per-directory event counts
- Tracks file system activity patterns

---

#### Debug Stats Collector

- **Type**: Internal Service
- **Location**: `app/services/debug/stats_collector.py`

**Responsibilities**:

- Tracks application statistics
- Stores recent warnings and errors (last 100 each)
- Monitors request counts
- Calculates uptime
- Provides debug metrics

**Available Metrics**:

- Total requests processed
- Error count with details
- Warning count with details
- Application uptime
- Start time

**API Endpoints**:

- GET `/api/debug/stats` - All statistics
- GET `/api/debug/recent-issues?limit=N` - Recent errors/warnings

---

### 3. Transaction Services

#### Vertical Control Manager

- **Type**: Internal Service
- **Location**: `app/routers/vertical_control.py`

**Responsibilities**:

- Manages retail vertical simulators
- Controls transaction generation
- Coordinates multiple vertical instances
- Tracks active simulations

**Supported Verticals**:

- Retail Store
- Restaurant
- Gas Station
- Grocery Store
- Pharmacy
- Hotel

**Key Endpoints**:

- POST `/api/verticals/start` - Start vertical simulator
- POST `/api/verticals/stop` - Stop vertical simulator
- GET `/api/verticals/active` - Get active vertical info
- GET `/api/verticals/status` - Get all vertical statuses

---

#### Transaction Replay Manager

- **Type**: Internal Service
- **Location**: `app/services/transaction_replay_manager.py`

**Responsibilities**:

- Replays recorded transaction sessions
- Manages replay timing and sequencing
- Provides replay status and control

**Features**:

- Replay from saved session files
- Adjustable replay speed
- Pause/resume/stop controls
- Progress tracking

---

### 4. Analytics Services

#### Analytics Feed Manager

- **Type**: Internal Service
- **Location**: `app/services/analytics/analytics_feed_manager.py`

**Responsibilities**:

- Manages analytics video feeds
- Processes uploaded video files
- Coordinates analytics stream routing
- Handles metadata tagging

---

### 5. Automation Services

#### Batch Processor

- **Type**: Internal Service
- **Location**: `app/services/batch_processor.py`

**Responsibilities**:

- Processes batch transaction files
- Handles scheduled automation tasks
- Manages queued operations
- Provides batch job status

---

## Service Dependencies Graph

```
┌─────────────────┐
│   Web Server    │ (FastAPI on port 8090)
│   (Uvicorn)     │
└────────┬────────┘
         │
         ├─── Health Monitor ──┬─── SMTP Server (alerts)
         │                     └─── Service Status Checks
         │
         ├─── File Watchdog ───── Filesystem Events
         │
         ├─── Debug Stats ────── Application Metrics
         │
         ├─── Vertical Manager ─┬─── Transaction Generation
         │                      └─── RTSP Streams
         │
         ├─── MediaMTX ──────┬─── RTSP (8554)
         │                   ├─── HLS (8888)
         │                   └─── WebRTC (8889)
         │
         └─── Analytics ─────── Video Processing
```

---

## Service Lifecycle

### Startup Sequence

1. **Web Server** initializes (FastAPI/Uvicorn)
2. **Service Manager** starts
3. **Health Monitor** begins monitoring
4. **File Watchdog** starts watching directories
5. **Debug Stats Collector** initializes
6. **MediaMTX** starts (if auto-start enabled)

### Shutdown Sequence

1. Stop all active verticals
2. Stop MediaMTX streams
3. Cancel Health Monitor task
4. Stop File Watchdog observers
5. Flush debug statistics
6. Close database connections
7. Shutdown web server

---

## Configuration Files

### Main Configuration

- **File**: `data/config.json`
- **Contains**:
  - Target host/port settings
  - Message format configuration
  - Transaction rate limits
  - Email notification settings
  - Debug settings

### RTSP Configuration

- **File**: `data/rtsp_settings.json`
- **Contains**:
  - MediaMTX settings
  - Stream quality presets
  - Port configurations

### Vertical Configurations

- **Location**: `data/verticals/`
- **Files**: `{vertical_name}_config.json`
- **Contains**:
  - Terminal configurations
  - Product catalogs
  - Transaction patterns
  - Video feed settings

---

## Service Status Monitoring

### Health Check Endpoints

```bash
# Get all services status
GET /api/services/status

# Get specific service status
GET /api/services/mediamtx/status
GET /api/services/health-monitor/status
GET /api/services/file-watchdog/status

# System resources
GET /api/system/resources
GET /api/system/status
```

### Status Response Format

```json
{
  "success": true,
  "services": {
    "mediamtx": {
      "status": "running",
      "type": "external",
      "pid": 12345,
      "cpu_percent": 2.5,
      "memory_mb": 150.3,
      "uptime": "2h 30m"
    },
    "health_monitor": {
      "status": "running",
      "type": "internal",
      "running": true
    },
    "file_watchdog": {
      "status": "running",
      "type": "internal",
      "running": true,
      "directories_watched": 5,
      "event_counts": {
        "outbox": 42,
        "automation": 15
      }
    }
  }
}
```

---

## Service Management UI

### Dashboard

- **URL**: `/dashboard`
- **Features**:
  - Active vertical display badge
  - Recent activity feed (errors, warnings, service status)
  - RTSP streams overview
  - Recent transactions
  - System health score

### Services Page

- **URL**: `/services`
- **Features**:
  - Individual service cards
  - Start/stop/restart controls
  - Real-time status indicators
  - Service statistics
  - Event counts for File Watchdog

### Admin System Page

- **URL**: `/admin/system`
- **Features**:
  - System-wide controls
  - Process monitoring
  - Port status
  - MediaMTX management

---

## Troubleshooting

### Service Won't Start

**Health Monitor**:

```bash
# Check if monitoring task exists
# Restart via API
POST /api/services/health-monitor/restart
```

**File Watchdog**:

```bash
# Check directory permissions
# Verify watched paths exist
# Restart via API
POST /api/services/file-watchdog/restart
```

**MediaMTX**:

```bash
# Check if port 8554 is available
# Verify mediamtx.exe exists
# Check logs in Logs/RTSP Logs/
```

### High Resource Usage

Check system resources:

```bash
GET /api/system/resources
```

Monitor specific service:

```bash
# View CPU and memory for each service
GET /api/system/status
```

### Email Alerts Not Working

1. Verify SMTP configuration in `data/config.json`
2. Check `additional_recipients` are comma-separated
3. Review Health Monitor logs
4. Test connection manually

---

## Development

### Adding a New Service

1. Create service file in `app/services/`
2. Implement service class with start/stop methods
3. Add status tracking to `service_manager.py`
4. Create API endpoints in `app/routers/`
5. Add service card to UI (`services.html`)
6. Update this documentation

### Service Best Practices

- Use async/await for I/O operations
- Implement graceful shutdown
- Provide detailed status information
- Log important events
- Handle errors without crashing
- Use service manager for lifecycle control

---

## Related Documentation

- [API Reference](./API_REFERENCE.md)
- [Architecture Overview](./architecture.html)
- [RTSP Streaming Guide](./rtsp.html)
- [Deployment Guide](./deployment.html)
