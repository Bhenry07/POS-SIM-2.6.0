# Start Server Watchdog
# This script starts the emergency monitoring watchdog that detects server freezes

Write-Host "================================" -ForegroundColor Cyan
Write-Host "POS-Sim-UI Server Watchdog" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
$venvPath = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $venvPath)) {
    Write-Host "ERROR: Virtual environment not found at $venvPath" -ForegroundColor Red
    Write-Host "Please run setup first." -ForegroundColor Red
    exit 1
}

# Check if server is running
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8090/api/health/heartbeat" -TimeoutSec 5 -ErrorAction SilentlyContinue
    Write-Host "✓ Server is currently running and responding" -ForegroundColor Green
} catch {
    Write-Host "⚠ Warning: Server does not appear to be running" -ForegroundColor Yellow
    Write-Host "  The watchdog will monitor and attempt restart if needed" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Starting watchdog..." -ForegroundColor Cyan
Write-Host "This will monitor the server and auto-restart if it freezes." -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop the watchdog." -ForegroundColor Yellow
Write-Host ""

# Start watchdog
& $venvPath scripts\server_watchdog.py
