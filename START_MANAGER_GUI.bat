@echo off
REM =============================================================================
REM POS-Sim-UI System Manager GUI Launcher
REM Unified control center for managing all services
REM =============================================================================

echo ========================================
echo POS-Sim-UI System Manager
echo ========================================
echo.
echo Starting graphical control center...
echo.

REM Check if virtual environment exists
if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please run setup first.
    pause
    exit /b 1
)

REM Start the GUI
.venv\Scripts\python.exe system_manager_gui.py

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start System Manager
    echo Check that PyQt5 and dependencies are installed
    pause
)
