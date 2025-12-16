@echo off
REM =============================================================================
REM POS-Sim-UI Server + Watchdog Launcher
REM This script starts the web server AND the watchdog monitor for 24/7 operation
REM =============================================================================

echo ====================================
echo Starting POS-Sim-UI with Watchdog
echo ====================================
echo.

REM Start the web server in a new window
echo [1/2] Starting Web Server...
start "POS-Sim-UI Web Server" /MIN cmd /c "cd /d "%~dp0" && .venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8090"

REM Wait for server to initialize
echo Waiting for server to start...
timeout /t 10 /nobreak >nul

REM Start the watchdog monitor in a new window
echo [2/2] Starting Watchdog Monitor...
start "POS-Sim-UI Watchdog" /MIN cmd /c "cd /d "%~dp0" && .venv\Scripts\python.exe scripts\server_watchdog.py"

echo.
echo ====================================
echo Services Started Successfully!
echo ====================================
echo.
echo Web Server: http://localhost:8090
echo.
echo The watchdog monitor is now protecting against midnight freezes.
echo Both windows are minimized - check taskbar for:
echo   - "POS-Sim-UI Web Server"
echo   - "POS-Sim-UI Watchdog"
echo.
echo Press any key to exit (servers will keep running)...
pause >nul
