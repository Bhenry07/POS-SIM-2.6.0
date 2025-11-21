@echo off
echo Installing PyInstaller if needed...
pip install pyinstaller

echo Building POS-Trigger-Monitor.exe using spec file...
pyinstaller --noconfirm --clean pos_app.spec

echo Build complete! Executable is at: dist\POS-Trigger-Monitor.exe
pause