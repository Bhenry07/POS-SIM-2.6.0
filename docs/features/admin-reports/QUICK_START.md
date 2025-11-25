# Admin Reports - Quick Start Guide

## Accessing Reports

1. **Login as Admin**

   - Ensure your account has `view_admin_panel` permission
   - Navigate to the application: http://localhost:8090

2. **Open Reports Page**
   - Look for **Admin Reports** in the sidebar navigation
   - Click to open the reports dashboard
   - If not visible, verify admin permissions

## Understanding the Dashboard

### Health Score (Top Card)

```
🟢 90-100: Excellent  → System healthy, no action needed
🟡 75-89:  Good      → Minor issues, monitor closely
🟠 50-74:  Fair      → Multiple issues, investigate soon
🔴 0-49:   Poor      → Critical issues, immediate action required
```

### Key Metrics (4 Cards)

- **Total Errors**: Red number - critical issues count
- **Total Warnings**: Yellow number - non-critical issues
- **Files Analyzed**: Blue number - log files scanned
- **Analysis Time**: Green text - how long scan took

### Charts (3 Visualizations)

1. **Issues by Category** (Bar Chart)

   - Shows which log categories have most issues
   - Hover to see exact counts

2. **Issues Timeline** (Line Chart)

   - Red line = Errors over time
   - Yellow line = Warnings over time
   - Helps identify when issues started

3. **Issue Type Distribution** (Donut Chart)
   - Breakdown of specific issue types
   - Click legend to show/hide types

### Recommendations Box (Yellow)

- Automated suggestions based on detected patterns
- Prioritized list of actions to take
- Only appears when issues are detected

### Recent Issues Table

- Last 50 issues across all logs
- Columns:
  - **Type**: Issue classification
  - **Category**: Which log file
  - **Timestamp**: When it occurred
  - **Details**: Log message excerpt
  - **Log File**: Source filename

## Common Workflows

### Daily Health Check (2 minutes)

```bash
1. Open Reports page
2. Check Health Score (target: 90+)
3. Review Total Errors (target: 0)
4. Read Recommendations (if any)
5. Done ✓
```

### Investigating High Error Count

```bash
1. Change Time Range to "Last Hour"
2. Look at "Issues by Category" chart
3. Identify highest bar (problem area)
4. Use Category Filter to focus on that log
5. Review Recent Issues table for specifics
6. Note file names and timestamps
7. Open log files directly for full context
```

### Finding When Issues Started

```bash
1. Set Time Range to "Last 24 Hours"
2. Examine Issues Timeline chart
3. Look for spikes in red (errors) or yellow (warnings)
4. Note the time when spike occurred
5. Adjust time range to focus on that period
6. Review issues table for root cause
```

### Monitoring Stream Health

```bash
1. Set Category Filter to "RTSP Logs"
2. Check for "Stream Failed" or "FFmpeg Error"
3. Review timeline for patterns
4. If issues found:
   - Check /rtsp-settings page
   - Verify MediaMTX is running
   - Review RTSP stream URLs
```

### Transaction Monitoring

```bash
1. Set Category Filter to "Transaction Logs"
2. Look for "Transaction Failed" issues
3. Check if terminals are running
4. Verify in /multi-vertical page
5. Review transaction settings
```

## Quick Filters

### Time Ranges (Use Cases)

| Range         | When to Use                           |
| ------------- | ------------------------------------- |
| Last Hour     | Just started services, recent changes |
| Last 6 Hours  | Current work session monitoring       |
| Last 24 Hours | Daily health check (default)          |
| Last 3 Days   | Tracking recurring issues             |
| Last Week     | Trend analysis, pattern detection     |

### Categories (What They Show)

| Category         | Contains                            |
| ---------------- | ----------------------------------- |
| AI Logs          | YOLOv8 detection, model operations  |
| Analytics Logs   | Video analysis, cue detection       |
| API Logs         | HTTP requests, endpoint errors      |
| Debug Logs       | Development diagnostics             |
| Error Logs       | Critical failures, exceptions       |
| RTSP Logs        | Stream health, MediaMTX issues      |
| System Logs      | Service status, startup/shutdown    |
| Transaction Logs | Transaction sending, generation     |
| Video Logs       | Video processing, FFmpeg operations |

## Understanding Issue Types

### Critical (Immediate Action)

- ⚠️ **Connection Error**: Services can't communicate
- ⚠️ **Critical Error**: System-level failures
- ⚠️ **HTTP 5xx Error**: Server crashes

### High Priority (Investigate Soon)

- 🔴 **Exception**: Code errors, need fixing
- 🔴 **Failed Operation**: Features not working
- 🔴 **Stream Failed**: RTSP streams down

### Medium Priority (Monitor)

- 🟡 **Timeout**: Performance issues
- 🟡 **Missing Resource**: Config or file issues
- 🟡 **Retry Attempt**: Auto-recovery happening

### Low Priority (Informational)

- 🔵 **General Warning**: Minor concerns
- 🔵 **Deprecated Feature**: Code updates needed

## Interpreting Recommendations

### Connection Errors Detected

```
→ Action: Check network connectivity
  1. Verify services are running (Services page)
  2. Check MediaMTX status (port 8554)
  3. Verify IP addresses in RTSP settings
  4. Test with curl or browser
```

### Multiple Timeouts

```
→ Action: Increase timeout thresholds
  1. Go to Settings page
  2. Increase transaction_timeout_seconds
  3. Adjust stream_timeout_seconds
  4. Restart services
```

### Stream Failures

```
→ Action: Verify MediaMTX and FFmpeg
  1. Check Services page - both should be green
  2. Restart MediaMTX if needed
  3. Verify FFmpeg is in system PATH
  4. Check RTSP port 8554 is available
```

### Memory Issues

```
→ Action: Monitor system resources
  1. Open Task Manager (Windows)
  2. Check RAM usage
  3. Look for memory leaks (gradually increasing)
  4. Consider restarting services
  5. Review video resolution settings (lower = less RAM)
```

## Pro Tips

### 🎯 Best Practices

1. **Check daily**: Make health score part of your routine
2. **Set baseline**: Know your normal error count (often 0-5)
3. **Use categories**: Don't analyze all logs at once
4. **Track patterns**: Note when issues occur (time of day, after changes)
5. **Keep notes**: Document what fixes worked

### 🚀 Power User Features

1. **Auto-refresh**: Page updates every 5 minutes automatically
2. **Parallel analysis**: Multiple filters work together
3. **Chart interactions**: Click legends to hide/show data
4. **Quick timestamps**: All times shown in local timezone

### ⚡ Keyboard Shortcuts

- `Ctrl+R` or `F5`: Manual refresh
- `Ctrl+F`: Search in issues table (browser find)
- `Ctrl+Shift+I`: Open browser DevTools for API inspection

## Troubleshooting

### "No data showing"

✓ Ensure time range includes when services were running
✓ Check if debug logging is enabled (Logging Config page)
✓ Verify log files exist in `Logs/` directory

### "Health score is 100 but I see errors"

✓ This is normal! Score calculation uses weighted formula
✓ Few errors won't drop score below 90
✓ Focus on Total Errors count instead

### "Charts not loading"

✓ Wait for "Loading..." to finish
✓ Refresh page (Ctrl+F5)
✓ Check browser console for JavaScript errors
✓ Ensure JavaScript is enabled

### "Can't access Reports page"

✓ Verify you're logged in as admin
✓ Check permissions in User Management
✓ Admin Reports only visible to admin users

## Next Steps

After reviewing reports:

1. **If Health Score < 75**:

   - Follow recommendations immediately
   - Check Services page for red statuses
   - Review recent configuration changes

2. **If Errors > 10**:

   - Use category filter to identify source
   - Check corresponding system page
   - Consider restarting affected services

3. **If No Issues**:
   - System is healthy ✓
   - Continue normal operations
   - Check back tomorrow

## Getting Help

Need assistance interpreting reports?

1. **Check Documentation**:

   - Full guide: `docs/features/admin-reports/ADMIN_REPORTS.md`
   - Logging config: `docs/features/monitoring/LOGGING_CONFIGURATION.md`

2. **Export Data**:

   - Take screenshots of charts
   - Copy issue table rows
   - Note health score and metrics

3. **Contact Support**:
   - Provide health score
   - Include time range used
   - Share recommendations shown
   - Attach relevant log files

---

**Remember**: The Reports page is your command center for system health. Check it often, act on recommendations, and keep that health score high! 🎯
