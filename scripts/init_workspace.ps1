# Initialize workspace for POS-Sim-UI
# This script creates necessary directories and default configuration files

# Check if running with bypass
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

Write-Host "Initializing workspace..."

# Create required directories
$dirs = @(
    "data/outbox",
    "data/outgoing",
    "mediamtx",
    "app/bin",
    "videos"
)

foreach ($dir in $dirs) {
    New-Item -Path $dir -ItemType Directory -Force
    Write-Host "Created directory: $dir"
}

# Create default config.json if it doesn't exist
$configPath = "data/config.json"
if (-not (Test-Path $configPath)) {
    $defaultConfig = @{
        target_host = "127.0.0.1"
        target_port = 1003
        protocol = "TCP"
        message_format = "TEXT"
        rate_tps = 5
        line_timestamp = "EPOCH"
        history_retention = 5000
        site_id = "1"
        terminal_id = "POS1"
        operator = "101"
        operator_name = "Operator"
        profile_name = ""
        target_proto = "TCP"
        translator_compat = $false
        terminals = @(
            @{
                terminal_id = "Terminal1"
                site_id = "1"
                operator = "101"
                operator_name = "Operator1"
            }
        )
    }
    $defaultConfig | ConvertTo-Json -Depth 10 | Set-Content $configPath
    Write-Host "Created default config.json"
}

# Create empty automation schedules/tasks if they don't exist
$automationDir = "data/automation"
New-Item -Path $automationDir -ItemType Directory -Force

$schedulesPath = "$automationDir/schedules.json"
if (-not (Test-Path $schedulesPath)) {
    "[]" | Set-Content $schedulesPath
    Write-Host "Created empty schedules.json"
}

$tasksPath = "$automationDir/tasks.json"
if (-not (Test-Path $tasksPath)) {
    "[]" | Set-Content $tasksPath
    Write-Host "Created empty tasks.json"
}

Write-Host "`nWorkspace initialized successfully!"
Write-Host "Next steps:"
Write-Host "1. Activate virtual environment: .venv\Scripts\activate"
Write-Host "2. Install dependencies: pip install -r requirements.txt"
Write-Host "3. Copy any video files to the videos/ directory"
Write-Host "4. Start the app: python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"