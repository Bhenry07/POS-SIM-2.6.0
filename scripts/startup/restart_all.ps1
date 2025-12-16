# Restart POS-Sim-UI and related processes
# This script stops all relevant processes and restarts the app and MediaMTX

Write-Host "Stopping all POS-Sim-UI and MediaMTX processes..."

# Stop all relevant processes (FastAPI, Uvicorn, MediaMTX, Python, etc.)
$processes = @("uvicorn", "python", "MediaMTX", "POS-Trigger-Monitor", "POS-Sim-UI", "POSDataTest")
foreach ($proc in $processes) {
    Get-Process | Where-Object { $_.ProcessName -like "$proc*" } | ForEach-Object {
        try {
            Write-Host "Stopping process: $($_.ProcessName) (PID $($_.Id))"
            Stop-Process -Id $_.Id -Force
        } catch {
            Write-Host "Could not stop process: $($_.ProcessName)"
        }
    }
}

# Free up ports (8090, 8554, 1003, 8654, etc.)
$ports = @(8090, 8554, 1003, 8654)
foreach ($port in $ports) {
    $netstat = netstat -ano | Select-String ":$port"
    foreach ($line in $netstat) {
        $procId = ($line -split '\s+')[-1]
        if ($procId -match '^\d+$') {
            try {
                Write-Host "Killing process on port $port (PID $procId)"
                Stop-Process -Id $procId -Force
            } catch {}
        }
    }
}

Start-Sleep -Seconds 2

Write-Host "Starting MediaMTX and POS-Sim-UI..."

# Start MediaMTX (if present)
$mediamtxPath = "./POS-Trigger-Monitor-Production/MediaMTX.exe"
if (Test-Path $mediamtxPath) {
    Start-Process -FilePath $mediamtxPath -WorkingDirectory (Split-Path $mediamtxPath) -WindowStyle Minimized
    Write-Host "Started MediaMTX."
} else {
    Write-Host "MediaMTX.exe not found. Skipping."
}

# Start FastAPI backend
$backendScript = "./start_all.ps1"
if (Test-Path $backendScript) {
    Write-Host "Starting backend using start_all.ps1..."
    Start-Process -FilePath "powershell.exe" -ArgumentList "-ExecutionPolicy Bypass -File $backendScript" -WindowStyle Minimized
} else {
    Write-Host "start_all.ps1 not found. Please start backend manually."
}

Write-Host "Restart complete."
