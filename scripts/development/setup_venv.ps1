# Setup Virtual Environment for POS-Sim-UI
# This script creates a Python virtual environment and installs dependencies

param([switch]$Force)

Write-Host "POS-Sim-UI Virtual Environment Setup"
Write-Host "====================================="

$venvPath = "$PSScriptRoot\venv"

# Check if virtual environment already exists
if (Test-Path $venvPath) {
    if ($Force) {
        Write-Host "Removing existing virtual environment..."
        Remove-Item -Recurse -Force $venvPath
    } else {
        Write-Host "Virtual environment already exists at: $venvPath"
        Write-Host "Use -Force parameter to recreate it."
        $continue = Read-Host "Continue with existing venv? (y/n)"
        if ($continue -ne 'y') {
            exit 0
        }
    }
}

# Create virtual environment if it doesn't exist
if (-not (Test-Path $venvPath)) {
    Write-Host "Creating virtual environment..."
    python -m venv venv
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Error: Failed to create virtual environment."
        Write-Host "Make sure Python 3.7+ is installed and available in PATH."
        Write-Host "You can check with: python --version"
        pause
        exit 1
    }
    Write-Host "Virtual environment created successfully"
}

# Activate virtual environment
Write-Host "Activating virtual environment..."
$activateScript = "$venvPath\Scripts\Activate.ps1"
if (Test-Path $activateScript) {
    & $activateScript
    Write-Host "Virtual environment activated"
} else {
    Write-Host "Error: Activation script not found at $activateScript"
    exit 1
}

# Upgrade pip
Write-Host "Upgrading pip..."
python -m pip install --upgrade pip

# Install requirements if requirements.txt exists
if (Test-Path "$PSScriptRoot\requirements.txt") {
    Write-Host "Installing dependencies from requirements.txt..."
    pip install -r requirements.txt
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Dependencies installed successfully"
    } else {
        Write-Host "Some dependencies may have failed to install"
        Write-Host "You may need to install them manually:"
        Write-Host "pip install fastapi uvicorn pydantic python-multipart jinja2"
    }
} else {
    Write-Host "No requirements.txt found. Installing basic dependencies..."
    pip install fastapi uvicorn pydantic python-multipart jinja2 apscheduler
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Basic dependencies installed"
    } else {
        Write-Host "Failed to install some dependencies"
    }
}

# Verify installation
Write-Host ""
Write-Host "Verifying installation..."
python -c "import fastapi, uvicorn, pydantic; print('Core dependencies verified')"

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "Virtual environment setup complete!"
    Write-Host ""
    Write-Host "To activate the virtual environment manually:"
    Write-Host "  .\venv\Scripts\Activate.ps1"
    Write-Host ""
    Write-Host "To start the application:"
    Write-Host "  .\start_all.ps1"
} else {
    Write-Host "Setup completed with warnings. Some packages may need manual installation."
}

Write-Host ""
Write-Host "Press any key to continue..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")