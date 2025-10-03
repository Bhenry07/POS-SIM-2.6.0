# POS Trigger & Monitor - Production Setup Guide

## Version: 2.0 - Production Ready

This guide will help you deploy the POS Trigger & Monitor application on a new Windows PC.

## Package Contents

- `POS-Trigger-Monitor.exe` - Main application executable (all dependencies included)
- `setup.bat` - Windows Defender configuration script
- `setup.ps1` - PowerShell version of setup script
- `MediaMTX.exe` - RTSP streaming server
- `mediamtx.yml` - MediaMTX configuration file
- `videos/` - Sample video files for streaming
- `README.md` - Application documentation
- `PRODUCTION_SETUP.md` - This setup guide

## Quick Start (Recommended)

1. **Extract Package**: Unzip the entire package to your desired installation directory

   - Example: `C:\POS-Trigger-Monitor\`

2. **Run Setup Script**: Right-click and "Run as Administrator"

   ```
   setup.bat
   ```

   This will:

   - Configure Windows Defender exclusions for antivirus compatibility
   - Set up necessary firewall rules
   - Create required directories

3. **Launch Application**:

   ```
   POS-Trigger-Monitor.exe
   ```

4. **Access Web Interface**:
   - Open browser to: http://localhost:8000
   - Default port can be changed via command line: `POS-Trigger-Monitor.exe --port 8090`

## Manual Setup (Alternative)

If you prefer manual configuration:

### Step 1: Windows Defender Exclusions

Add these exclusions to Windows Defender:

**Process Exclusions:**

- `POS-Trigger-Monitor.exe`
- `MediaMTX.exe`

**Folder Exclusions:**

- Installation directory (e.g., `C:\POS-Trigger-Monitor\`)
- `%TEMP%\_MEI*` (temporary PyInstaller directories)

### Step 2: Firewall Configuration

Allow inbound connections on these ports:

- **8000** - Main web interface (default)
- **8090** - Alternative web interface port
- **8554** - RTSP streaming port
- **8889** - WebRTC port
- **8890** - API port for MediaMTX

### Step 3: Directory Structure

Ensure these directories exist in your installation folder:

```
data/
data/automation/
data/outbox/
videos/
```

## Application Features

### Transaction Simulation

- Send POS transactions via TCP/UDP
- Support for TEXT and JSON message formats
- Real-time transaction history tracking
- Configurable terminals and endpoints

### RTSP Video Streaming

- Stream video files via RTSP protocol
- Multiple concurrent streams supported
- Real-time stream status monitoring
- Integration with transaction automation

### Automation System

- Schedule automated transaction sends
- Coordinate with video streams
- Cron-based scheduling syntax
- Real-time task monitoring

### Configuration Management

- Web-based configuration interface
- Per-terminal settings override
- Persistent configuration storage
- Import/export settings

## Command Line Options

```bash
POS-Trigger-Monitor.exe [options]

Options:
  --host HOST    Bind to specific IP address (default: 0.0.0.0)
  --port PORT    Use specific port (default: 8000)
  --help         Show help message
```

Examples:

```bash
# Run on port 8090
POS-Trigger-Monitor.exe --port 8090

# Bind to specific IP
POS-Trigger-Monitor.exe --host 192.168.1.100 --port 8000
```

## Troubleshooting

### Common Issues

**Application won't start:**

- Run as Administrator
- Check Windows Defender exclusions
- Verify firewall settings
- Check port availability (8000, 8554)

**RTSP streams not working:**

- Ensure MediaMTX.exe is not blocked by antivirus
- Check firewall allows port 8554
- Verify video files are in videos/ directory
- Check MediaMTX logs in console output

**Transactions failing to send:**

- Verify target IP/port is reachable
- Check network connectivity
- Review transaction history for error messages
- Ensure target service is accepting connections

**Web interface not accessible:**

- Check if port 8000 is already in use
- Try alternative port: `POS-Trigger-Monitor.exe --port 8090`
- Verify Windows Firewall settings
- Check browser URL: http://localhost:8000

### Log Files and Debugging

**Application Logs:**

- Console output shows real-time application logs
- Transaction audit files stored in `data/outbox/`
- Configuration files in `data/config.json`

**RTSP Server Logs:**

- MediaMTX logs appear in console output
- Stream status available at web interface `/rtsp`

### Performance Optimization

**For High-Volume Usage:**

- Increase transaction history retention in settings
- Monitor memory usage during extended operation
- Consider dedicated network interface for streaming

**For Low-Resource Systems:**

- Reduce concurrent RTSP streams
- Lower video quality/bitrate
- Adjust automation task frequency

## Security Considerations

- Application runs HTTP (not HTTPS) by default
- No authentication required for web interface
- RTSP streams are unencrypted
- Consider network isolation for production use

## Support and Updates

For technical support or feature requests:

- Check application logs for error details
- Review this documentation
- Verify network connectivity and firewall settings

## Version History

**v2.0 - Production Ready**

- Single-file executable deployment
- Enhanced automation system with stream coordination
- Improved UI for stream selection and monitoring
- Windows Defender compatibility optimizations
- Comprehensive setup automation scripts

**v1.x - Development Versions**

- Initial FastAPI implementation
- Basic transaction simulation
- RTSP streaming integration
- Web-based configuration interface
