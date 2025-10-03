# Windows Defender Exclusion Setup

## Before Running POS-Trigger-Monitor.exe

To prevent Windows Defender from interfering with the POS application, add these exclusions:

### Method 1: Windows Security App (Recommended)

1. Press `Windows + I` to open Settings
2. Go to **Update & Security** → **Windows Security**
3. Click **Virus & threat protection**
4. Under "Virus & threat protection settings", click **Manage settings**
5. Scroll down to "Exclusions" and click **Add or remove exclusions**
6. Click **Add an exclusion** and select:

**Folder Exclusion:**

- Add the entire folder containing `POS-Trigger-Monitor.exe`
- Example: `C:\POS-Trigger-Monitor\`

**Process Exclusions:**

- Add: `POS-Trigger-Monitor.exe`
- Add: `mediamtx.exe`

### Method 2: PowerShell (Admin Required)

Open PowerShell as Administrator and run:

```powershell
# Replace C:\POS-Trigger-Monitor with your actual installation path
$appPath = "C:\POS-Trigger-Monitor"

# Add folder exclusion
Add-MpPreference -ExclusionPath $appPath

# Add process exclusions
Add-MpPreference -ExclusionProcess "POS-Trigger-Monitor.exe"
Add-MpPreference -ExclusionProcess "mediamtx.exe"

# Verify exclusions were added
Get-MpPreference | Select-Object -Property ExclusionPath, ExclusionProcess
```

### Method 3: Group Policy (Enterprise)

For domain environments:

1. Open `gpedit.msc`
2. Navigate to: **Computer Configuration** → **Administrative Templates** → **Windows Components** → **Microsoft Defender Antivirus** → **Exclusions**
3. Configure:
   - **Path Exclusions**: Add installation folder
   - **Process Exclusions**: Add `POS-Trigger-Monitor.exe` and `mediamtx.exe`

## After Adding Exclusions

1. Restart Windows Defender service:

   ```cmd
   net stop windefend
   net start windefend
   ```

2. Run a quick scan to verify exclusions are working

## Troubleshooting

**If the application is still blocked:**

1. Check Windows Event Viewer for Defender alerts
2. Temporarily disable real-time protection during first run
3. Submit the executable to Microsoft for analysis: https://www.microsoft.com/wdsi/filesubmission

**For corporate networks:**

- Contact IT administrator to add exclusions via Group Policy
- Request code signing certificate for production deployments
- Consider using Windows Defender Application Control (WDAC) policies

## Security Note

These exclusions only affect Windows Defender. Third-party antivirus software may require separate configuration.
