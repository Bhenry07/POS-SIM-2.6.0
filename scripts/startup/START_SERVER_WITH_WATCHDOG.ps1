# =============================================================================
# POS-Sim-UI Server + Watchdog Launcher (PowerShell)
# This script starts the web server AND the watchdog monitor for 24/7 operation
# Resolves: SERVER_FREEZE_MIDNIGHT_2025-12-05
# =============================================================================

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "POS-Sim-UI 24/7 Operation Startup" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists - USE .venv FIRST (correct path)
$venvPython = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Write-Host "ERROR: Virtual environment not found at .venv\Scripts\python.exe" -ForegroundColor Red
    Write-Host "Please run setup first." -ForegroundColor Red
    exit 1
}

Write-Host "[1/2] Starting Web Server..." -ForegroundColor Yellow

# Start the web server in a new window
$serverProcess = Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$PSScriptRoot'; Write-Host 'POS-Sim-UI Web Server' -ForegroundColor Cyan; & '$venvPython' -m uvicorn app.main:app --host 0.0.0.0 --port 8090"
) -PassThru -WindowStyle Minimized

Write-Host "       Server starting (PID: $($serverProcess.Id))..." -ForegroundColor Gray

# Wait for server to initialize
Write-Host "       Waiting for server initialization..." -ForegroundColor Gray
Start-Sleep -Seconds 15

# Verify server is responding
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8090/api/health/heartbeat" -TimeoutSec 5 -ErrorAction Stop
    Write-Host "       ✓ Server is online and responding!" -ForegroundColor Green
} catch {
    Write-Host "       ⚠ Server may still be starting (this is normal)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "[2/2] Starting Watchdog Monitor..." -ForegroundColor Yellow

# Start the watchdog in a new window
$watchdogProcess = Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$PSScriptRoot'; Write-Host 'POS-Sim-UI Watchdog Monitor' -ForegroundColor Cyan; Write-Host 'Protecting against midnight freezes...' -ForegroundColor Yellow; & '$venvPython' scripts\server_watchdog.py"
) -PassThru -WindowStyle Minimized

Write-Host "       Watchdog started (PID: $($watchdogProcess.Id))" -ForegroundColor Green

Write-Host ""
Write-Host "====================================" -ForegroundColor Green
Write-Host "✅ 24/7 Services Started!" -ForegroundColor Green
Write-Host "====================================" -ForegroundColor Green
Write-Host ""
Write-Host "Web Server:" -ForegroundColor Cyan
Write-Host "  • URL: http://localhost:8090" -ForegroundColor White
Write-Host "  • PID: $($serverProcess.Id)" -ForegroundColor Gray
Write-Host ""
Write-Host "Watchdog Monitor:" -ForegroundColor Cyan
Write-Host "  • Protection: Active" -ForegroundColor White
Write-Host "  • PID: $($watchdogProcess.Id)" -ForegroundColor Gray
Write-Host "  • Checks: Every 60 seconds" -ForegroundColor Gray
Write-Host "  • Auto-restart: On freeze detection" -ForegroundColor Gray
Write-Host ""
Write-Host "Both processes are running in minimized windows." -ForegroundColor Yellow
Write-Host "The watchdog will automatically restart the server if it freezes at midnight." -ForegroundColor Yellow
Write-Host ""
Write-Host "To stop services:" -ForegroundColor Cyan
Write-Host "  • Use STOP_ALL.bat" -ForegroundColor White
Write-Host "  • Or close both PowerShell windows from taskbar" -ForegroundColor White
Write-Host ""
Write-Host "Opening web interface..." -ForegroundColor Cyan
Start-Sleep -Seconds 2
Start-Process "http://localhost:8090"
