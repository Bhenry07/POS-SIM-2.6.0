# Admin Reports - System Health & Log Analysis

## Overview

The **Admin Reports** page is a comprehensive monitoring and diagnostic tool designed for system administrators to identify, analyze, and troubleshoot issues across all application components.

## Features

### 1. **System Health Score** (0-100)

- Real-time health calculation based on errors and warnings
- Color-coded status:
  - 🟢 **Excellent** (90-100): System operating optimally
  - 🟡 **Good** (75-89): Minor issues detected
  - 🟠 **Fair** (50-74): Multiple issues requiring attention
  - 🔴 **Poor** (0-49): Critical issues requiring immediate action

### 2. **Key Metrics Dashboard**

- **Total Errors**: Count of all ERROR-level log entries
- **Total Warnings**: Count of all WARNING-level entries
- **Files Analyzed**: Number of log files scanned
- **Analysis Time**: Performance metric showing scan duration

### 3. **Visual Analytics**

- **Issues by Category**: Bar chart showing error distribution across log categories
- **Issues Timeline**: Line chart tracking errors/warnings over time
- **Issue Type Distribution**: Doughnut chart showing breakdown by issue type

### 4. **Intelligent Recommendations**

- Automated suggestions based on detected patterns
- Examples:
  - Connection errors → Check network connectivity
  - Timeouts → Increase timeout thresholds
  - Stream failures → Verify MediaMTX and FFmpeg
  - Memory issues → Monitor system resources

### 5. **Detailed Issue Table**

- Recent 50 issues with full context
- Filterable by type, category, and timestamp
- Direct log file references
- Log line excerpts for quick diagnosis

### 6. **Flexible Time Ranges**

- Last Hour
- Last 6 Hours
- Last 24 Hours (default)
- Last 3 Days
- Last Week

### 7. **Category Filtering**

- All Categories (default)
- AI Logs
- Analytics Logs
- API Logs
- Debug Logs
- Error Logs
- RTSP Logs
- System Logs
- Transaction Logs
- Video Logs

## Log Analysis Patterns

The system automatically detects and categorizes the following issues:

### Errors

- **General Error**: Generic error messages
- **Exception**: Python exceptions and tracebacks
- **Failed Operation**: Operation failures
- **HTTP 5xx Error**: Server errors (500, 502, 503, 504)
- **Connection Error**: Network connection issues
- **Timeout**: Timeout events
- **Critical Error**: CRITICAL-level log entries

### Warnings

- **General Warning**: Standard warning messages
- **Deprecated Feature**: Use of deprecated code
- **Retry Attempt**: Automatic retry mechanisms
- **Missing Resource**: Missing files or resources

### Performance

- **Slow Operation**: Performance degradation
- **Memory Issue**: Memory-related problems
- **CPU Issue**: CPU utilization concerns
- **Disk Space**: Storage issues

### Transactions

- **Transaction Sent**: Successful transactions
- **Transaction Failed**: Failed transactions
- **Transaction Error**: Transaction-related errors

### Streams

- **Stream Stopped**: RTSP stream interruptions
- **Stream Failed**: Stream startup failures
- **FFmpeg Error**: FFmpeg processing errors
- **RTSP Error**: RTSP protocol errors

## API Endpoints

### GET `/api/reports/summary`

Get comprehensive log analysis summary.

**Query Parameters:**

- `hours`: Time range (default: 24)
- `category`: Optional log category filter

**Response:**

```json
{
  "time_range": {
    "hours": 24,
    "start": "2025-11-24T12:00:00",
    "end": "2025-11-25T12:00:00"
  },
  "summary": {
    "total_files": 221,
    "files_analyzed": 50,
    "total_errors": 15,
    "total_warnings": 8
  },
  "issue_breakdown": {
    "errors": {
      "General Error": 8,
      "Connection Error": 5,
      "Timeout": 2
    },
    "warnings": {
      "General Warning": 6,
      "Retry Attempt": 2
    }
  },
  "files": [...]
}
```

### GET `/api/reports/health-score`

Calculate overall system health based on logs.

**Query Parameters:**

- `hours`: Time range (default: 24)

**Response:**

```json
{
  "health_score": 85.5,
  "status": "good",
  "color": "#FFC40C",
  "metrics": {
    "errors": 15,
    "warnings": 8,
    "files_analyzed": 50
  },
  "recommendations": [
    "High number of connection errors detected - check network connectivity"
  ]
}
```

### GET `/api/reports/categories`

List available log categories with metadata.

**Response:**

```json
{
  "categories": [
    {
      "name": "Error Logs",
      "file_count": 12,
      "total_size_mb": 3.45,
      "latest_update": "2025-11-25T11:45:00"
    }
  ]
}
```

### GET `/api/reports/timeline`

Get issue timeline with time buckets.

**Query Parameters:**

- `hours`: Time range (default: 24)
- `interval_minutes`: Bucket size (default: 60)

**Response:**

```json
{
  "time_range_hours": 24,
  "interval_minutes": 60,
  "timeline": [
    {
      "start": "2025-11-24T12:00:00",
      "end": "2025-11-24T13:00:00",
      "errors": 3,
      "warnings": 1,
      "transactions": 45
    }
  ]
}
```

### GET `/api/reports/issues/{category}`

Get detailed issues for specific category.

**Path Parameters:**

- `category`: Log category name

**Query Parameters:**

- `hours`: Time range (default: 24)
- `limit`: Max issues (default: 100)

**Response:**

```json
{
  "category": "Error Logs",
  "total_issues": 15,
  "issue_counts": {
    "Connection Error": 5,
    "Timeout": 3
  },
  "issues": [
    {
      "type": "Connection Error",
      "line": "[ERROR] Connection refused to 192.168.1.100:8554",
      "timestamp": "2025-11-25T11:30:15",
      "file": "rtsp_error.log"
    }
  ]
}
```

## Usage Workflow

### 1. **Initial Assessment**

1. Navigate to **Admin Reports** page
2. Review **System Health Score** (target: 90+)
3. Check **Total Errors** and **Total Warnings**
4. Read **Recommendations** section

### 2. **Deep Analysis**

1. Use **Time Range** selector to focus on specific period
2. Filter by **Category** if investigating specific subsystem
3. Review **Issues by Category** chart to identify problem areas
4. Examine **Issues Timeline** to spot patterns

### 3. **Issue Investigation**

1. Scroll to **Recent Issues** table
2. Click on issue types to see details
3. Note log file names for direct file access
4. Copy log line excerpts for further analysis

### 4. **Troubleshooting**

1. Follow recommendations from the system
2. Check corresponding log files in `Logs/` directory
3. Use Debug page for live system state
4. Apply fixes and monitor health score improvement

## Best Practices

### For Daily Monitoring

- Check health score at start of day
- Review with **Last 24 Hours** time range
- Set up email alerts for score < 75
- Track trends over multiple days

### For Incident Response

- Switch to **Last Hour** or **Last 6 Hours**
- Use category filtering to isolate subsystem
- Export issue details for team collaboration
- Document patterns and resolutions

### For Performance Tuning

- Monitor **Analysis Time** metric
- Review **Performance** category issues
- Use timeline to identify peak load periods
- Correlate with transaction volumes

## Access Control

- **Permission Required**: `view_admin_panel`
- **Visibility**: Only shown to users with admin permissions
- **Menu Location**: Main navigation (admin users only)

## Technical Details

### Log File Processing

- Scans up to 50 most recent log files per query
- Analyzes up to 10,000 lines per file
- Uses regex pattern matching for issue detection
- Supports UTF-8 encoding with fallback

### Performance Optimization

- Parallel API calls for faster loading
- Cached Chart.js instances for smooth updates
- Auto-refresh every 5 minutes
- Lazy loading of detailed issues

### Browser Compatibility

- Modern browsers (Chrome, Firefox, Edge, Safari)
- Requires JavaScript enabled
- Responsive design for various screen sizes
- Chart.js 4.4.0 for visualizations

## Troubleshooting

### "No log files found"

- Verify time range selection
- Check if any services have run recently
- Ensure log files exist in `Logs/` directory

### "Failed to load report data"

- Check FastAPI server is running
- Verify `/api/reports/*` endpoints are accessible
- Check browser console for JavaScript errors

### Health score stuck at 100

- No issues detected (system healthy)
- Verify logging is properly configured
- Check if log rotation has cleared old files

### Charts not displaying

- Ensure Chart.js library is loaded
- Check browser console for errors
- Try refreshing the page (Ctrl+F5)

## Future Enhancements

### Planned Features

- [ ] Export reports to PDF/CSV
- [ ] Scheduled report generation
- [ ] Email digest of daily health
- [ ] Custom alert thresholds
- [ ] Comparison with historical data
- [ ] ML-based anomaly detection

### Integration Goals

- [ ] Slack/Teams notifications
- [ ] Grafana dashboard export
- [ ] Elasticsearch/Kibana integration
- [ ] Automated incident tickets

## Related Documentation

- [Health Monitoring System](../monitoring/HEARTBEAT_MONITORING.md)
- [Logging Configuration](../system/LOGGING_CONFIGURATION.md)
- [Debug Tools Guide](../guides/DEBUG_TOOLS.md)
- [System Admin Panel](../admin/SYSTEM_ADMIN.md)

## Support

For issues or questions about the Admin Reports feature:

1. Check the troubleshooting section above
2. Review related log files in `Logs/Error Logs/`
3. Contact system administrator
4. File a bug report with screenshots and error details
