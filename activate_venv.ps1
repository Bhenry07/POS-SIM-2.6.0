# Quick Virtual Environment Activation Script
# Simply run this to activate the venv for manual work

$venvPath = "$PSScriptRoot\venv"

if (Test-Path "$venvPath\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment..."
    & "$venvPath\Scripts\Activate.ps1"
    Write-Host "Virtual environment activated"
    Write-Host "Python location: $(Get-Command python | Select-Object -ExpandProperty Source)"
    Write-Host ""
    Write-Host "You can now run:"
    Write-Host "  python run_app.py              # Start the app manually"
    Write-Host "  pip install <package>          # Install packages"
    Write-Host "  pip list                       # Show installed packages"
    Write-Host "  deactivate                     # Exit virtual environment"
} else {
    Write-Host "Virtual environment not found at: $venvPath"
    Write-Host "Run .\setup_venv.ps1 to create it first."
}