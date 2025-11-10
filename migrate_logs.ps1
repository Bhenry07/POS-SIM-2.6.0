# Log File Migration Script
# Migrates existing log files to the new organized structure

Write-Host "=== Log File Migration ===" -ForegroundColor Cyan

# Create Logs directory structure
$logCategories = @(
    "AI Logs",
    "Transaction Logs",
    "Video Logs",
    "Analytics Logs",
    "RTSP Logs",
    "Debug Logs",
    "Error Logs",
    "System Logs",
    "API Logs"
)

Write-Host "`nCreating log category directories..." -ForegroundColor Yellow
foreach ($category in $logCategories) {
    $path = "Logs\$category"
    if (!(Test-Path $path)) {
        New-Item -ItemType Directory -Force -Path $path | Out-Null
        Write-Host "  ✓ Created: $path" -ForegroundColor Green
    } else {
        Write-Host "  ✓ Exists: $path" -ForegroundColor Gray
    }
}

# Migrate enhanced_analysis.log if it exists
Write-Host "`nChecking for existing log files..." -ForegroundColor Yellow
if (Test-Path "enhanced_analysis.log") {
    Write-Host "  Found: enhanced_analysis.log" -ForegroundColor Yellow
    
    # Move to Analytics Logs
    Move-Item -Path "enhanced_analysis.log" -Destination "Logs\Analytics Logs\enhanced_analysis.log" -Force
    Write-Host "  ✓ Moved to: Logs\Analytics Logs\enhanced_analysis.log" -ForegroundColor Green
} else {
    Write-Host "  No enhanced_analysis.log found in root directory" -ForegroundColor Gray
}

# Check for any other .log files in root
Write-Host "`nScanning for other .log files in root..." -ForegroundColor Yellow
$rootLogs = Get-ChildItem -Path "." -Filter "*.log" -File
if ($rootLogs.Count -gt 0) {
    Write-Host "  Found $($rootLogs.Count) log file(s):" -ForegroundColor Yellow
    foreach ($log in $rootLogs) {
        Write-Host "    - $($log.Name)" -ForegroundColor Gray
    }
    Write-Host "`n  Consider moving these to appropriate Logs/* folders" -ForegroundColor Cyan
} else {
    Write-Host "  No additional .log files found" -ForegroundColor Green
}

# Summary
Write-Host "`n=== Migration Complete ===" -ForegroundColor Cyan
Write-Host "`nNext steps:" -ForegroundColor Yellow
Write-Host "  1. Restart your application" -ForegroundColor White
Write-Host "  2. Verify logs are being created in Logs/* folders" -ForegroundColor White
Write-Host "  3. Check log files: Get-ChildItem 'Logs\*\*.log' -Recurse" -ForegroundColor White

# Display current log structure
Write-Host "`nCurrent log structure:" -ForegroundColor Cyan
Get-ChildItem -Path "Logs" -Recurse | Where-Object { $_.PSIsContainer -or $_.Extension -eq ".log" } | ForEach-Object {
    if ($_.PSIsContainer) {
        Write-Host "  📁 $($_.FullName.Replace((Get-Location).Path + '\', ''))" -ForegroundColor Cyan
    } else {
        $size = if ($_.Length -gt 1MB) { "{0:N2} MB" -f ($_.Length / 1MB) } else { "{0:N2} KB" -f ($_.Length / 1KB) }
        Write-Host "    📄 $($_.Name) ($size)" -ForegroundColor Gray
    }
}

Write-Host "`n✓ Migration script complete!" -ForegroundColor Green
