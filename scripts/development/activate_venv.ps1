# Quick Virtual Environment Activation Script
# Simply run this to activate the venv for manual work

# Auto-detect virtual environment
$venvPath = $null
$venvNames = @('venv', '.venv', 'env', '.env', 'virtualenv')

foreach ($name in $venvNames) {
    $testPath = Join-Path $PSScriptRoot "$name\Scripts\Activate.ps1"
    if (Test-Path $testPath) {
        $venvPath = Join-Path $PSScriptRoot $name
        Write-Host "Found virtual environment: $name" -ForegroundColor Green
        break
    }
}

if ($venvPath -and (Test-Path "$venvPath\Scripts\Activate.ps1")) {
    Write-Host "Activating virtual environment..."
    & "$venvPath\Scripts\Activate.ps1"
    Write-Host "Virtual environment activated" -ForegroundColor Green
    Write-Host "Python location: $(Get-Command python | Select-Object -ExpandProperty Source)"
    Write-Host ""
    Write-Host "You can now run:"
    Write-Host "  python run_app.py              # Start the app manually"
    Write-Host "  pip install <package>          # Install packages"
    Write-Host "  pip list                       # Show installed packages"
    Write-Host "  deactivate                     # Exit virtual environment"
} else {
    Write-Host "Virtual environment not found in common locations (venv, .venv, env, .env, virtualenv)" -ForegroundColor Red
    Write-Host "Run .\setup.ps1 or .\setup_venv.ps1 to create it first."
}