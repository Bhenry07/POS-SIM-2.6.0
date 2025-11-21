Write-Host "Installing PyInstaller if needed..." -ForegroundColor Green
pip install pyinstaller

Write-Host "Building POS-Trigger-Monitor.exe using spec file..." -ForegroundColor Green
pyinstaller --noconfirm --clean pos_app.spec

Write-Host "Build complete! Executable is at: dist\POS-Trigger-Monitor.exe" -ForegroundColor Green
Read-Host "Press Enter to continue..."