# Simple execution policy bypass
if ($PSVersionTable.PSVersion.Major -ge 3) {
    Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process -Force -ErrorAction SilentlyContinue
}

Write-Host "Starting POS-Sim-UI services..."

# Function to check if we're in a virtual environment
function Test-VirtualEnvironment {
    return $null -ne $env:VIRTUAL_ENV
}

# Function to create virtual environment if it doesn't exist
function Initialize-VirtualEnvironment {
    $venvPath = "$PSScriptRoot\venv"
    
    if (-not (Test-Path $venvPath)) {
        Write-Host "Creating virtual environment..."
        python -m venv venv
        
        if ($LASTEXITCODE -ne 0) {
            Write-Host "Error: Failed to create virtual environment. Make sure Python is installed and available in PATH."
            pause
            exit 1
        }
    }
    
    # Activate virtual environment
    $activateScript = "$venvPath\Scripts\Activate.ps1"
    if (Test-Path $activateScript) {
        Write-Host "Activating virtual environment..."
        & $activateScript
        
        # Install/update requirements if requirements.txt exists
        if (Test-Path "$PSScriptRoot\requirements.txt") {
            Write-Host "Installing/updating dependencies..."
            pip install -r requirements.txt
            
            if ($LASTEXITCODE -ne 0) {
                Write-Host "Warning: Some packages may have failed to install."
            }
        }
    } else {
        Write-Host "Error: Virtual environment activation script not found."
        pause
        exit 1
    }
}

# Check if we're already in a virtual environment, if not create/activate one
if (-not (Test-VirtualEnvironment)) {
    Initialize-VirtualEnvironment
} else {
    Write-Host "Virtual environment already active: $env:VIRTUAL_ENV"
}

# Verify Python and required packages
Write-Host "Checking Python environment..."
python --version
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error: Python not found or not working properly."
    pause
    exit 1
}

# Start MediaMTX RTSP server in a separate external window using batch file
Write-Host "Starting MediaMTX RTSP server in external window..."
$mediamtxBat = "$PSScriptRoot\start_mediamtx.bat"
$mediamtxExe = "$PSScriptRoot\POS-Trigger-Monitor-Production\MediaMTX.exe"
if ((Test-Path $mediamtxExe) -and (Test-Path $mediamtxBat)) {
    # Use batch file to force external window
    Start-Process -FilePath $mediamtxBat -WindowStyle Normal
    Write-Host "✓ MediaMTX started in external window" -ForegroundColor Green
} else {
    Write-Host "Error: MediaMTX executable or batch file not found" -ForegroundColor Red
}

# Wait a moment for MediaMTX to start
Start-Sleep -Seconds 2

# Start FastAPI backend using run_app.py in a separate external window with venv activated  
Write-Host "Starting FastAPI application in external window..."
$webappBat = "$PSScriptRoot\start_webapp.bat"
$venvPython = "$PSScriptRoot\venv\Scripts\python.exe"
if ((Test-Path $venvPython) -and (Test-Path $webappBat)) {
    # Use batch file to force external window
    Start-Process -FilePath $webappBat -WindowStyle Normal
    Write-Host "✓ Web UI started in external window" -ForegroundColor Green
} else {
    Write-Host "Error: Virtual environment or batch file not found" -ForegroundColor Red
    if (-not (Test-Path $venvPython)) { Write-Host "  - Missing: $venvPython" -ForegroundColor Gray }
    if (-not (Test-Path $webappBat)) { Write-Host "  - Missing: $webappBat" -ForegroundColor Gray }
}

# Wait a moment for the web server to start
Write-Host "Waiting for services to start..."
Start-Sleep -Seconds 5

# Check if services are running
Write-Host "Checking service status..."
$rtspRunning = Get-Process -Name "MediaMTX" -ErrorAction SilentlyContinue
$apiRunning = Get-Process -Name "python" -ErrorAction SilentlyContinue

if ($rtspRunning) {
    Write-Host "✓ MediaMTX RTSP server is running (PID: $($rtspRunning.Id -join ', '))" -ForegroundColor Green
} else {
    Write-Host "⚠ MediaMTX RTSP server may not be running" -ForegroundColor Yellow
}

if ($apiRunning) {
    Write-Host "✓ Python/FastAPI processes detected (PID: $($apiRunning.Id -join ', '))" -ForegroundColor Green
} else {
    Write-Host "⚠ No Python processes detected" -ForegroundColor Yellow
}

# Check if ports are listening
$port8090 = netstat -an | Select-String ":8090.*LISTENING"
$port8554 = netstat -an | Select-String ":8554.*LISTENING"
$port8555 = netstat -an | Select-String ":8555.*LISTENING"

if ($port8090) {
    Write-Host "✓ FastAPI server listening on port 8090" -ForegroundColor Green
} else {
    Write-Host "⚠ Port 8090 not listening (FastAPI may not be ready yet)" -ForegroundColor Yellow
}

if ($port8554 -or $port8555) {
    Write-Host "✓ RTSP server listening on RTSP ports" -ForegroundColor Green
} else {
    Write-Host "⚠ RTSP ports may not be listening yet" -ForegroundColor Yellow
}

# (Optional) Open the application in your browser
Write-Host "Opening web interface..."
Start-Sleep -Seconds 2  # Give services a moment to fully start
Start-Process "http://localhost:8090"

Write-Host ""
Write-Host "🚀 Services started!" -ForegroundColor Green
Write-Host "📱 Main Application: http://localhost:8090" -ForegroundColor Cyan
Write-Host "🏢 Verticals Page: http://localhost:8090/verticals" -ForegroundColor Cyan
Write-Host "🤖 Automation Page: http://localhost:8090/automation" -ForegroundColor Cyan
Write-Host "📹 RTSP Streams: http://localhost:8090/rtsp" -ForegroundColor Cyan
Write-Host ""
Write-Host "To stop services, use: .\stop_all.ps1" -ForegroundColor Yellow
Write-Host "Or run: PowerShell -ExecutionPolicy Bypass -File '.\stop_all.ps1'" -ForegroundColor Gray