# POS-Trigger-Monitor Deployment Guide

## Pre-Installation Requirements

### 1. Windows Defender Configuration (REQUIRED)

**⚠️ IMPORTANT: Complete this step BEFORE running the application**

The POS-Trigger-Monitor includes an RTSP server (MediaMTX) that may trigger antivirus warnings. Follow these steps to configure Windows Defender:

#### Quick Setup (5 minutes):

1. Press `Windows + I` → **Update & Security** → **Windows Security**
2. Click **Virus & threat protection** → **Manage settings**
3. Under "Exclusions", click **Add or remove exclusions** → **Add an exclusion**
4. Select **Folder** and browse to your POS-Trigger-Monitor installation directory
5. Add **Process** exclusions for:
   - `POS-Trigger-Monitor.exe`
   - `mediamtx.exe`

#### PowerShell Setup (Admin):

```powershell
# Replace with your installation path
$installPath = "C:\POS-Trigger-Monitor"
Add-MpPreference -ExclusionPath $installPath
Add-MpPreference -ExclusionProcess "POS-Trigger-Monitor.exe"
Add-MpPreference -ExclusionProcess "mediamtx.exe"
```

**📖 Detailed instructions:** See `WINDOWS_DEFENDER_SETUP.md`

### 2. System Requirements

- Windows 10/11 (64-bit)
- 4GB RAM minimum
- 1GB free disk space
- Network connectivity for POS transaction simulation

## Installation Steps

### Standard Installation:

1. **Download** the latest `POS-Trigger-Monitor.exe`
2. **Create folder** for the application (e.g., `C:\POS-Trigger-Monitor\`)
3. **Copy executable** to the folder
4. **Configure Windows Defender** (see above)
5. **Double-click** `POS-Trigger-Monitor.exe` to start

### First Run:

- Application creates required directories (`data/`, `videos/`)
- Default configuration files are generated
- RTSP server (MediaMTX) starts automatically
- Web interface opens at `http://localhost:8090`

## Enterprise Deployment

### Group Policy Configuration:

For domain environments, configure Windows Defender exclusions via Group Policy:

1. **Path:** Computer Configuration → Administrative Templates → Windows Components → Microsoft Defender Antivirus → Exclusions
2. **Add:** Installation directory and process exclusions
3. **Deploy:** Apply policy to target machines

### Silent Installation:

```batch
# Create installation directory
mkdir "C:\POS-Trigger-Monitor"

# Copy executable
copy "POS-Trigger-Monitor.exe" "C:\POS-Trigger-Monitor\"

# Configure Defender exclusions
powershell -Command "Add-MpPreference -ExclusionPath 'C:\POS-Trigger-Monitor'"
powershell -Command "Add-MpPreference -ExclusionProcess 'POS-Trigger-Monitor.exe'"
powershell -Command "Add-MpPreference -ExclusionProcess 'mediamtx.exe'"

# Create desktop shortcut (optional)
echo [InternetShortcut] > "%USERPROFILE%\Desktop\POS Trigger Monitor.url"
echo URL=http://localhost:8090 >> "%USERPROFILE%\Desktop\POS Trigger Monitor.url"
```

## Configuration

### Default Settings:

- **Port:** 8090 (configurable via PORT environment variable)
- **Host:** 127.0.0.1 (localhost only)
- **Target:** 127.0.0.1:1003 (TCP)
- **Format:** TEXT (custom receipt format)

### Customization:

1. **Edit** `data/config.json` for target settings
2. **Modify** `data/catalog.json` for product catalog
3. **Configure** terminals in the web interface

## Troubleshooting

### Common Issues:

**Application blocked by antivirus:**

- Verify Windows Defender exclusions are configured
- Temporarily disable real-time protection during first run
- Check third-party antivirus settings

**Port already in use:**

- Set `PORT` environment variable to different port
- Check for conflicting applications on port 8090

**RTSP functionality not working:**

- Ensure MediaMTX extracted properly
- Check `rtsp_bin/` directory exists
- Verify firewall allows RTSP traffic (port 8554)

**Web interface not loading:**

- Confirm application started successfully
- Check Windows Firewall settings
- Try different browser

### Log Files:

- Application logs appear in console window
- Check Windows Event Viewer for system-level errors
- Network issues may require packet capture analysis

## Security Considerations

### Network Security:

- Application binds to localhost by default (secure)
- For network access, configure firewall rules appropriately
- Consider VPN for remote access

### File System:

- Application creates files in installation directory
- Audit files stored in `data/outbox/`
- Regular cleanup of audit files recommended

### Updates:

- Download new versions from trusted sources only
- Verify digital signatures when available
- Test updates in isolated environment first

## Support

### Documentation:

- `WINDOWS_DEFENDER_SETUP.md` - Detailed antivirus configuration
- `CODE_SIGNING_GUIDE.md` - Information about signed versions
- Application includes built-in help and examples

### Professional Deployment:

For enterprise environments requiring code-signed versions or custom configurations, consider:

- Code signing certificate procurement
- Custom build configurations
- Professional support options

---

**Important:** The MediaMTX RTSP server is essential for video streaming functionality. Proper antivirus configuration ensures reliable operation without compromising system security.
