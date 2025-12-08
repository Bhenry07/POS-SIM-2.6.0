@echo off
title Video Analytics Integration - Startup Script
color 0B

echo ========================================
echo VIDEO ANALYTICS INTEGRATION
echo ========================================
echo.
echo Starting all 3 services...
echo.

:: Start MediaMTX RTSP Server
echo [1/3] Starting MediaMTX RTSP Server (Port 8554)...
start "MediaMTX - RTSP Server" cmd /k "cd /d "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live\app\services\bin\RTSP Helpers" && mediamtx.exe"
timeout /t 3 /nobreak >nul

:: Start Express Server
echo [2/3] Starting Express Server (Port 3051)...
start "Video Analytics - Express Server" cmd /k "cd /d H:\Coding_Projects\video-analytics-system && node server.js"
timeout /t 3 /nobreak >nul

:: Start FastAPI Server (using venv python)
echo [3/3] Starting FastAPI Server (Port 8090)...
start "POS-Sim-UI - FastAPI Server" cmd /k "cd /d "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live" && venv\Scripts\python.exe run_app.py"
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo All servers are starting!
echo ========================================
echo.
echo MediaMTX Server: rtsp://localhost:8554
echo Express Server:  http://localhost:3051
echo FastAPI Server:  http://localhost:8090
echo.
echo Access Video Analytics at:
echo http://localhost:8090/video-analytics
echo.
echo NOTE: All servers are running in separate windows.
echo Close each window to stop that service.
echo.
pause
