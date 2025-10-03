# Setup Troubleshooting Guide

## PowerShell Execution Policy Issues

If you see an error like:

```
File cannot be loaded. The file is not digitally signed.
```

You have three options to resolve this:

### Option 1 - Run with Bypass (Recommended for Development)

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\init_workspace.ps1
powershell -ExecutionPolicy Bypass -File .\start_all.ps1
```

### Option 2 - Change Execution Policy

1. Open PowerShell as Administrator
2. Run:

```powershell
Set-ExecutionPolicy RemoteSigned
```

3. Type 'Y' to confirm

### Option 3 - Unblock the Files

1. Right-click on the script file
2. Select Properties
3. Check the "Unblock" box at the bottom
4. Click OK

## Common Issues

### Python Environment

If you see Python-related errors:

1. Ensure Python 3.8+ is installed
2. Create a new virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### RTSP Streaming

If video streaming doesn't work:

1. Check that video files are in the `videos/` directory
2. Ensure MediaMTX is running (started by start_all.ps1)
3. Verify no other process is using port 8554

### Network Communication

If transactions aren't sending:

1. Check firewall settings
2. Verify target host/port in config.json
3. Test network connectivity:

```powershell
Test-NetConnection -ComputerName <target_host> -Port <target_port>
```
