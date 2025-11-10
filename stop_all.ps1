# ============================================================================
# POS-Sim-UI Stop Script
# ============================================================================
# This script ONLY stops processes related to POS-Sim-UI:
#   - Python processes running uvicorn/FastAPI (app.main)
#   - MediaMTX RTSP server processes
#   - ffmpeg streaming processes
#   - PowerShell processes started by start_all.ps1
#   - POS-Trigger-Monitor executables
# 
# It will NOT stop other applications like Steam, browsers, etc.
# ============================================================================

# Simple execution policy bypass
if ($PSVersionTable.PSVersion.Major -ge 3) {
    Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process -Force -ErrorAction SilentlyContinue
}

Write-Host "Stopping POS-Sim-UI services..." -ForegroundColor Yellow

# Function to safely kill processes by name
function Stop-ProcessSafely {
    param(
        [string]$ProcessName,
        [string]$DisplayName
    )
    
    try {
        $processes = Get-Process -Name $ProcessName -ErrorAction SilentlyContinue
        if ($processes) {
            Write-Host "Stopping $DisplayName processes..." -ForegroundColor Cyan
            foreach ($process in $processes) {
                Write-Host "  - Stopping PID $($process.Id)" -ForegroundColor Gray
                Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
            }
            Start-Sleep -Seconds 1
            
            # Verify processes are stopped
            $remainingProcesses = Get-Process -Name $ProcessName -ErrorAction SilentlyContinue
            if ($remainingProcesses) {
                Write-Host "  - Warning: Some $DisplayName processes may still be running" -ForegroundColor Red
            } else {
                Write-Host "  - $DisplayName stopped successfully" -ForegroundColor Green
            }
        } else {
            Write-Host "$DisplayName - No running processes found" -ForegroundColor Gray
        }
    }
    catch {
        Write-Host "Error stopping $DisplayName`: $($_.Exception.Message)" -ForegroundColor Red
    }
}

# Function to kill only POS-Sim-UI related processes by port
function Stop-ProcessByPort {
    param(
        [int]$Port,
        [string]$DisplayName
    )
    
    # Only kill these specific process names - all related to POS-Sim-UI
    $allowedToKill = @("python", "pythonw", "mediamtx", "MediaMTX", "ffmpeg", "powershell", "pwsh", "POS-Trigger-Monitor")
    
    try {
        $netstatOutput = netstat -ano | Select-String ":$Port "
        if ($netstatOutput) {
            Write-Host "Checking port $Port ($DisplayName)..." -ForegroundColor Cyan
            foreach ($line in $netstatOutput) {
                if ($line -match '\s+(\d+)$') {
                    $procId = $matches[1]
                    if ($procId -gt 4) {
                        $process = Get-Process -Id $procId -ErrorAction SilentlyContinue
                        if ($process) {
                            # ONLY kill if it's one of our app processes
                            if ($process.ProcessName -in $allowedToKill) {
                                Write-Host "  - Stopping $($process.ProcessName) (PID $procId) using port $Port" -ForegroundColor Yellow
                                Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
                            } else {
                                Write-Host "  - Skipping non-app process: $($process.ProcessName) (PID $procId)" -ForegroundColor Gray
                            }
                        }
                    }
                }
            }
        } else {
            Write-Host "Port $Port ($DisplayName) - No processes found" -ForegroundColor Gray
        }
    }
    catch {
        Write-Host "Error checking port $Port`: $($_.Exception.Message)" -ForegroundColor Red
    }
}

# Stop specific application processes
Write-Host "`n=== Stopping Application Processes ===" -ForegroundColor Yellow

# Stop POS-Trigger-Monitor executables
Stop-ProcessSafely -ProcessName "POS-Trigger-Monitor" -DisplayName "POS-Trigger-Monitor"

# Stop MediaMTX processes (both single and multi-instance)
Stop-ProcessSafely -ProcessName "mediamtx" -DisplayName "MediaMTX RTSP Server"
Stop-ProcessSafely -ProcessName "MediaMTX" -DisplayName "MediaMTX RTSP Server"

# Also use the multi-port MediaMTX stop script if available
$mediamtxStopScript = "$PSScriptRoot\scripts\stop_mediamtx_multi.ps1"
if (Test-Path $mediamtxStopScript) {
    Write-Host "Running multi-port MediaMTX stop script..." -ForegroundColor Cyan
    & $mediamtxStopScript
}


# Aggressively kill all ffmpeg processes, including those run by PowerShell
Write-Host "Checking for any ffmpeg processes (including those run by PowerShell)..." -ForegroundColor Cyan
$allProcs = Get-WmiObject Win32_Process | Where-Object { $_.CommandLine -match 'ffmpeg' }
foreach ($proc in $allProcs) {
    try {
        Write-Host "Killing ffmpeg process PID $($proc.ProcessId) (Parent PID $($proc.ParentProcessId))" -ForegroundColor Magenta
        Stop-Process -Id $proc.ProcessId -Force -ErrorAction SilentlyContinue
    } catch {
        Write-Host "Failed to kill ffmpeg PID $($proc.ProcessId): $($_.Exception.Message)" -ForegroundColor Red
    }
}

# Stop any Python processes that might be running uvicorn
$pythonProcesses = Get-Process -Name "python" -ErrorAction SilentlyContinue
if ($pythonProcesses) {
    Write-Host "Checking Python processes for FastAPI/Uvicorn..." -ForegroundColor Cyan
    foreach ($process in $pythonProcesses) {
        try {
            $commandLine = (Get-WmiObject Win32_Process -Filter "ProcessId = $($process.Id)").CommandLine
            if ($commandLine -and ($commandLine -like "*uvicorn*" -or $commandLine -like "*app.main*")) {
                Write-Host "  - Stopping Python/Uvicorn process (PID $($process.Id))" -ForegroundColor Gray
                Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
            }
        }
        catch {
            # Ignore errors when checking command line
        }
    }
}

# Stop PowerShell processes that are running the applications (but not this one)
Write-Host "Checking PowerShell processes for MediaMTX/FastAPI..." -ForegroundColor Cyan
$currentPID = $PID
$powershellProcesses = Get-Process -Name "powershell" -ErrorAction SilentlyContinue | Where-Object {$_.Id -ne $currentPID}
if ($powershellProcesses) {
    foreach ($process in $powershellProcesses) {
        $shouldStop = $false
        try {
            $commandLine = (Get-WmiObject Win32_Process -Filter "ProcessId = $($process.Id)").CommandLine
            # Identify PowerShell windows started by start_all.ps1 (or running MediaMTX/FastAPI)
            if ($commandLine -and (
                $commandLine -like "*mediamtx*" -or 
                $commandLine -like "*uvicorn*" -or 
                $commandLine -like "*app.main*" -or 
                $commandLine -like "*start_all.ps1*" -or
                $commandLine -like '*python*app/main.py*' -or
                $commandLine -like '*MediaMTX.exe*')) {
                # Do not kill this stop script's process
                Write-Host "  - Stopping PowerShell process running app components (PID $($process.Id))" -ForegroundColor Gray
                $shouldStop = $true
            }
        }
        catch {
            # If we can't get command line, check if it's likely one of our app windows
            try {
                $processAge = (Get-Date) - $process.StartTime
                if ($processAge.TotalMinutes -lt 30) {  # Created in last 30 minutes
                    Write-Host "  - Stopping recent PowerShell process (likely app window) (PID $($process.Id))" -ForegroundColor Gray
                    $shouldStop = $true
                }
            }
            catch {
                # If we can't determine age, skip it for safety
            }
        }
        if ($shouldStop) {
            # Double check: do not kill this stop script's process
            if ($process.Id -ne $currentPID) {
                Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
            }
        }
    }
}

# Stop processes by port as backup
Write-Host "`n=== Checking Port 8090 (FastAPI) ===" -ForegroundColor Yellow
# Only kill POS-Sim-UI related processes on port 8090
$appProcessNames = @("python", "pythonw", "POS-Trigger-Monitor", "uvicorn")
$port8090Output = netstat -ano | Select-String ":8090 "
if ($port8090Output) {
    Write-Host "Found processes using port 8090..." -ForegroundColor Cyan
    foreach ($line in $port8090Output) {
        if ($line -match '\s+(\d+)$') {
            $processId = $matches[1]
            if ($processId -gt 4) {
                $proc = Get-Process -Id $processId -ErrorAction SilentlyContinue
                if ($proc) {
                    # ONLY kill if it's a POS-Sim-UI app process
                    if ($proc.ProcessName -in $appProcessNames) {
                        Write-Host "  - Stopping POS-Sim-UI process: $($proc.ProcessName) (PID $processId)" -ForegroundColor Yellow
                        cmd /c "taskkill /F /PID $processId" 2>$null
                        Start-Sleep -Milliseconds 500
                    } else {
                        Write-Host "  - Skipping non-app process: $($proc.ProcessName) (PID $processId)" -ForegroundColor Gray
                    }
                }
            }
        }
    }
    # Wait a moment for ports to be released
    Write-Host "Waiting for port 8090 to be released..." -ForegroundColor Cyan
    Start-Sleep -Seconds 2
} else {
    Write-Host "No POS-Sim-UI processes found on port 8090" -ForegroundColor Green
}

Write-Host "`n=== Stopping Processes by Port ===" -ForegroundColor Yellow
Stop-ProcessByPort -Port 8090 -DisplayName "FastAPI Web Server"
Stop-ProcessByPort -Port 8000 -DisplayName "FastAPI Web Server (alt)"
Stop-ProcessByPort -Port 8554 -DisplayName "RTSP Server"
Stop-ProcessByPort -Port 8888 -DisplayName "HLS Server"
Stop-ProcessByPort -Port 8889 -DisplayName "WebRTC Server"
Stop-ProcessByPort -Port 1935 -DisplayName "RTMP Server"

Write-Host "`n=== Final Verification ===" -ForegroundColor Yellow

# Final check
$finalCheck = @(
    @{Name="POS-Trigger-Monitor"; Port=8090},
    @{Name="MediaMTX"; Port=8554},
    @{Name="python"; Port=8090}
)

foreach ($check in $finalCheck) {
    $processes = Get-Process -Name $check.Name -ErrorAction SilentlyContinue
    if ($processes) {
        Write-Host "Warning: $($check.Name) processes still running:" -ForegroundColor Red
        foreach ($p in $processes) {
            Write-Host "  - PID $($p.Id)" -ForegroundColor Red
        }
    }
}


# Final cleanup: Only kill POS-Sim-UI processes on critical ports
$criticalPorts = @(8090, 8554, 1935, 8888, 8889)
$appProcessNames = @("python", "pythonw", "mediamtx", "MediaMTX", "ffmpeg", "POS-Trigger-Monitor", "uvicorn")
Write-Host "`n=== Final Port Cleanup (POS-Sim-UI processes only) ===" -ForegroundColor Yellow
foreach ($port in $criticalPorts) {
    $netstatLines = netstat -ano | Select-String ":$port "
    $killedPids = @()
    foreach ($line in $netstatLines) {
        if ($line -match '\s+(\d+)$') {
            $procId = $matches[1]
            if ($procId -gt 4 -and -not $killedPids.Contains($procId)) {
                try {
                    $proc = Get-Process -Id $procId -ErrorAction SilentlyContinue
                    if ($proc) {
                        # ONLY kill if it's a POS-Sim-UI app process
                        if ($proc.ProcessName -in $appProcessNames) {
                            Write-Host "Stopping POS-Sim-UI process: $($proc.ProcessName) (PID $procId) on port $port" -ForegroundColor Magenta
                            cmd /c "taskkill /F /PID $procId" 2>$null
                            $killedPids += $procId
                        } else {
                            Write-Host "Skipping non-app process: $($proc.ProcessName) (PID $procId) on port $port" -ForegroundColor Gray
                        }
                    }
                } catch {
                    $errMsg = $_.Exception.Message
                    Write-Host "Error checking PID $procId on port $port`: $errMsg" -ForegroundColor Red
                }
            }
        }
    }
}

# Final port check
$portsToCheck = @(8090, 8554, 8888, 8889, 1935)
foreach ($port in $portsToCheck) {
    $portInUse = netstat -ano | Select-String ":$port " | Select-Object -First 1
    if ($portInUse) {
        Write-Host "Warning: Port $port still in use" -ForegroundColor Red
    } else {
        Write-Host "Port $port is free" -ForegroundColor Green
    }
}

Write-Host "`nPOS-Sim-UI services shutdown complete." -ForegroundColor Green
Write-Host "You can now restart the services with start_all.ps1" -ForegroundColor Cyan

# Wait for user input if running interactively
if ($Host.Name -eq "ConsoleHost") {
    Write-Host "`nPress any key to exit..." -ForegroundColor Gray
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
}