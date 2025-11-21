@echo off
echo =====================================
echo POS-Trigger-Monitor Setup Utility
echo =====================================
echo.

:: Check if running as administrator
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo This script requires administrator privileges.
    echo Please right-click and select "Run as administrator"
    pause
    exit /b 1
)

:: Get current directory
set "INSTALL_DIR=%CD%"
echo Installation directory: %INSTALL_DIR%
echo.

echo Step 1: Configuring Windows Defender exclusions...
echo Adding folder exclusion: %INSTALL_DIR%
powershell -Command "Add-MpPreference -ExclusionPath '%INSTALL_DIR%'" 2>nul
if %errorlevel% equ 0 (
    echo ✓ Folder exclusion added successfully
) else (
    echo ✗ Failed to add folder exclusion
)

echo Adding process exclusion: POS-Trigger-Monitor.exe
powershell -Command "Add-MpPreference -ExclusionProcess 'POS-Trigger-Monitor.exe'" 2>nul
if %errorlevel% equ 0 (
    echo ✓ Process exclusion added successfully
) else (
    echo ✗ Failed to add process exclusion
)

echo Adding process exclusion: mediamtx.exe
powershell -Command "Add-MpPreference -ExclusionProcess 'mediamtx.exe'" 2>nul
if %errorlevel% equ 0 (
    echo ✓ MediaMTX exclusion added successfully
) else (
    echo ✗ Failed to add MediaMTX exclusion
)

echo.
echo Step 2: Verifying exclusions...
powershell -Command "Get-MpPreference | Select-Object -ExpandProperty ExclusionPath | Where-Object {$_ -eq '%INSTALL_DIR%'}" 2>nul | findstr /C:"%INSTALL_DIR%" >nul
if %errorlevel% equ 0 (
    echo ✓ Folder exclusion verified
) else (
    echo ⚠ Folder exclusion not found in current settings
)

echo.
echo Step 3: Creating desktop shortcut...
set "SHORTCUT_PATH=%USERPROFILE%\Desktop\POS Trigger Monitor.url"
(
    echo [InternetShortcut]
    echo URL=http://localhost:8090
    echo IconFile=%INSTALL_DIR%\POS-Trigger-Monitor.exe
    echo IconIndex=0
) > "%SHORTCUT_PATH%"

if exist "%SHORTCUT_PATH%" (
    echo ✓ Desktop shortcut created
) else (
    echo ✗ Failed to create desktop shortcut
)

echo.
echo Step 4: Checking firewall rules...
netsh advfirewall firewall show rule name="POS-Trigger-Monitor" >nul 2>&1
if %errorlevel% neq 0 (
    echo Adding Windows Firewall rule...
    netsh advfirewall firewall add rule name="POS-Trigger-Monitor" dir=in action=allow program="%INSTALL_DIR%\POS-Trigger-Monitor.exe" enable=yes >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✓ Firewall rule added
    ) else (
        echo ⚠ Could not add firewall rule automatically
    )
) else (
    echo ✓ Firewall rule already exists
)

echo.
echo =====================================
echo Setup Complete!
echo =====================================
echo.
echo Next steps:
echo 1. Double-click POS-Trigger-Monitor.exe to start the application
echo 2. The web interface will open automatically at http://localhost:8090
echo 3. Use the desktop shortcut for quick access
echo.
echo If you encounter any issues:
echo - Check Windows Event Viewer for errors
echo - Verify antivirus exclusions are active
echo - See DEPLOYMENT_GUIDE.md for troubleshooting
echo.
pause