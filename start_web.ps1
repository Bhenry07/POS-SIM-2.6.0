# start_web.ps1 - Only starts FastAPI web server
# Use the Services page in the UI to control MediaMTX and other services

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  POS-Sim-UI Web Server Startup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Starting FastAPI web server only..." -ForegroundColor Green
Write-Host "MediaMTX and other services can be controlled via the Services page" -ForegroundColor Yellow
Write-Host "Navigate to: http://localhost:8090/services" -ForegroundColor Yellow
Write-Host ""

# Detect and activate virtual environment
if (Test-Path ".venv\Scripts\activate.ps1") {
    Write-Host "[✓] Found virtual environment: .venv" -ForegroundColor Green
    $pythonExe = ".venv\Scripts\python.exe"
} elseif (Test-Path "venv\Scripts\activate.ps1") {
    Write-Host "[✓] Found virtual environment: venv (deprecated)" -ForegroundColor Yellow
    $pythonExe = "venv\Scripts\python.exe"
} else {
    Write-Host "[!] No virtual environment found, using system Python" -ForegroundColor Yellow
    $pythonExe = "python"
}

Write-Host ""
Write-Host "Starting server on http://0.0.0.0:8090" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Gray
Write-Host ""

# Start the FastAPI server
& $pythonExe -m uvicorn app.main:app --host 0.0.0.0 --port 8090
