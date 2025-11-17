@echo off
REM =========================================================================
REM Video Analytics to POS Metadata Converter - Quick Install Script
REM =========================================================================
REM This script converts video analytics JSON to POS metadata format
REM and automatically installs it in the correct directories.
REM
REM Usage: 
REM   convert_and_install.bat <analytics_json> <video_file> <vertical>
REM
REM Example:
REM   convert_and_install.bat atm_lobby.json atm_lobby.mp4 banking
REM =========================================================================

setlocal enabledelayedexpansion

REM Check arguments
if "%~1"=="" (
    echo.
    echo ❌ Error: Missing arguments
    echo.
    echo Usage: convert_and_install.bat ^<analytics_json^> ^<video_file^> ^<vertical^>
    echo.
    echo Example:
    echo   convert_and_install.bat atm_lobby.json atm_lobby.mp4 banking
    echo.
    echo Verticals: banking, retail, qsr
    echo.
    exit /b 1
)

if "%~2"=="" (
    echo.
    echo ❌ Error: Video filename required
    echo.
    exit /b 1
)

set ANALYTICS_JSON=%~1
set VIDEO_FILE=%~2
set VERTICAL=%~3

REM Default to retail if vertical not specified
if "%VERTICAL%"=="" set VERTICAL=retail

echo.
echo ═══════════════════════════════════════════════════════════
echo  Video Analytics → POS Integration
echo ═══════════════════════════════════════════════════════════
echo.
echo  Analytics JSON: %ANALYTICS_JSON%
echo  Video File:     %VIDEO_FILE%
echo  Vertical:       %VERTICAL%
echo.
echo ═══════════════════════════════════════════════════════════
echo.

REM Check if analytics JSON exists
if not exist "%ANALYTICS_JSON%" (
    echo ❌ Error: Analytics JSON file not found: %ANALYTICS_JSON%
    exit /b 1
)

REM Step 1: Convert analytics JSON to metadata
echo [Step 1/3] Converting analytics data to POS metadata...
echo.

python convert_analytics_to_metadata.py "%ANALYTICS_JSON%" "%VIDEO_FILE%" %VERTICAL%

if errorlevel 1 (
    echo.
    echo ❌ Conversion failed!
    exit /b 1
)

echo.
echo ✅ Conversion successful!
echo.

REM Determine file names
for %%F in ("%ANALYTICS_JSON%") do set BASENAME=%%~nF
for %%F in ("%VIDEO_FILE%") do set VIDEO_BASENAME=%%~nF
set METADATA_FILE=%BASENAME%.metadata.json

REM Check if metadata file was created
if not exist "%METADATA_FILE%" (
    echo ❌ Error: Metadata file was not created: %METADATA_FILE%
    exit /b 1
)

REM Step 2: Install metadata file
echo [Step 2/3] Installing metadata file...
echo.

set METADATA_DIR=data\verticals\%VERTICAL%\video_metadata
set DEST_METADATA=%METADATA_DIR%\%VIDEO_BASENAME%.json

REM Create directory if it doesn't exist
if not exist "%METADATA_DIR%" (
    echo Creating directory: %METADATA_DIR%
    mkdir "%METADATA_DIR%"
)

REM Copy metadata file
echo Copying metadata to: %DEST_METADATA%
copy /Y "%METADATA_FILE%" "%DEST_METADATA%" >nul

if errorlevel 1 (
    echo ❌ Failed to copy metadata file
    exit /b 1
)

echo ✅ Metadata installed successfully!
echo.

REM Step 3: Copy video file (if not already there)
echo [Step 3/3] Checking video file...
echo.

set VIDEO_DIR=videos
set DEST_VIDEO=%VIDEO_DIR%\%VIDEO_FILE%

if exist "%DEST_VIDEO%" (
    echo ℹ️  Video already exists in videos directory
) else (
    if exist "%VIDEO_FILE%" (
        echo Copying video to: %DEST_VIDEO%
        copy /Y "%VIDEO_FILE%" "%DEST_VIDEO%" >nul
        
        if errorlevel 1 (
            echo ⚠️  Warning: Failed to copy video file
            echo    You may need to copy it manually to: %DEST_VIDEO%
        ) else (
            echo ✅ Video copied successfully!
        )
    ) else (
        echo ⚠️  Warning: Source video not found in current directory
        echo    Please copy %VIDEO_FILE% to: %DEST_VIDEO%
    )
)

echo.
echo ═══════════════════════════════════════════════════════════
echo  ✨ Installation Complete!
echo ═══════════════════════════════════════════════════════════
echo.
echo Files installed:
echo   📄 Metadata: %DEST_METADATA%
echo   🎬 Video:    %DEST_VIDEO%
echo.
echo ═══════════════════════════════════════════════════════════
echo  📋 Next Steps
echo ═══════════════════════════════════════════════════════════
echo.
echo 1. Start POS Simulator:
echo    python run_app.py
echo.
echo 2. Open web interface:
echo    http://localhost:8000
echo.
echo 3. Configure terminal:
echo    - Navigate to: Verticals → %VERTICAL%
echo    - Create/Edit Terminal
echo    - Set Video File: %VIDEO_FILE%
echo    - Set Video Sync Mode: cues
echo    - Save configuration
echo.
echo 4. Start RTSP stream for the terminal
echo.
echo 5. Watch transactions sync with people in video! 🎉
echo.
echo ═══════════════════════════════════════════════════════════
echo.

REM Optional: Clean up metadata file from current directory
choice /C YN /M "Delete temporary metadata file (%METADATA_FILE%) from current directory"
if errorlevel 2 goto :skip_cleanup
if errorlevel 1 (
    del "%METADATA_FILE%"
    echo ✅ Temporary file cleaned up
)
:skip_cleanup

echo.
echo Done! Press any key to exit...
pause >nul

endlocal
