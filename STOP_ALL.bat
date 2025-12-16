@echo off
title Stopping All Servers
color 0C

echo ========================================
echo STOPPING ALL SERVERS
echo ========================================
echo.

:: Stop FastAPI/Python processes
echo [1/3] Stopping FastAPI Server...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *run_app.py*" 2>nul
if %errorlevel%==0 (
    echo        FastAPI stopped successfully
) else (
    echo        No FastAPI process found
)

:: Stop Node.js/Express processes
echo [2/3] Stopping Express Server...
taskkill /F /IM node.exe 2>nul
if %errorlevel%==0 (
    echo        Express stopped successfully
) else (
    echo        No Express process found
)

:: Stop MediaMTX processes
echo [3/3] Stopping MediaMTX Server...
taskkill /F /IM mediamtx.exe 2>nul
if %errorlevel%==0 (
    echo        MediaMTX stopped successfully
) else (
    echo        No MediaMTX process found
)

echo.
echo ========================================
echo All servers stopped!
echo ========================================
echo.
timeout /t 3 /nobreak >nul
exit
