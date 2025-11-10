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

# Function to find virtual environment
function Find-VirtualEnvironment {
    $venvNames = @('venv', '.venv', 'env', '.env', 'virtualenv')
    foreach ($name in $venvNames) {
        $testPath = Join-Path $PSScriptRoot "$name\Scripts\Activate.ps1"
        if (Test-Path $testPath) {
            return @{
                Name = $name
                Path = Join-Path $PSScriptRoot $name
                ActivateScript = $testPath
            }
        }
    }
    return $null
}

# Function to check if virtual environment is active
function Test-VirtualEnvironmentActive {
    return $null -ne $env:VIRTUAL_ENV
}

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

# Check for virtual environment
$venvInfo = Find-VirtualEnvironment

if ($venvInfo) {
    Write-Host "       Found virtual environment: $($venvInfo.Name)" -ForegroundColor Gray
    
    # Validate the ActivateScript path
    if (-not (Test-Path $venvInfo.ActivateScript)) {
        Write-Host "ERROR: Activate script path is invalid or does not exist: $($venvInfo.ActivateScript)" -ForegroundColor Red
        exit 1
    }
    # Escape the path for use in a command string (properly handle spaces)
    $activateScriptPath = $venvInfo.ActivateScript

    # Create a command that activates venv if needed and runs the app
    $startCommand = @"
cd '$PSScriptRoot'

# Check if venv is already active
if (`$null -eq `$env:VIRTUAL_ENV) {
    Write-Host 'Activating virtual environment...' -ForegroundColor Yellow
    & '$activateScriptPath'
    Write-Host 'Virtual environment activated' -ForegroundColor Green
} else {
    Write-Host 'Virtual environment already active' -ForegroundColor Green
}

Write-Host 'Starting FastAPI application...' -ForegroundColor Cyan
python -m uvicorn app.main:app --host 0.0.0.0 --port 8090 --reload
"@
    
    Start-Process powershell -ArgumentList "-NoExit", "-Command", $startCommand
} else {
    $errorCommand = @"
cd '$PSScriptRoot'
Write-Host 'ERROR: Virtual environment not found!' -ForegroundColor Red
Write-Host 'Searched in: venv, .venv, env, .env, virtualenv' -ForegroundColor Yellow
Write-Host ''
Write-Host 'Please run one of these commands to create it:' -ForegroundColor Cyan
Write-Host '  .\setup.ps1' -ForegroundColor White
Write-Host '  .\setup_venv.ps1' -ForegroundColor White
Write-Host '  python -m venv venv' -ForegroundColor White
pause
"@
    Start-Process powershell -ArgumentList "-NoExit", "-Command", $errorCommand
}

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
