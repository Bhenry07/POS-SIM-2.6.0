# Stop All MediaMTX Instances Script

$ErrorActionPreference = "Continue"

Write-Host "=== Stopping All MediaMTX Instances ==="
Write-Host ""

# Find all MediaMTX processes
$mediamtxProcesses = Get-Process -Name "MediaMTX" -ErrorAction SilentlyContinue

if ($mediamtxProcesses) {
    Write-Host "Found $($mediamtxProcesses.Count) MediaMTX process(es):"
    
    foreach ($process in $mediamtxProcesses) {
        Write-Host "Stopping MediaMTX PID $($process.Id)..."
        try {
            $process.Kill()
            $process.WaitForExit(5000)  # Wait up to 5 seconds
            Write-Host "Successfully stopped PID $($process.Id)"
        }
        catch {
            Write-Warning "Failed to stop PID $($process.Id): $_"
        }
    }
    
    Write-Host ""
    Write-Host "All MediaMTX instances stopped."
} else {
    Write-Host "No MediaMTX processes found."
}

# Clean up temp config files
$baseDir = Split-Path -Parent $PSScriptRoot
$tempConfigDir = Join-Path $baseDir "temp\mediamtx"

if (Test-Path $tempConfigDir) {
    try {
        Remove-Item -Path $tempConfigDir -Recurse -Force
        Write-Host "Cleaned up temporary config files."
    }
    catch {
        Write-Warning "Failed to clean up temp configs: $_"
    }
}

Write-Host ""
Write-Host "MediaMTX cleanup complete."