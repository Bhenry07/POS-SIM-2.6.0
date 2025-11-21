# Package script for POS-Sim-UI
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

$sourceRoot = $PSScriptRoot
$distRoot = "$sourceRoot\dist\pos-sim-ui"

Write-Host "Packaging POS-Sim-UI..."

# Create necessary directories
New-Item -ItemType Directory -Force -Path "$distRoot\app"
New-Item -ItemType Directory -Force -Path "$distRoot\data"
New-Item -ItemType Directory -Force -Path "$distRoot\bin\rtsp"
New-Item -ItemType Directory -Force -Path "$distRoot\videos"

# Copy main application code
Copy-Item -Path "$sourceRoot\app\*" -Destination "$distRoot\app" -Recurse -Force
Copy-Item -Path "$sourceRoot\requirements.txt" -Destination "$distRoot" -Force

# Copy data files (if they exist)
Copy-Item -Path "$sourceRoot\data\catalog.json" -Destination "$distRoot\data" -Force -ErrorAction SilentlyContinue
Copy-Item -Path "$sourceRoot\data\config.json" -Destination "$distRoot\data" -Force -ErrorAction SilentlyContinue

# Copy MediaMTX
Copy-Item -Path "$sourceRoot\app\services\bin\RTSP Helpers\mediamtx.exe" -Destination "$distRoot\bin\rtsp" -Force
Copy-Item -Path "$sourceRoot\app\services\bin\RTSP Helpers\mediamtx.yml" -Destination "$distRoot\bin\rtsp" -Force

Write-Host "Creating deployment package..."
Compress-Archive -Path "$distRoot\*" -DestinationPath "$sourceRoot\dist\pos-sim-ui.zip" -Force

Write-Host "Package created successfully at: $sourceRoot\dist\pos-sim-ui.zip"