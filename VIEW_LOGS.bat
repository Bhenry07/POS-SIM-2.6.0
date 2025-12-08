@echo off
title Server Logs Viewer
color 0A

:menu
cls
echo ========================================
echo SERVER LOGS VIEWER
echo ========================================
echo.
echo Select which log to view:
echo.
echo [1] MediaMTX RTSP Server
echo [2] Express/Node.js Server
echo [3] FastAPI/Python Server
echo [4] View all logs at once
echo [5] Open logs folder
echo [Q] Quit
echo.
set /p choice="Enter your choice: "

if /i "%choice%"=="1" goto mediamtx
if /i "%choice%"=="2" goto express
if /i "%choice%"=="3" goto fastapi
if /i "%choice%"=="4" goto all
if /i "%choice%"=="5" goto folder
if /i "%choice%"=="Q" goto end
goto menu

:mediamtx
cls
echo ========================================
echo MEDIAMTX SERVER LOG
echo ========================================
echo.
if exist "Logs\startup\mediamtx.log" (
    type "Logs\startup\mediamtx.log"
) else (
    echo No log file found.
)
echo.
pause
goto menu

:express
cls
echo ========================================
echo EXPRESS SERVER LOG
echo ========================================
echo.
if exist "Logs\startup\express.log" (
    type "Logs\startup\express.log"
) else (
    echo No log file found.
)
echo.
pause
goto menu

:fastapi
cls
echo ========================================
echo FASTAPI SERVER LOG
echo ========================================
echo.
if exist "Logs\startup\fastapi.log" (
    type "Logs\startup\fastapi.log"
) else (
    echo No log file found.
)
echo.
pause
goto menu

:all
cls
echo ========================================
echo ALL SERVER LOGS
echo ========================================
echo.
echo === MEDIAMTX ===
if exist "Logs\startup\mediamtx.log" (type "Logs\startup\mediamtx.log") else (echo No log found.)
echo.
echo === EXPRESS ===
if exist "Logs\startup\express.log" (type "Logs\startup\express.log") else (echo No log found.)
echo.
echo === FASTAPI ===
if exist "Logs\startup\fastapi.log" (type "Logs\startup\fastapi.log") else (echo No log found.)
echo.
pause
goto menu

:folder
explorer "Logs\startup"
goto menu

:end
exit
