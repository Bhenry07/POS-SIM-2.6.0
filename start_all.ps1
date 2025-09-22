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

# Start MediaMTX (rtsp-simple-server)
Start-Process -WorkingDirectory "$PSScriptRoot\\app\\services\\bin\\RTSP Helpers" ".\\mediamtx.exe"

# Activate Python virtual environment
. .\\.venv\\Scripts\\Activate.ps1

# Start FastAPI backend (Uvicorn)
Start-Process -WorkingDirectory "$PSScriptRoot" ".\\.venv\\Scripts\\python.exe" "-m uvicorn app.main:app --host 0.0.0.0 --port 8088 --reload"

# (Optional) Open the RTSP manager UI in your browser
Start-Process "http://localhost:8088/rtsp"