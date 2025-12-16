# POS-Sim-UI System Manager GUI - User Guide

## Overview

The **System Manager GUI** is a unified graphical control center that combines all terminal windows into one easy-to-use interface. It provides:

- ✅ **One-click start/stop** for server and watchdog
- ✅ **Real-time status monitoring** of all services
- ✅ **Live log viewing** in tabbed interface
- ✅ **Health alerts** and error notifications
- ✅ **Integrated web UI** viewer
- ✅ **System tray** support for background operation

---

## Quick Start

### Launch the GUI

**Method 1: Double-click**
```
START_MANAGER_GUI.bat
```

**Method 2: PowerShell**
```powershell
.\START_MANAGER_GUI.ps1
```

**Method 3: Python Direct**
```powershell
.\.venv\Scripts\python.exe system_manager_gui.py
```

---

## Interface Overview

### 1. Header Section
- **System Status Indicator**: Shows overall system health
  - 🟢 Green: All services running and healthy
  - 🟡 Orange: Server running without watchdog
  - 🔴 Red: Server frozen or not responding
  - ⚫ Gray: Services stopped

### 2. Control Panel

#### Server Controls
- **▶ Start Server**: Starts the FastAPI web server
- **■ Stop Server**: Stops the web server
- **↻ Restart Server**: Restarts the web server (stop + start)

#### Watchdog Controls
- **🛡️ Start Watchdog**: Starts the monitoring watchdog
- **🛑 Stop Watchdog**: Stops the watchdog

#### Combined Controls
- **🚀 Start All Services**: Starts both server and watchdog (recommended)
- **⏹ Stop All Services**: Stops all running services

#### Quick Actions
- **🌐 Open Web UI**: Opens http://localhost:8090 in your browser
- **📋 View Logs Folder**: Opens the Logs folder in file explorer

### 3. Status Panel

Real-time status display showing:

**Server:**
- Status indicator (Running/Not Running)
- Process ID (PID)
- Uptime counter
- Responsiveness status (Responding/Not Responding)

**Watchdog:**
- Status indicator (Active/Not Running)
- Process ID (PID)
- Uptime counter
- Last health check time

### 4. Tabbed Interface

#### Tab 1: 📟 Server Output
- Live output from the FastAPI/Uvicorn server
- Shows startup messages, HTTP requests, errors
- Dark theme with syntax highlighting
- Auto-scrolls to latest output

#### Tab 2: 🛡️ Watchdog Log
- Live output from the watchdog monitor
- Shows health checks, freeze detection, restart actions
- All watchdog activity is logged here

#### Tab 3: 🚨 Alerts & Errors
- Critical alerts and error messages
- Highlights:
  - Server freeze detection
  - Failed health checks
  - Service crashes
  - Connection errors
- Red background for immediate visibility

#### Tab 4: 📜 System Log
- System Manager internal log
- Shows GUI actions (start/stop/restart)
- Useful for troubleshooting

#### Tab 5: 🌐 Web UI
- **Embedded web browser** showing the POS-Sim-UI interface
- Full functionality of the web application
- Built-in toolbar with:
  - 🔄 Refresh button
  - 🏠 Home button
- No need to open external browser!

---

## Usage Scenarios

### Scenario 1: Starting Everything (Recommended)

1. Launch the GUI: `START_MANAGER_GUI.bat`
2. Click **🚀 Start All Services**
3. Wait 10-15 seconds for services to initialize
4. Status panel will show:
   - Server: 🟢 Running
   - Watchdog: 🟢 Active
5. Switch to **🌐 Web UI** tab to use the application

### Scenario 2: Monitoring Services

The GUI automatically monitors services every 2 seconds:
- Check **Status Panel** for current state
- Watch **📟 Server Output** for activity
- Monitor **🛡️ Watchdog Log** for health checks
- **🚨 Alerts** tab will show any problems

### Scenario 3: Server Frozen (Midnight Issue)

When the midnight freeze occurs:

1. **Status Panel** will show: Server 🔴 Not Responding
2. **🚨 Alerts** tab will show warnings
3. **Watchdog automatically restarts** (3-4 minutes)
4. You'll see in **🛡️ Watchdog Log**:
   ```
   [00:02] Server health check: FAILED (1/3)
   [00:03] Server health check: FAILED (2/3)
   [00:04] Server health check: FAILED (3/3)
   [00:04] FREEZE DETECTED
   [00:04] RESTARTING SERVER
   [00:05] Server restarted successfully
   ```
5. **Status Panel** returns to: Server 🟢 Running
6. **No action needed from you!**

### Scenario 4: Manual Restart

If you need to manually restart the server:

1. Click **↻ Restart Server**
2. Watch **Server Output** tab for startup
3. Wait for "Uvicorn running" message
4. Status panel shows 🟢 Running

### Scenario 5: Stopping for Maintenance

When you need to stop everything:

1. Click **⏹ Stop All Services**
2. Confirm in dialog (if prompted)
3. Both services stop gracefully
4. Status panel shows ⚫ Not Running

### Scenario 6: Running in Background

You can minimize the GUI to system tray:

1. Click **X** to close window
2. Select **No** when asked "Stop all services?"
3. GUI minimizes to system tray icon
4. Services continue running in background
5. Right-click tray icon to restore window
6. Services remain monitored even when minimized!

---

## Features in Detail

### Real-Time Monitoring

The GUI uses background threads to:
- Check process status every 2 seconds
- Monitor server responsiveness every 2 seconds
- Tail log files for new entries
- Update displays automatically

### Log Display Features

- **Auto-scroll**: Always shows latest output
- **Color coding**: Different colors for different log types
- **Timestamping**: All messages include timestamp
- **Search**: Use Ctrl+F to search in logs
- **Copy**: Select and copy text from logs

### Health Alerting

Automatic alerts for:
- ❌ Server freeze detection
- ❌ Health check failures (3 consecutive)
- ❌ Service crashes
- ❌ Port conflicts
- ❌ Connection timeouts
- ⚠️ Server running without watchdog protection

### Process Management

The GUI manages processes intelligently:
- **Clean startup**: Checks for port conflicts
- **Graceful shutdown**: Gives processes time to clean up
- **Force kill**: After timeout, forces termination
- **Multi-process**: Handles multiple instances
- **PID tracking**: Shows process IDs for debugging

---

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| **Ctrl+S** | Start All Services |
| **Ctrl+Q** | Stop All Services |
| **Ctrl+R** | Restart Server |
| **Ctrl+W** | Start Watchdog |
| **Ctrl+L** | Open Logs Folder |
| **Ctrl+F** | Find in current tab |
| **F5** | Refresh Web UI tab |

---

## System Tray

When minimized to system tray:

- ✅ GUI continues monitoring services
- ✅ Services keep running
- ✅ Health checks continue
- ✅ Logs keep updating

**Tray menu:**
- Show Manager: Restore window
- Exit: Stop services and close

**Tray notifications:**
- Service start/stop events
- Health alerts
- Freeze detection

---

## Troubleshooting

### Issue: GUI won't start

**Solution 1**: Check Python and PyQt5
```powershell
.\.venv\Scripts\pip install PyQt5 PyQtWebEngine
```

**Solution 2**: Check for errors
```powershell
.\.venv\Scripts\python.exe system_manager_gui.py
```
Look for error messages in console.

### Issue: Can't start server (Port in use)

**Symptom**: Error says port 8090 already in use

**Solution**: Kill existing process
```powershell
Get-NetTCPConnection -LocalPort 8090 | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```

Then click **▶ Start Server** again.

### Issue: Watchdog not detecting server

**Check**: 
1. Watchdog status shows 🟢 Active
2. Watchdog log shows "Server health check: OK" every 60 seconds
3. Server status shows 🟢 Running and Responding

If watchdog shows "FAILED" checks but server is running:
- Server might be frozen
- Wait for 3 failures (3 minutes)
- Watchdog will auto-restart

### Issue: Web UI tab shows error

**Solution**: 
1. Ensure server is running (Status panel: 🟢 Running)
2. Click 🔄 Refresh button in Web UI toolbar
3. Click 🏠 Home button to reload main page
4. If still failing, restart server: **↻ Restart Server**

### Issue: Logs not updating

**Solution**:
1. Check that services are actually running
2. Check Logs folder exists: `Logs\watchdog.log`
3. Restart GUI to reinitialize log readers
4. Check file permissions on Logs folder

### Issue: GUI freezing

**Rare issue** - if GUI becomes unresponsive:
1. Close GUI (Task Manager if needed)
2. Services will continue running
3. Relaunch GUI: `START_MANAGER_GUI.bat`
4. GUI will reconnect to running services

---

## Best Practices

### For Daily Use

1. **Always use "Start All Services"**
   - Don't start server without watchdog
   - Watchdog protects against midnight freeze

2. **Keep GUI open or minimized**
   - Provides monitoring
   - Shows alerts immediately
   - Easy access to controls

3. **Check Alerts tab daily**
   - Review any warnings
   - Verify watchdog is working
   - Look for patterns

### For 24/7 Operation

1. **Start services via GUI**
2. **Minimize to system tray**
3. **Leave GUI running** (low resource usage)
4. **Check daily** for alerts
5. **Monitor watchdog log** for midnight restarts

### For Troubleshooting

1. **Check Status Panel first**
   - Shows immediate state
   - Identifies what's down

2. **Review Alerts tab**
   - See recent problems
   - Check error messages

3. **Check Server Output**
   - Look for startup errors
   - Check for exceptions

4. **Check Watchdog Log**
   - Verify health checks
   - Look for restarts

5. **Use System Log**
   - See GUI actions
   - Track start/stop history

---

## Advanced Features

### Custom Configuration

Edit `system_manager_gui.py` to customize:
- Monitoring interval (default: 2 seconds)
- Health check timeout (default: 3 seconds)
- Log line limit (default: 1000 lines)
- Color schemes
- Window size and position

### Multiple Instances

You can run multiple instances:
- Each monitors the same services
- Changes in one reflect in all
- Useful for multi-monitor setups

### Remote Monitoring

The GUI can potentially monitor remote servers:
- Edit server URLs in code
- Change localhost to IP address
- Requires network access

---

## Integration with Existing Scripts

The GUI **coexists** with existing scripts:

### You can still use:
- ✅ `START_SERVER_WITH_WATCHDOG.bat` (command line)
- ✅ `STOP_ALL.bat` (stops services)
- ✅ `start_web.ps1` (server only)
- ✅ `start_watchdog.ps1` (watchdog only)

### GUI detects services started externally:
- If you start server via command line
- GUI will detect it and show status
- You can stop/restart via GUI
- All monitoring works the same

---

## Performance

### Resource Usage
- **Memory**: ~100-150 MB
- **CPU**: <1% when idle
- **Disk**: Minimal (only log reading)

### Monitoring Overhead
- Status checks: Every 2 seconds
- Log reading: Every 1 second
- HTTP check: Every 2 seconds (3 second timeout)
- **Impact**: Negligible on server performance

---

## Comparison: GUI vs Command Line

| Feature | Command Line | GUI Manager |
|---------|--------------|-------------|
| **Start Services** | Separate terminals | One click |
| **Stop Services** | Find & close windows | One click |
| **Status Visibility** | Task Manager | Real-time panel |
| **Log Viewing** | Separate files | Tabbed interface |
| **Health Alerts** | Check logs manually | Automatic alerts tab |
| **Web UI Access** | External browser | Built-in viewer |
| **Process Management** | Manual PID tracking | Automatic |
| **Background Operation** | Minimized windows | System tray |
| **Learning Curve** | Low | Very low |
| **Ease of Use** | Medium | High |

---

## Updates and Changes

### Version History

**v1.0 (2025-12-13)**
- Initial release
- All core features implemented
- Server and watchdog management
- Real-time monitoring
- Tabbed log interface
- Integrated web viewer
- System tray support

### Future Enhancements

Planned features:
- 📊 Performance graphs (CPU, memory, requests)
- 📈 Uptime statistics and reporting
- 🔔 Email/SMS alert notifications
- 📅 Scheduled restarts
- 🔍 Advanced log filtering and search
- 💾 Log export functionality
- 🎨 Customizable themes
- 📱 Remote control via mobile app

---

## Support

### Getting Help

1. **Check this guide** first
2. **Review logs** in Alerts tab
3. **Check Status Panel** for clues
4. **Try restart** via GUI
5. **Check existing documentation**:
   - MIDNIGHT_FREEZE_FIX_README.md
   - QUICK_START.txt
   - RESOLUTION_SUMMARY_2025-12-13.md

### Reporting Issues

If you find a bug:
1. Note what you were doing
2. Check System Log tab
3. Check Alerts tab for errors
4. Copy relevant log entries
5. Note service status at time of issue

---

## Conclusion

The **System Manager GUI** provides a professional, user-friendly interface for managing your POS-Sim-UI system. It combines:

✅ **Simplicity**: One-click operations  
✅ **Visibility**: Real-time monitoring  
✅ **Reliability**: Automatic health checks  
✅ **Convenience**: All-in-one interface  
✅ **Power**: Full control over services  

**No more juggling multiple terminal windows!** 

Everything you need is in one place, with clear visual indicators and automatic monitoring to keep your system running 24/7.

---

**Last Updated**: December 13, 2025  
**Version**: 1.0  
**Author**: System Analysis Team  
**Status**: Production Ready ✅
