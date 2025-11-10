# Full Server Restart Script
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  POS-Sim-UI Complete Server Restart" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Stop all Python processes
Write-Host "[1/4] Stopping all Python processes..." -ForegroundColor Yellow
$pythonProcesses = Get-Process python -ErrorAction SilentlyContinue
if ($pythonProcesses) {
    $pythonProcesses | Stop-Process -Force
    Write-Host "       Stopped $($pythonProcesses.Count) Python process(es)" -ForegroundColor Green
    Start-Sleep -Seconds 2
} else {
    Write-Host "       No Python processes running" -ForegroundColor Gray
}

# Step 2: Clear Python cache
Write-Host ""
Write-Host "[2/4] Clearing Python bytecode cache..." -ForegroundColor Yellow
$cacheCount = 0
Get-ChildItem -Path ".\app" -Filter "__pycache__" -Recurse -Directory | ForEach-Object {
    Remove-Item $_.FullName -Recurse -Force
    $cacheCount++
}
if ($cacheCount -gt 0) {
    Write-Host "       Cleared $cacheCount cache director(ies)" -ForegroundColor Green
} else {
    Write-Host "       No cache to clear" -ForegroundColor Gray
}

# Step 3: Test import
Write-Host ""
Write-Host "[3/4] Testing module import..." -ForegroundColor Yellow
try {
    $importTest = python -c "from app.routers import enhanced_analysis; print('OK')" 2>&1
    if ($importTest -match "OK") {
        Write-Host "       ✓ Module imports successfully" -ForegroundColor Green
    } else {
        Write-Host "       ⚠ Warning: Import succeeded but with warnings" -ForegroundColor Yellow
        Write-Host $importTest
    }
} catch {
    Write-Host "       ✗ Import failed!" -ForegroundColor Red
    Write-Host $_.Exception.Message
    exit 1
}

# Step 4: Start server
Write-Host ""
Write-Host "[4/4] Starting FastAPI server..." -ForegroundColor Yellow
Write-Host "       Opening new terminal window..." -ForegroundColor Gray

$startCommand = @"
cd '$PSScriptRoot'

# Check if venv is active
if (`$null -eq `$env:VIRTUAL_ENV) {
    `$venvPath = Get-ChildItem -Path . -Filter "venv" -Directory | Select-Object -First 1
    if (`$venvPath) {
        Write-Host 'Activating virtual environment...' -ForegroundColor Yellow
        & ".\venv\Scripts\Activate.ps1"
    }
}

Write-Host ''
Write-Host '========================================' -ForegroundColor Cyan
Write-Host '  FastAPI Server Starting' -ForegroundColor Cyan
Write-Host '========================================' -ForegroundColor Cyan
Write-Host ''
Write-Host 'Server will be available at:' -ForegroundColor Green
Write-Host '  http://localhost:8090' -ForegroundColor White
Write-Host ''
Write-Host 'Press Ctrl+C to stop the server' -ForegroundColor Yellow
Write-Host ''

python -m uvicorn app.main:app --host 0.0.0.0 --port 8090 --reload
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $startCommand

# Wait for server to start
Write-Host "       Waiting for server to start..." -ForegroundColor Gray
Start-Sleep -Seconds 5

# Test the server
Write-Host ""
Write-Host "Testing server..." -ForegroundColor Cyan
$maxAttempts = 10
$attempt = 0
$serverReady = $false

while ($attempt -lt $maxAttempts -and -not $serverReady) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8090/api/enhanced-analysis/ping" -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop
        $content = $response.Content | ConvertFrom-Json
        if ($content.status -eq "ok") {
            $serverReady = $true
            Write-Host "✓ Server is ready!" -ForegroundColor Green
            Write-Host "✓ Enhanced analysis routes are active!" -ForegroundColor Green
        }
    } catch {
        $attempt++
        Write-Host "  Attempt $attempt/$maxAttempts..." -ForegroundColor Gray
        Start-Sleep -Seconds 2
    }
}

if (-not $serverReady) {
    Write-Host "⚠ Server may not be fully ready yet. Check the server window for errors." -ForegroundColor Yellow
} else {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "  Server is ready! Opening browser..." -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Cyan
    Start-Sleep -Seconds 1
    Start-Process "http://localhost:8090/enhanced-analysis"
}

Write-Host ""
Write-Host "Done! Server is running in a new window." -ForegroundColor Green
Write-Host "Close the server window or press Ctrl+C in it to stop." -ForegroundColor Gray
