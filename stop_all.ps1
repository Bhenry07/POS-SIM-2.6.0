# ============================================================================
# Stop All POS-Sim-UI Processes
# ============================================================================
# This script stops ALL processes related to the POS-Sim-UI application:
# - Web server (Python/Uvicorn)
# - MediaMTX RTSP server
# - All ffmpeg streaming processes
# - Any other related background processes
# ============================================================================

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Stopping All POS-Sim-UI Services" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$stoppedCount = 0
$errorCount = 0

# Function to stop processes by name
function Stop-ProcessByName {
    param(
        [string]$ProcessName,
        [string]$DisplayName
    )
    
    try {
        $processes = Get-Process -Name $ProcessName -ErrorAction SilentlyContinue
        
        if ($processes) {
            $count = ($processes | Measure-Object).Count
            Write-Host "[*] Stopping $DisplayName ($count process(es))..." -ForegroundColor Yellow
            
            $processes | ForEach-Object {
                try {
                    Stop-Process -Id $_.Id -Force -ErrorAction Stop
                    Write-Host "    ✓ Stopped PID: $($_.Id)" -ForegroundColor Green
                    $script:stoppedCount++
                }
                catch {
                    Write-Host "    ✗ Failed to stop PID: $($_.Id) - $($_.Exception.Message)" -ForegroundColor Red
                    $script:errorCount++
                }
            }
            
            # Wait a moment for processes to terminate
            Start-Sleep -Milliseconds 500
        }
        else {
            Write-Host "[√] $DisplayName - Not running" -ForegroundColor Gray
        }
    }
    catch {
        Write-Host "[!] Error checking $DisplayName - $($_.Exception.Message)" -ForegroundColor Red
        $script:errorCount++
    }
}

# Function to stop Python processes running uvicorn
function Stop-WebServer {
    Write-Host "[*] Stopping Web Server (Python/Uvicorn)..." -ForegroundColor Yellow
    
    try {
        $pythonProcs = Get-Process -Name python -ErrorAction SilentlyContinue
        
        if ($pythonProcs) {
            $uvicornProcs = $pythonProcs | Where-Object {
                $cmdline = (Get-CimInstance Win32_Process -Filter "ProcessId = $($_.Id)" -ErrorAction SilentlyContinue).CommandLine
                $cmdline -and ($cmdline -like "*uvicorn*" -or $cmdline -like "*app.main*")
            }
            
            if ($uvicornProcs) {
                $count = ($uvicornProcs | Measure-Object).Count
                Write-Host "    Found $count web server process(es)" -ForegroundColor Cyan
                
                $uvicornProcs | ForEach-Object {
                    try {
                        Stop-Process -Id $_.Id -Force -ErrorAction Stop
                        Write-Host "    ✓ Stopped PID: $($_.Id)" -ForegroundColor Green
                        $script:stoppedCount++
                    }
                    catch {
                        Write-Host "    ✗ Failed to stop PID: $($_.Id)" -ForegroundColor Red
                        $script:errorCount++
                    }
                }
            }
            else {
                Write-Host "    No uvicorn processes found" -ForegroundColor Gray
            }
        }
        else {
            Write-Host "[√] Web Server - Not running" -ForegroundColor Gray
        }
    }
    catch {
        Write-Host "[!] Error stopping web server - $($_.Exception.Message)" -ForegroundColor Red
        $script:errorCount++
    }
}

# Stop all services in order
Write-Host "Step 1: Stopping Web Server" -ForegroundColor Cyan
Write-Host "─────────────────────────────" -ForegroundColor DarkGray
Stop-WebServer
Write-Host ""

Write-Host "Step 2: Stopping RTSP Streams" -ForegroundColor Cyan
Write-Host "─────────────────────────────" -ForegroundColor DarkGray
Stop-ProcessByName -ProcessName "ffmpeg" -DisplayName "ffmpeg (RTSP streams)"
Write-Host ""

Write-Host "Step 3: Stopping MediaMTX Server" -ForegroundColor Cyan
Write-Host "─────────────────────────────" -ForegroundColor DarkGray
Stop-ProcessByName -ProcessName "mediamtx" -DisplayName "MediaMTX RTSP server"
Write-Host ""

Write-Host "Step 4: Cleanup - Any remaining processes" -ForegroundColor Cyan
Write-Host "─────────────────────────────" -ForegroundColor DarkGray

# Check for any PowerShell windows that might be running our scripts
$currentPID = $PID
$powershellProcs = Get-Process -Name powershell -ErrorAction SilentlyContinue | Where-Object {
    $_.Id -ne $currentPID
}

if ($powershellProcs) {
    Write-Host "[*] Found $($powershellProcs.Count) other PowerShell process(es)" -ForegroundColor Yellow
    Write-Host "    Checking for POS-Sim-UI related windows..." -ForegroundColor Gray
    
    $powershellProcs | ForEach-Object {
        $cmdline = (Get-CimInstance Win32_Process -Filter "ProcessId = $($_.Id)" -ErrorAction SilentlyContinue).CommandLine
        if ($cmdline -and ($cmdline -like "*start_all*" -or $cmdline -like "*mediamtx*" -or $cmdline -like "*uvicorn*")) {
            try {
                Write-Host "    ✓ Stopping related PowerShell window (PID: $($_.Id))" -ForegroundColor Green
                Stop-Process -Id $_.Id -Force -ErrorAction Stop
                $script:stoppedCount++
            }
            catch {
                Write-Host "    ✗ Failed to stop PowerShell window (PID: $($_.Id))" -ForegroundColor Red
                $script:errorCount++
            }
        }
    }
}
else {
    Write-Host "[√] No other PowerShell processes found" -ForegroundColor Gray
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Stopped: $stoppedCount process(es)" -ForegroundColor $(if ($stoppedCount -gt 0) { "Green" } else { "Gray" })
Write-Host "Errors:  $errorCount" -ForegroundColor $(if ($errorCount -gt 0) { "Red" } else { "Green" })
Write-Host ""

if ($stoppedCount -eq 0 -and $errorCount -eq 0) {
    Write-Host "All services were already stopped." -ForegroundColor Green
}
elseif ($errorCount -gt 0) {
    Write-Host "Some processes could not be stopped. Try running as Administrator." -ForegroundColor Yellow
}
else {
    Write-Host "All POS-Sim-UI services stopped successfully!" -ForegroundColor Green
}

Write-Host ""
