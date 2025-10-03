# POS Trigger & Monitor

A FastAPI-based Point of Sale transaction simulator and monitoring tool with RTSP video streaming capabilities.

## For End Users (Standalone Executable)

### Quick Start

1. **Download** the latest `POS-Trigger-Monitor.exe`
2. **Run setup** (as Administrator):
   ```cmd
   setup.bat
   ```
   Or:
   ```powershell
   .\setup.ps1
   ```
3. **Start application** by double-clicking `POS-Trigger-Monitor.exe`
4. **Access web interface** at http://localhost:8090

### Important: Antivirus Configuration Required

The application includes an RTSP server that may trigger antivirus warnings. The setup scripts automatically configure Windows Defender exclusions. For manual setup, see `WINDOWS_DEFENDER_SETUP.md`.

### Documentation

- `DEPLOYMENT_GUIDE.md` - Complete installation and configuration guide
- `WINDOWS_DEFENDER_SETUP.md` - Antivirus configuration instructions
- `CODE_SIGNING_GUIDE.md` - Information for production deployments

## For Developers

### Development Setup

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Building Executable

```cmd
# Install PyInstaller
pip install pyinstaller

# Build executable
build_exe.bat
# Or: .\build_exe.ps1

# Output: dist\POS-Trigger-Monitor.exe
```

## Features

- **Transaction Simulation**: Create and send POS transactions via TCP/UDP
- **Multiple Formats**: TEXT (receipt-style) and JSON message formats
- **RTSP Streaming**: Integrated MediaMTX server for video streaming
- **Automation**: Scheduled transaction generation and stream coordination
- **Real-time Monitoring**: Transaction history and system debug information
- **Multi-terminal Support**: Configure multiple terminals with different settings
- **Audit Trail**: All transactions saved to timestamped files

## System Requirements

- Windows 10/11 (64-bit)
- 4GB RAM minimum
- 1GB free disk space
- Network connectivity for transaction simulation
