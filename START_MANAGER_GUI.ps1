# =============================================================================
# POS-Sim-UI System Manager GUI Launcher (PowerShell)
# Unified control center for managing all services
# =============================================================================

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "POS-Sim-UI System Manager" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check if virtual environment exists
$venvPython = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Write-Host "ERROR: Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run setup first." -ForegroundColor Red
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Starting System Manager GUI..." -ForegroundColor Yellow
Write-Host ""

# Check for required packages
$checkCmd = "& '$venvPython' -c 'import PyQt5, psutil' 2>&1"
$result = Invoke-Expression $checkCmd

if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing required packages..." -ForegroundColor Yellow
    & $venvPython -m pip install PyQt5 PyQtWebEngine psutil
    Write-Host ""
}

# Start the GUI
& $venvPython system_manager_gui.py

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "ERROR: Failed to start System Manager" -ForegroundColor Red
    Write-Host "Check error messages above" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
}
