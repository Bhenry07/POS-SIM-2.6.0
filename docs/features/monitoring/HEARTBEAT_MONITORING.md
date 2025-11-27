# Heartbeat-Based Health Monitoring System

## Overview

The POS Simulator now includes a **heartbeat-based health monitoring system** that provides reliable application health checks and prevents false-positive notifications.

## Problem Solved

**Previous Issue**: The system was sending email notifications immediately when services started or stopped, resulting in:

- ✉️ Email spam during normal app restarts
- ⚠️ False alerts when the app was working fine
- 🔄 Notifications triggered by routine maintenance

**Solution**: Implemented a heartbeat system that:

- 💓 Sends heartbeats every 1 minute when app is running
- ⏱️ Only triggers alert if **3 consecutive heartbeats are missed** (3+ minutes of inactivity)
- ✅ Prevents false positives during normal starts/stops

## How It Works

### Heartbeat Loop

The health monitor runs a background task that:

1. **Sends heartbeat every 60 seconds**

   - Updates `last_heartbeat_time` timestamp
   - Logs: `"Application heartbeat sent"`

2. **Monitoring loop checks every 30 seconds**

   - Calculates time since last heartbeat
   - If `time_since_heartbeat > 180 seconds` → sends alert
   - Tracks missed heartbeats (expected: 1/minute)

3. **Alert triggers only after timeout**
   - 3 minutes = 3 missed heartbeats
   - Email sent: "🚨 POS Simulator - Application Not Responding"
   - Includes diagnostic details

### Recovery Detection

When the application resumes after an alert:

1. Next heartbeat updates timestamp
2. System detects `heartbeat_alert_sent == True`
3. Sends recovery email: "✅ POS Simulator - Application Resumed"
4. Resets alert flag

## Configuration

### Heartbeat Settings

Located in `app/services/health_monitor.py`:

```python
self.heartbeat_interval = 60      # Send heartbeat every 60 seconds
self.heartbeat_timeout = 180      # Alert if no heartbeat for 3 minutes
```

### Alert Settings

Configure in Web UI → **Notifications** page:

- ✅ **Application Not Responding** (checked by default)

  - Most reliable health check
  - Based on heartbeat timeout
  - Recommended for production

- 🎥 **Stream Stopped** (legacy, can disable)
- 📄 **Transactions Stopped** (legacy, can disable)

## Email Alert Details

### Alert Email Content

When heartbeat timeout occurs, email includes:

- **Last Heartbeat**: Timestamp of last successful heartbeat
- **Time Elapsed**: Minutes since last heartbeat
- **Heartbeat Timeout**: Configured timeout threshold (3 minutes)
- **Missed Heartbeats**: Number of expected heartbeats that were missed
- **Detection Time**: When the alert was triggered

### Recommended Actions (included in email)

- ✓ Check if the application process is still running
- ✓ Review System Logs for errors or crashes
- ✓ Check server resource usage (CPU, memory, disk)
- ✓ Verify network connectivity
- ✓ Restart the application if necessary

## API Endpoints

### Get Health Status

```bash
GET /api/health/status
```

**Response**:

```json
{
  "monitoring_active": true,
  "heartbeat": {
    "last_heartbeat_time": 1732589400.123,
    "time_since_heartbeat_seconds": 45,
    "heartbeat_interval_seconds": 60,
    "heartbeat_timeout_seconds": 180,
    "heartbeat_alert_sent": false
  },
  "legacy": {
    "last_transaction_time": 1732589380.456,
    "last_stream_check_time": 1732589395.789,
    ...
  }
}
```

### Start Monitoring

```bash
POST /api/health/start
```

Starts the health monitoring service (heartbeat + monitoring loops).

### Stop Monitoring

```bash
POST /api/health/stop
```

Stops all health monitoring tasks.

## Implementation Details

### Startup Sequence

1. Application calls `health_monitor.start_monitoring()`
2. Heartbeat timestamp initialized immediately
3. Two async tasks launched:
   - `_heartbeat_loop()`: Updates timestamp every 60s
   - `_monitor_loop()`: Checks for timeouts every 30s
4. Monitor waits 30s before first check (grace period)

### Code Locations

- **Health Monitor**: `app/services/health_monitor.py`
- **API Endpoints**: `app/routers/health.py`
- **UI Settings**: `app/templates/pages/notifications.html`
- **Integration**: `app/main.py` (startup), `app/services/service_manager.py`

### Key Methods

```python
# Update heartbeat (called by background loop)
health_monitor.update_application_heartbeat()

# Check for missed heartbeats
await health_monitor._check_heartbeat_health()

# Send alert email
await health_monitor._send_alert(
    subject="🚨 POS Simulator - Application Not Responding",
    alert_type="application_stopped",
    details={...}
)
```

## Migration from Legacy System

### Legacy System (Disabled)

The old system monitored:

- Transaction activity (5-minute timeout)
- Stream activity (manual checks)

These checks are **disabled by default** in the new system but remain in code for compatibility:

```python
# Legacy checks (commented out in _monitor_loop)
# await self._check_transaction_health()
# await self._check_stream_health()
```

### Advantages of Heartbeat System

| Feature         | Legacy                   | Heartbeat                    |
| --------------- | ------------------------ | ---------------------------- |
| False Positives | High (start/stop emails) | Low (requires 3 min timeout) |
| Detection Speed | Varies by service        | Consistent (3 minutes)       |
| Reliability     | Service-dependent        | Application-level            |
| Configuration   | Multiple settings        | Single timeout value         |
| Email Spam      | During restarts          | Only on true failures        |

## Testing

### Test Heartbeat Alert (Manual)

```bash
POST /api/health/test-transaction-alert
```

Sends a test email to verify alert configuration.

### Simulate Timeout (Development)

1. Stop the heartbeat loop manually
2. Wait 3 minutes
3. Monitor should detect timeout and send alert

### Verify in Logs

```
[HEALTH-MONITOR] Health monitoring started (heartbeat interval: 60s, timeout: 180s)
[HEALTH-MONITOR] Application heartbeat sent
[HEALTH-MONITOR] Application heartbeat sent
...
```

After 3 minutes of no heartbeats:

```
[HEALTH-MONITOR] Application heartbeat timeout - no heartbeat for 3 minutes
```

## Production Recommendations

1. **Enable Application Not Responding Alert**

   - Most reliable health check
   - Low false-positive rate

2. **Disable Legacy Alerts** (optional)

   - Stream Stopped
   - Transactions Stopped
   - Use heartbeat as primary indicator

3. **Configure SMTP Settings**

   - Test email delivery before production
   - Use dedicated monitoring email address
   - Set up email filters for POS Simulator alerts

4. **Monitor Health Status API**
   - Integrate with external monitoring tools
   - Track `time_since_heartbeat_seconds`
   - Alert if monitoring becomes inactive

## Troubleshooting

### Not Receiving Alerts

1. Check SMTP settings in Notifications page
2. Verify `alert_application_stopped` is checked
3. Confirm health monitoring is active: `GET /api/health/status`
4. Review logs for "Application heartbeat sent"

### Receiving Too Many Alerts

1. Increase `heartbeat_timeout` (default: 180s)
2. Check server resources (CPU, memory)
3. Review logs for crashes or exceptions

### Heartbeat Not Running

1. Verify `monitoring_active: true` in API response
2. Check logs for "Health monitoring started"
3. Ensure application startup calls `start_monitoring()`

## Future Enhancements

Potential improvements for the heartbeat system:

- 🔧 Configurable heartbeat interval via UI
- 📊 Heartbeat history dashboard
- 🌐 Webhook support for alerts
- 📱 SMS/Slack notification options
- 📈 Uptime tracking and statistics

---

**Last Updated**: November 25, 2025  
**Version**: 1.0  
**Status**: Production Ready
