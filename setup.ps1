# Requires -RunAsAdministrator

Write-Host "=====================================" -ForegroundColor Green
Write-Host "POS-Trigger-Monitor Setup Utility" -ForegroundColor Green  
Write-Host "=====================================" -ForegroundColor Green
Write-Host ""

# Check if running as administrator
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Host "This script requires administrator privileges." -ForegroundColor Red
    Write-Host "Please right-click and select 'Run as administrator'" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Get current directory
$installDir = Get-Location
Write-Host "Installation directory: $installDir" -ForegroundColor Yellow
Write-Host ""

Write-Host "Step 1: Configuring Windows Defender exclusions..." -ForegroundColor Cyan

try {
    Write-Host "Adding folder exclusion: $installDir"
    Add-MpPreference -ExclusionPath $installDir.Path -ErrorAction Stop
    Write-Host "✓ Folder exclusion added successfully" -ForegroundColor Green
} catch {
    Write-Host "✗ Failed to add folder exclusion: $($_.Exception.Message)" -ForegroundColor Red
}

try {
    Write-Host "Adding process exclusion: POS-Trigger-Monitor.exe"
    Add-MpPreference -ExclusionProcess "POS-Trigger-Monitor.exe" -ErrorAction Stop
    Write-Host "✓ Process exclusion added successfully" -ForegroundColor Green
} catch {
    Write-Host "✗ Failed to add process exclusion: $($_.Exception.Message)" -ForegroundColor Red
}

try {
    Write-Host "Adding process exclusion: mediamtx.exe"
    Add-MpPreference -ExclusionProcess "mediamtx.exe" -ErrorAction Stop
    Write-Host "✓ MediaMTX exclusion added successfully" -ForegroundColor Green
} catch {
    Write-Host "✗ Failed to add MediaMTX exclusion: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "Step 2: Verifying exclusions..." -ForegroundColor Cyan

$preferences = Get-MpPreference
if ($preferences.ExclusionPath -contains $installDir.Path) {
    Write-Host "✓ Folder exclusion verified" -ForegroundColor Green
} else {
    Write-Host "⚠ Folder exclusion not found in current settings" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Step 3: Creating desktop shortcut..." -ForegroundColor Cyan

$shortcutPath = "$env:USERPROFILE\Desktop\POS Trigger Monitor.url"
$shortcutContent = @"
[InternetShortcut]
URL=http://localhost:8098
IconFile=$($installDir.Path)\POS-Trigger-Monitor.exe
IconIndex=0
"@

try {
    $shortcutContent | Out-File -FilePath $shortcutPath -Encoding ascii
    Write-Host "✓ Desktop shortcut created" -ForegroundColor Green
} catch {
    Write-Host "✗ Failed to create desktop shortcut: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "Step 4: Checking firewall rules..." -ForegroundColor Cyan

$exePath = Join-Path $installDir.Path "POS-Trigger-Monitor.exe"
$existingRule = Get-NetFirewallRule -DisplayName "POS-Trigger-Monitor" -ErrorAction SilentlyContinue

if (-not $existingRule) {
    try {
        Write-Host "Adding Windows Firewall rule..."
        New-NetFirewallRule -DisplayName "POS-Trigger-Monitor" -Direction Inbound -Action Allow -Program $exePath -ErrorAction Stop | Out-Null
        Write-Host "✓ Firewall rule added" -ForegroundColor Green
    } catch {
        Write-Host "⚠ Could not add firewall rule automatically: $($_.Exception.Message)" -ForegroundColor Yellow
    }
} else {
    Write-Host "✓ Firewall rule already exists" -ForegroundColor Green
}

Write-Host ""
Write-Host "=====================================" -ForegroundColor Green
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Double-click POS-Trigger-Monitor.exe to start the application"
Write-Host "2. The web interface will open automatically at http://localhost:8090"
Write-Host "3. Use the desktop shortcut for quick access"
Write-Host ""
Write-Host "If you encounter any issues:" -ForegroundColor Yellow
Write-Host "- Check Windows Event Viewer for errors"
Write-Host "- Verify antivirus exclusions are active"
Write-Host "- See DEPLOYMENT_GUIDE.md for troubleshooting"
Write-Host ""
Read-Host "Press Enter to continue"