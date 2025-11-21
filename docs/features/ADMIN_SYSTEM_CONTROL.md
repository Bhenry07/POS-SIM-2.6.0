# Admin System Control Panel - Setup Complete

## Overview

Created a dedicated admin-only system control panel accessible at `/admin/system` with full backend API support for managing POS-Sim-UI services.

## Features

### Service Management

- **FastAPI Service Control**

  - View status, PID, CPU, memory usage
  - Restart API (graceful restart with stop_all.ps1 + start_all.ps1)
  - Stop all services

- **MediaMTX RTSP Server Control**
  - Start/Stop/Restart MediaMTX
  - View active processes
  - Monitor port 8554 status

### Real-Time Monitoring

- **System Metrics Dashboard**

  - CPU usage percentage
  - Memory usage percentage
  - Disk usage percentage
  - Active services count (2/2)
  - Auto-refresh every 5 seconds

- **Process List**

  - All MediaMTX processes
  - All Python/Uvicorn processes
  - PID, name, CPU, memory for each

- **Health Checks**

  - FastAPI status (port 8090)
  - MediaMTX status (port 8554)
  - Database existence
  - Logs directory check
  - MediaMTX executable check

- **Log File Viewer**
  - Lists recent log files from /Logs
  - Shows category, size, last modified
  - Top 10 most recent logs

## Access Control

### Permissions Required

- **View Admin Panel**: `view_admin_panel` permission
- **Manage Services**: `manage_system` permission

### Who Has Access

- **Administrator** profile - Full access to all features
- Other profiles - Hidden from navigation

The admin panel link appears in the navigation bar only for users with the `view_admin_panel` permission.

## API Endpoints

### System Status

```
GET /api/system/status
```

Returns complete system overview including services, ports, processes, and resources.

### Service Control

```
POST /api/system/restart/api          - Restart FastAPI (uses restart_all.ps1)
POST /api/system/start/mediamtx       - Start MediaMTX
POST /api/system/stop/mediamtx        - Stop MediaMTX
POST /api/system/restart/mediamtx     - Restart MediaMTX
POST /api/system/stop/all             - Stop all services (uses stop_all.ps1)
```

### Monitoring

```
GET /api/system/health                - Health check for all components
GET /api/system/logs/list             - List available log files
```

## Files Created/Modified

### New Files

1. **`app/routers/system.py`** - Backend API router (350+ lines)

   - System status endpoint
   - Service control endpoints (start/stop/restart)
   - Process management using psutil
   - Health checks
   - Log file listing

2. **`app/templates/admin_system.html`** - Admin UI (400+ lines)

   - Real-time dashboard with metrics
   - Service control buttons
   - Process viewer
   - Health status display
   - Log file list
   - Auto-refresh every 5 seconds

3. **`scripts/database/add_system_admin_perms.py`** - Permission installer
   - Adds `view_admin_panel` permission
   - Adds `manage_system` permission
   - Assigns both to Administrator profile

### Modified Files

1. **`app/main.py`**

   - Added system router import
   - Added `/admin/system` route handler
   - Included system router in app

2. **`app/templates/partials/_nav.html`**
   - Added "System Admin" nav link
   - Shows only for users with `view_admin_panel` permission
   - Icon: shield-lock

## Dependencies

- **psutil** - Already in requirements.txt (system monitoring)
- **subprocess** - Built-in (process management)
- **Bootstrap 5.3** - UI framework
- **Bootstrap Icons** - UI icons

## Usage

### For Administrators

1. Log in with Administrator account
2. Click "System Admin" in navigation (shield icon)
3. View real-time system status
4. Use control buttons to manage services
5. Monitor processes and health checks
6. Review recent log files

### Service Control Workflow

**Restart API:**

1. Click "Restart API" button
2. Confirmation dialog appears
3. Executes `restart_all.ps1` script
4. Page shows reconnecting message
5. Auto-refresh resumes after 5 seconds

**Restart MediaMTX:**

1. Click "Restart" under MediaMTX
2. Stops all MediaMTX processes
3. Waits 2 seconds
4. Starts new MediaMTX instance
5. Status updates automatically

## Security Notes

- All endpoints require authentication
- Permission checks enforce access control
- Service control restricted to `manage_system` permission
- Process management limited to POS-Sim-UI related processes only
- Uses PowerShell scripts for safe service management

## Future Enhancements

Potential additions:

- Real-time log streaming
- Service health alerts
- Automatic service restart on failure
- Resource usage graphs/charts
- Service start/stop scheduling
- Email notifications for critical events
- Database backup/restore controls
- Configuration file editor

## Testing

To test:

1. Restart the application: `.\restart_all.ps1`
2. Navigate to http://localhost:8090/admin/system
3. Verify all metrics display correctly
4. Test service control buttons
5. Confirm auto-refresh works (5s interval)
