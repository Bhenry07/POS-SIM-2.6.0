@echo off
echo Installing PyInstaller...
pip install pyinstaller

echo Building executable...
pyinstaller POS-Sim-UI.spec --clean

echo Creating start script...
(
    echo @echo off
    echo echo Starting POS-Sim-UI...
    echo cd /d "%%~dp0"
    echo start "" "POS-Sim-UI.exe"
) > "dist\POS-Sim-UI\Start POS-Sim-UI.bat"

echo.
echo Build complete! The executable is in dist/POS-Sim-UI/
echo To run the application:
echo 1. Copy the entire POS-Sim-UI folder from the dist directory
echo 2. Run "Start POS-Sim-UI.bat"
echo.
pause