# Test save functionality
$testPort = 9999
$bankingConfig = Invoke-RestMethod -Uri 'http://localhost:8090/api/verticals/banking' -Method Get
$config = $bankingConfig.config

# Update the port
$config.target_port = $testPort
if ($config.transaction_control -and $config.transaction_control.destination) {
    $config.transaction_control.destination.port = $testPort
}

# Save it
$body = $config | ConvertTo-Json -Depth 20
Invoke-RestMethod -Uri 'http://localhost:8090/api/verticals/banking' -Method PUT -Body $body -ContentType 'application/json' | Out-Null

# Wait a moment
Start-Sleep -Seconds 1

# Reload and check
$reloaded = Invoke-RestMethod -Uri 'http://localhost:8090/api/verticals/banking' -Method Get
Write-Host 'Root level target_port:' $reloaded.config.target_port
Write-Host 'Transaction control port:' $reloaded.config.transaction_control.destination.port

if ($reloaded.config.target_port -eq $testPort -and $reloaded.config.transaction_control.destination.port -eq $testPort) {
    Write-Host 'SUCCESS: Both ports updated to' $testPort -ForegroundColor Green
} else {
    Write-Host 'FAILED: Ports did not update correctly' -ForegroundColor Red
}
