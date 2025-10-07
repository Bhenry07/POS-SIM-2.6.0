# Multi-Port MediaMTX Startup Script
# Starts MediaMTX instances on ports required by verticals

$ErrorActionPreference = "Stop"

# Base directory
$baseDir = Split-Path -Parent $PSScriptRoot

# MediaMTX executable and config paths
$mediamtxExe = Join-Path $baseDir "POS-Trigger-Monitor-Production\MediaMTX.exe"
$configTemplate = Join-Path $baseDir "POS-Trigger-Monitor-Production\mediamtx.yml"
$tempConfigDir = Join-Path $baseDir "temp\mediamtx"

# Ensure temp config directory exists
if (!(Test-Path $tempConfigDir)) {
    New-Item -ItemType Directory -Path $tempConfigDir -Force | Out-Null
}

# Function to get vertical ports from config files
function Get-VerticalPorts {
    $ports = @()
    $verticalDir = Join-Path $baseDir "data\verticals"
    
    if (Test-Path $verticalDir) {
        $verticalFolders = Get-ChildItem -Path $verticalDir -Directory
        
        foreach ($folder in $verticalFolders) {
            $configFile = Join-Path $folder.FullName "config.json"
            if (Test-Path $configFile) {
                try {
                    $config = Get-Content $configFile | ConvertFrom-Json
                    if ($config.base_rtsp_port) {
                        $ports += $config.base_rtsp_port
                        Write-Host "Found vertical '$($folder.Name)' using port $($config.base_rtsp_port)"
                    }
                }
                catch {
                    Write-Warning "Failed to parse config for vertical '$($folder.Name)': $($_.Exception.Message)"
                }
            }
        }
    }
    
    # Always include default port 8554
    $ports += 8554
    
    # Remove duplicates and sort
    return ($ports | Sort-Object -Unique)
}

# Function to create MediaMTX config for specific port
function Create-MediaMTXConfig {
    param(
        [int]$Port,
        [string]$OutputPath
    )
    
    # Read template config
    $configContent = Get-Content $configTemplate -Raw
    
    # Replace port in config
    $configContent = $configContent -replace "rtspAddress: :8554", "rtspAddress: :$Port"
    
    # Write modified config
    $configContent | Out-File -FilePath $OutputPath -Encoding UTF8
    
    Write-Host "Created MediaMTX config for port $Port at $OutputPath"
}

# Function to start MediaMTX instance
function Start-MediaMTXInstance {
    param(
        [int]$Port,
        [string]$ConfigPath
    )
    
    Write-Host "Starting MediaMTX on port $Port..."
    
    try {
        $process = Start-Process -FilePath $mediamtxExe -ArgumentList $ConfigPath -WindowStyle Hidden -PassThru
        Start-Sleep -Seconds 2
        
        if (!$process.HasExited) {
            Write-Host "MediaMTX started on port $Port (PID: $($process.Id))"
            return $process
        } else {
            Write-Error "MediaMTX failed to start on port $Port"
            return $null
        }
    }
    catch {
        Write-Error "Failed to start MediaMTX on port $Port`: $($_.Exception.Message)"
        return $null
    }
}

# Function to check if port is in use
function Test-PortInUse {
    param([int]$Port)
    
    try {
        $connection = Test-NetConnection -ComputerName localhost -Port $Port -WarningAction SilentlyContinue
        return $connection.TcpTestSucceeded
    }
    catch {
        return $false
    }
}

# Main execution
Write-Host "=== Multi-Port MediaMTX Startup ==="
Write-Host ""

# Check if MediaMTX executable exists
if (!(Test-Path $mediamtxExe)) {
    Write-Error "MediaMTX executable not found at: $mediamtxExe"
    exit 1
}

# Check if config template exists
if (!(Test-Path $configTemplate)) {
    Write-Error "MediaMTX config template not found at: $configTemplate"
    exit 1
}

# Get required ports from vertical configurations
Write-Host "Scanning vertical configurations..."
$ports = Get-VerticalPorts

if ($ports.Count -eq 0) {
    Write-Warning "No ports found in vertical configurations, using default port 8554"
    $ports = @(8554)
}

Write-Host ""
Write-Host "Required RTSP ports: $($ports -join ', ')"
Write-Host ""

# Start MediaMTX instances for each port
$startedProcesses = @()

foreach ($port in $ports) {
    # Check if port is already in use
    if (Test-PortInUse -Port $port) {
        Write-Host "Port $port is already in use, skipping..."
        continue
    }
    
    # Create config file for this port
    $configFile = Join-Path $tempConfigDir "mediamtx_$port.yml"
    Create-MediaMTXConfig -Port $port -OutputPath $configFile
    
    # Start MediaMTX instance
    $process = Start-MediaMTXInstance -Port $port -ConfigPath $configFile
    
    if ($process) {
        $startedProcesses += @{
            Port = $port
            Process = $process
            ConfigFile = $configFile
        }
    }
}

Write-Host ""

if ($startedProcesses.Count -gt 0) {
    Write-Host "=== MediaMTX Multi-Port Summary ==="
    foreach ($instance in $startedProcesses) {
        Write-Host "Port $($instance.Port) - PID $($instance.Process.Id)"
    }
    Write-Host ""
    Write-Host "All MediaMTX instances are running!"
    Write-Host "To stop all instances, run: stop_mediamtx_multi.ps1"
} else {
    Write-Warning "No MediaMTX instances were started!"
    exit 1
}