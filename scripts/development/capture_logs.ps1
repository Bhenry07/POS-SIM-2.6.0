# Run the server and capture output
$logFile = "ffmpeg_debug.log"
Write-Host "Server output will be captured to: $logFile"
Write-Host "Press Ctrl+C to stop the server"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload 2>&1 | Tee-Object -FilePath $logFile
