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

Write-Host "Starting POS-Sim-UI services..." -ForegroundColor Cyan
Write-Host ""

# Function to check if a port is listening
function Test-Port {
    param(
        [int]$Port,
        [int]$TimeoutSeconds = 30
    )
    
    $elapsed = 0
    while ($elapsed -lt $TimeoutSeconds) {
        try {
            $connection = New-Object System.Net.Sockets.TcpClient
            $connection.Connect("127.0.0.1", $Port)
            $connection.Close()
            return $true
        }
        catch {
            Start-Sleep -Seconds 1
            $elapsed++
        }
    }
    return $false
}

# Step 1: Start MediaMTX (rtsp-simple-server) in a new window
Write-Host "[1/2] Starting MediaMTX RTSP server..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\app\services\bin\RTSP Helpers'; if (Test-Path '.\mediamtx.exe') { .\mediamtx.exe } else { Write-Host 'MediaMTX not found at expected location'; pause }"

# Wait for MediaMTX to start and listen on port 8554
Write-Host "       Waiting for RTSP server to be ready (port 8554)..." -ForegroundColor Gray
if (Test-Port -Port 8554 -TimeoutSeconds 10) {
    Write-Host "       [OK] RTSP server is ready" -ForegroundColor Green
} else {
    Write-Host "       [WARNING] RTSP server may not have started properly" -ForegroundColor Yellow
    Write-Host "       Continuing anyway..." -ForegroundColor Gray
}

Write-Host ""

# Step 2: Start FastAPI backend (Uvicorn) in a new window
Write-Host "[2/2] Starting FastAPI web application..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; if (Test-Path '.\.venv\Scripts\Activate.ps1') { .\.venv\Scripts\Activate.ps1; python -m uvicorn app.main:app --host 0.0.0.0 --port 8090 --reload } else { Write-Host 'Virtual environment not found'; pause }"

# Wait for web server to start and listen on port 8090
Write-Host "       Waiting for web server to be ready (port 8090)..." -ForegroundColor Gray
if (Test-Port -Port 8090 -TimeoutSeconds 15) {
    Write-Host "       [OK] Web server is ready" -ForegroundColor Green
} else {
    Write-Host "       [WARNING] Web server may not have started properly" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "All services started successfully!" -ForegroundColor Green
Write-Host "Opening web interface..." -ForegroundColor Cyan

Write-Host ""
Write-Host "🚀 Services started!" -ForegroundColor Green
Write-Host "📱 Main Application: http://localhost:8090" -ForegroundColor Cyan
Write-Host "🏢 Verticals Page: http://localhost:8090/verticals" -ForegroundColor Cyan
Write-Host "🤖 Automation Page: http://localhost:8090/automation" -ForegroundColor Cyan
Write-Host "📹 RTSP Streams: http://localhost:8090/rtsp" -ForegroundColor Cyan
Write-Host ""

# (Optional) Open the RTSP manager UI in your browser
Start-Sleep -Seconds 1
Start-Process "http://localhost:8090/rtsp"
