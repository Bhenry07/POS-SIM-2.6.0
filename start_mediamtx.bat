@echo off
title POS-Sim-UI - MediaMTX RTSP Server
echo Starting MediaMTX RTSP Server...
cd /d "%~dp0POS-Trigger-Monitor-Production"
MediaMTX.exe
echo.
echo MediaMTX has stopped. Press any key to close...
pause>nul