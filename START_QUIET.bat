@echo off
title Video Analytics Integration - Starting...
color 0B

echo ========================================
echo VIDEO ANALYTICS INTEGRATION
echo ========================================
echo.
echo Starting all services silently...
echo.

:: Create logs directory if it doesn't exist
if not exist "Logs\startup" mkdir "Logs\startup"

:: Start MediaMTX RTSP Server (hidden)
echo [1/3] Starting MediaMTX RTSP Server (Port 8554)...
start /MIN "" cmd /c "cd /d "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live\app\services\bin\RTSP Helpers" && mediamtx.exe > "..\..\..\..\..\Logs\startup\mediamtx.log" 2>&1"
timeout /t 2 /nobreak >nul

:: Start Express Server (hidden)
echo [2/3] Starting Express Server (Port 3051)...
start /MIN "" cmd /c "cd /d H:\Coding_Projects\video-analytics-system && node server.js > "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live\Logs\startup\express.log" 2>&1"
timeout /t 2 /nobreak >nul

:: Start FastAPI Server (hidden)
echo [3/3] Starting FastAPI Server (Port 8090)...
start /MIN "" cmd /c "cd /d "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live" && venv\Scripts\python.exe run_app.py > "Logs\startup\fastapi.log" 2>&1"
timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo All servers started!
echo ========================================
echo.
echo MediaMTX Server: rtsp://localhost:8554
echo Express Server:  http://localhost:3051
echo FastAPI Server:  http://localhost:8090
echo.
echo Access Video Analytics at:
echo http://localhost:8090/video-analytics
echo.
echo NOTE: Servers are running in the background.
echo Logs are saved to: Logs\startup\
echo.
echo To stop servers, use STOP_ALL.bat
echo or close them from Task Manager
echo.
echo This window will close in 5 seconds...
timeout /t 5 /nobreak >nul
exit
