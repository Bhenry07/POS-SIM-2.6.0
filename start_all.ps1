# Check execution policy
param([switch]$Bypass)

if (-not $Bypass) {
    # Re-run the script with bypass if not already doing so
    try {
        PowerShell -ExecutionPolicy Bypass -File $MyInvocation.MyCommand.Path -Bypass
        exit $LASTEXITCODE
    }
    catch {
        Write-Host "Error: Failed to bypass execution policy. Try running PowerShell as Administrator and use:"
        Write-Host "Set-ExecutionPolicy RemoteSigned"
        exit 1
    }
}

Write-Host "Starting POS-Sim-UI services..."

# Start MediaMTX (rtsp-simple-server) in a new window
Write-Host "Starting MediaMTX RTSP server..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\app\services\bin\RTSP Helpers'; if (Test-Path '.\mediamtx.exe') { .\mediamtx.exe } else { Write-Host 'MediaMTX not found at expected location'; pause }"

# Wait a moment for MediaMTX to start
Start-Sleep -Seconds 2

# Start FastAPI backend (Uvicorn) in a new window
Write-Host "Starting FastAPI application..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; if (Test-Path '.\.venv\Scripts\Activate.ps1') { .\.venv\Scripts\Activate.ps1; python -m uvicorn app.main:app --host 0.0.0.0 --port 8090 --reload } else { Write-Host 'Virtual environment not found'; pause }"

# Wait a moment for the web server to start
Write-Host "Waiting for services to start..."
Start-Sleep -Seconds 3

# (Optional) Open the RTSP manager UI in your browser
Start-Process "http://localhost:8090/rtsp"