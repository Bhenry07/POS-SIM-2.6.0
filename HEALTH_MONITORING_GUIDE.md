# Health Monitoring System - Testing Guide

## Overview

The health monitoring system automatically detects when transactions or video streams stop and sends email alerts using the configured SMTP settings.

## Features Implemented

### 1. Transaction Monitoring

- Monitors transaction heartbeat every 30 seconds
- Sends alert email if no transactions for 5 minutes (300 seconds)
- Automatically sends recovery email when transactions resume

### 2. Video Stream Monitoring

- Checks RTSP stream status every 30 seconds
- Sends alert email if all streams have stopped
- Automatically sends recovery email when streams restart

### 3. Email Notifications

- Uses existing SMTP configuration from `data/config.json`
- Sends HTML-formatted alert emails with detailed information
- Includes recommended troubleshooting actions
- Respects alert preferences (alert_transaction_stopped, alert_stream_stopped)

## Files Modified/Created

### Created:

1. **app/services/health_monitor.py** - Main health monitoring service
2. **app/routers/health.py** - Health monitoring API endpoints

### Modified:

1. **app/services/sender.py** - Added transaction heartbeat calls
2. **app/main.py** - Added health monitor startup/shutdown hooks and health router

## Testing Instructions

### 1. Verify Health Monitor Started

After starting the application, check the console output:

```
[STARTUP] Health monitoring started
```

### 2. Check Health Status

```bash
curl http://localhost:8000/api/health/status
```

Expected response:

```json
{
  "monitoring_active": true,
  "last_transaction_time": 1732456789.123,
  "last_stream_check_time": 1732456790.456,
  "transaction_alert_sent": false,
  "stream_alert_sent": false,
  "transaction_timeout_seconds": 300,
  "stream_check_interval_seconds": 60
}
```

### 3. Test Transaction Alert Email

Send a test transaction alert:

```bash
curl -X POST http://localhost:8000/api/health/test-transaction-alert
```

Check your email (configured in `smtp_test_email`) for test alert.

### 4. Test Stream Alert Email

Send a test stream alert:

```bash
curl -X POST http://localhost:8000/api/health/test-stream-alert
```

Check your email for test alert.

### 5. Test Real Transaction Monitoring

1. Start transaction generation
2. Verify transactions are being sent (check sender.log)
3. Stop transaction generation
4. Wait 5+ minutes
5. Check email for automatic alert

Expected email subject: "⚠️ POS Simulator Alert - Transactions Stopped"

### 6. Test Real Stream Monitoring

1. Start RTSP streams
2. Stop all streams
3. Wait ~30-60 seconds
4. Check email for automatic alert

Expected email subject: "⚠️ POS Simulator Alert - Video Streams Stopped"

## Configuration

### SMTP Settings (data/config.json)

```json
{
  "smtp_server": "smtp.gmail.com",
  "smtp_port": 587,
  "smtp_use_tls": true,
  "smtp_username": "your-email@gmail.com",
  "smtp_password": "your-app-password",
  "smtp_from_email": "noreply@yourcompany.com",
  "smtp_from_name": "POS Simulator",
  "smtp_test_email": "admin@yourcompany.com",
  "alert_transaction_stopped": true,
  "alert_stream_stopped": true
}
```

### Alert Preferences

- `alert_transaction_stopped`: Enable/disable transaction stoppage alerts (default: true)
- `alert_stream_stopped`: Enable/disable video stream stoppage alerts (default: true)

## Monitoring Thresholds

### Transaction Timeout

- **Default**: 300 seconds (5 minutes)
- **Location**: `health_monitor.transaction_timeout`
- Transaction alert sent if no transactions for this duration

### Stream Check Interval

- **Default**: 60 seconds (1 minute)
- **Location**: `health_monitor.stream_check_interval`
- How often to check stream status

## Email Alert Examples

### Transaction Stopped Alert

**Subject**: ⚠️ POS Simulator Alert - Transactions Stopped

**Content**:

- Last Transaction timestamp
- Time elapsed since last transaction
- Detection time
- Recommended troubleshooting actions

### Stream Stopped Alert

**Subject**: ⚠️ POS Simulator Alert - Video Streams Stopped

**Content**:

- Total streams configured
- Active streams count (0)
- Detection time
- Recommended troubleshooting actions

### Recovery Alert

**Subject**: ✅ POS Simulator - [Service] Resumed

Sent automatically when service recovers:

- Transactions resume after alert was sent
- Streams restart after alert was sent

## Troubleshooting

### Health Monitor Not Starting

1. Check console for error messages during startup
2. Verify `health_monitor.py` exists in `app/services/`
3. Check that `health_router.py` is imported in `main.py`

### Alerts Not Sending

1. Verify SMTP configuration in `data/config.json`
2. Test SMTP connection from Notifications page in UI
3. Check Error Logs for SMTP failures
4. Verify `smtp_test_email` is set correctly
5. Check alert preferences are enabled

### False Alerts

1. Increase `transaction_timeout` if normal gaps exceed 5 minutes
2. Check that heartbeat calls are being made in `sender.py`
3. Verify health monitor is receiving heartbeat updates

### Stream Alerts on Startup

**Issue:** Receiving stream stoppage alert immediately after starting application before any streams are started.

**Solution:** Health monitor now only sends stream alerts when:

- Streams were previously running (heartbeat was set)
- Streams are now stopped
- This prevents false alerts on application startup when no streams have been configured yet

## API Endpoints

### GET /api/health/status

Get current health monitoring status and metrics.

### POST /api/health/test-transaction-alert

Manually trigger a test transaction alert email.

### POST /api/health/test-stream-alert

Manually trigger a test stream alert email.

### POST /api/health/start

Manually start health monitoring (if stopped).

### POST /api/health/stop

Manually stop health monitoring.

## Next Steps

After verifying health monitoring works:

1. Run extended test (24-48 hours) to verify reliability
2. Fine-tune thresholds based on normal operation patterns
3. Add additional alert types as needed (disk space, CPU, memory)
4. Consider adding webhook notifications for integration with monitoring tools

## Notes

- Health monitor starts automatically with application
- Runs in background asyncio task
- Checks every 30 seconds
- Does not impact transaction or streaming performance
- Recovery emails sent automatically when issues resolve
