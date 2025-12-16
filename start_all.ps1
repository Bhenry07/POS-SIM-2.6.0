# ============================================================================
# NOTE: This script starts BOTH the web server AND MediaMTX automatically
#
# For web-only startup (recommended workflow):
# - Use start_web.ps1 to launch only the FastAPI server
# - Control MediaMTX and other services via http://localhost:8090/services
#
# This script is kept for backward compatibility and automated deployments
# ============================================================================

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
    param([string]$SearchPath)
    $venvNames = @('venv', '.venv', 'env', '.env', 'virtualenv')
    foreach ($name in $venvNames) {
        $testPath = Join-Path $SearchPath "$name\Scripts\Activate.ps1"
        if (Test-Path $testPath) {
            return @{
                Name = $name
                Path = Join-Path $SearchPath $name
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

# Determine the correct MediaMTX path relative to script location
$mediamtxPath = Join-Path $PSScriptRoot "app\services\bin\RTSP Helpers"
$mediamtxExe = Join-Path $mediamtxPath "mediamtx.exe"

if (Test-Path $mediamtxExe) {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$mediamtxPath'; .\mediamtx.exe"
} else {
    Write-Host "       [ERROR] MediaMTX not found at: $mediamtxExe" -ForegroundColor Red
    Write-Host "       Continuing without RTSP server..." -ForegroundColor Yellow
}

# Wait for MediaMTX to start and listen on port 8554
Write-Host "       Waiting for RTSP server to be ready (port 8554)..." -ForegroundColor Gray
if (Test-Port -Port 8554 -TimeoutSeconds 10) {
    Write-Host "       [OK] RTSP server is ready" -ForegroundColor Green
} else {
    Write-Host "       [WARNING] RTSP server may not have started properly" -ForegroundColor Yellow
    Write-Host "       Continuing anyway..." -ForegroundColor Gray
}

Write-Host ""

# Step 2: Detect RTSP hardware acceleration (informational)
Write-Host "[2/3] Detecting RTSP hardware acceleration..." -ForegroundColor Yellow
Write-Host "       [INFO] Optimal preset will auto-apply after FastAPI starts" -ForegroundColor Gray
Write-Host "       Check the FastAPI window for hardware detection results" -ForegroundColor Gray
Write-Host ""

# Step 3: Start FastAPI backend (Uvicorn) in a new window
Write-Host "[3/3] Starting FastAPI web application..." -ForegroundColor Yellow

# Check for virtual environment
$venvInfo = Find-VirtualEnvironment -SearchPath $PSScriptRoot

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
& '$PSScriptRoot\.venv\Scripts\python.exe' -m uvicorn app.main:app --host 0.0.0.0 --port 8090 --reload

Write-Host ''
Write-Host 'Waiting for server to start...' -ForegroundColor Gray
Start-Sleep -Seconds 3

Write-Host 'Detecting hardware and applying optimal RTSP preset...' -ForegroundColor Yellow
`$applyOutput = & '$PSScriptRoot\.venv\Scripts\python.exe' check_rtsp_hardware.py --apply 2>&1 | Out-String
if (`$LASTEXITCODE -eq 0) {
    Write-Host 'RTSP preset applied successfully!' -ForegroundColor Green
    
    # Extract and display which preset was applied
    if (`$applyOutput -match 'Applied preset: (\w+)') {
        Write-Host \"Preset: `$(`$matches[1])\" -ForegroundColor Cyan
    } elseif (`$applyOutput -match 'nvenc_32streams') {
        Write-Host 'Preset: nvenc_32streams (NVIDIA GPU - 32 streams)' -ForegroundColor Cyan
    } elseif (`$applyOutput -match 'qsv_32streams') {
        Write-Host 'Preset: qsv_32streams (Intel Quick Sync - 32 streams)' -ForegroundColor Cyan
    } elseif (`$applyOutput -match 'ultra_low_32streams') {
        Write-Host 'Preset: ultra_low_32streams (Software - 32 streams)' -ForegroundColor Cyan
    }
    
    # Try to get preset from API
    Start-Sleep -Seconds 1
    try {
        `$settings = Invoke-RestMethod -Uri 'http://localhost:8090/api/rtsp/settings' -Method Get -ErrorAction SilentlyContinue
        if (`$settings.current_preset) {
            Write-Host \"Active Preset: `$(`$settings.current_preset)\" -ForegroundColor Green
            Write-Host \"Codec: `$(`$settings.codec) | Resolution: `$(`$settings.resolution) | FPS: `$(`$settings.fps) | Bitrate: `$(`$settings.bitrate_kbps)kbps\" -ForegroundColor Gray
        }
    } catch {
        # Silently continue if API not ready yet
    }
} else {
    Write-Host 'RTSP preset will be applied once server is ready' -ForegroundColor Yellow
}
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
    
    # Wait a moment for preset to be applied, then check
    Start-Sleep -Seconds 2
    try {
        $hwInfo = Invoke-RestMethod -Uri 'http://localhost:8090/api/rtsp/hardware' -Method Get -ErrorAction SilentlyContinue
        $settings = Invoke-RestMethod -Uri 'http://localhost:8090/api/rtsp/settings' -Method Get -ErrorAction SilentlyContinue
        
        if ($hwInfo.recommended_preset) {
            Write-Host ""
            Write-Host "RTSP Configuration:" -ForegroundColor Yellow
            Write-Host "  Recommended Preset: $($hwInfo.recommended_preset)" -ForegroundColor Cyan
            
            if ($hwInfo.has_nvenc) {
                Write-Host "  Hardware: NVIDIA GPU (NVENC)" -ForegroundColor Green
            } elseif ($hwInfo.has_qsv) {
                Write-Host "  Hardware: Intel Quick Sync (QSV)" -ForegroundColor Green
            } elseif ($hwInfo.has_amf) {
                Write-Host "  Hardware: AMD GPU (AMF)" -ForegroundColor Green
            } else {
                Write-Host "  Hardware: Software Encoding" -ForegroundColor Yellow
            }
            
            if ($settings.codec) {
                Write-Host "  Active Settings: $($settings.codec) | $($settings.resolution) | $($settings.fps)fps | $($settings.bitrate_kbps)kbps" -ForegroundColor Gray
            }
        }
    } catch {
        # Silently continue if API call fails
    }
} else {
    Write-Host "       [WARNING] Web server may not have started properly" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "All services started successfully!" -ForegroundColor Green
Write-Host "Opening web interface..." -ForegroundColor Cyan

Write-Host ""
Write-Host "Services started!" -ForegroundColor Green
Write-Host "Main Application: http://localhost:8090" -ForegroundColor Cyan
Write-Host "Verticals Page: http://localhost:8090/verticals" -ForegroundColor Cyan
Write-Host "Automation Page: http://localhost:8090/automation" -ForegroundColor Cyan
Write-Host "RTSP Streams: http://localhost:8090/rtsp" -ForegroundColor Cyan
Write-Host ""

# (Optional) Open the RTSP manager UI in your browser
Start-Sleep -Seconds 1
Start-Process "http://localhost:8090/rtsp"
