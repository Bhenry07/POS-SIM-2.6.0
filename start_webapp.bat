@echo off
title POS-Sim-UI - Web Application
echo Starting POS-Sim-UI Web Application...
cd /d "%~dp0"
call "%~dp0venv\Scripts\activate.bat"
python run_app.py
echo.
echo Web application has stopped. Press any key to close...
pause>nul