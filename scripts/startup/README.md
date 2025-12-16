# Startup Scripts

This folder contains all the startup and control scripts for the POS Simulator.

## Main Scripts

### Starting the Application
- **start_all.ps1** - Starts all services (recommended)
- **start_web.ps1** - Starts web server only
- **START_GUI.bat** - Starts the GUI application
- **START_MANAGER_GUI.bat/ps1** - Starts the system manager GUI
- **START_SERVER_WITH_WATCHDOG.bat/ps1** - Starts server with watchdog monitoring
- **START_INTEGRATION.bat** - Starts integration mode
- **START_QUIET.bat** - Starts in quiet mode

### Stopping the Application
- **stop_all.ps1** - Stops all running services
- **STOP_ALL.bat** - Stops all services (batch version)

### Maintenance Scripts
- **restart_all.ps1** - Restarts all services
- **start_watchdog.ps1** - Starts the watchdog service
- **quick_update.ps1** - Quick update script

### Utilities
- **VIEW_LOGS.bat** - Opens log viewer
- **run_video_converter.bat** - Runs the video converter utility

## Usage

Run scripts from the project root directory:
```powershell
.\scripts\startup\start_all.ps1
```

Or create shortcuts in the root for convenience.
