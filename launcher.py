import os
import sys
import webbrowser
import time
import subprocess
from pathlib import Path

def get_base_dir():
    """Get the base directory for the application"""
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        return Path(sys._MEIPASS)
    else:
        # Running as script
        return Path(__file__).parent

def ensure_directories():
    """Ensure required directories exist"""
    base = Path(os.getcwd())
    dirs = [
        base / 'data' / 'outbox',
        base / 'data' / 'outgoing',
        base / 'data' / 'automation',
        base / 'videos',
    ]
    for dir in dirs:
        dir.mkdir(parents=True, exist_ok=True)

def ensure_config_files():
    """Ensure config files exist with defaults"""
    base = Path(os.getcwd())
    
    # Default config.json
    config_path = base / 'data' / 'config.json'
    if not config_path.exists():
        default_config = '''{
    "target_host": "127.0.0.1",
    "target_port": 1003,
    "protocol": "TCP",
    "message_format": "TEXT",
    "rate_tps": 5,
    "line_timestamp": "EPOCH",
    "history_retention": 5000,
    "site_id": "1",
    "terminal_id": "POS1",
    "operator": "101",
    "operator_name": "Operator",
    "profile_name": "",
    "target_proto": "TCP",
    "translator_compat": false,
    "terminals": []
}'''
        config_path.write_text(default_config)
    
    # Empty automation files
    schedules_path = base / 'data' / 'automation' / 'schedules.json'
    if not schedules_path.exists():
        schedules_path.write_text('[]')
    
    tasks_path = base / 'data' / 'automation' / 'tasks.json'
    if not tasks_path.exists():
        tasks_path.write_text('[]')

def start_mediamtx():
    """Start the MediaMTX RTSP server"""
    base_dir = get_base_dir()
    rtsp_path = base_dir / 'app' / 'services' / 'bin' / 'RTSP Helpers' / 'mediamtx.exe'
    if rtsp_path.exists():
        subprocess.Popen([str(rtsp_path)], 
                        creationflags=subprocess.CREATE_NO_WINDOW)

def main():
    print("Starting POS-Sim-UI...")
    
    # Setup workspace
    ensure_directories()
    ensure_config_files()
    
    # Start RTSP server
    start_mediamtx()
    
    # Start FastAPI server using uvicorn
    import uvicorn
    
    # Use a separate thread for the server
    import threading
    server_thread = threading.Thread(
        target=uvicorn.run,
        args=("app.main:app",),
        kwargs={
            "host": "0.0.0.0",
            "port": 8000,
            "reload": False
        },
        daemon=True
    )
    server_thread.start()
    
    # Wait a moment for server to start
    time.sleep(2)
    
    # Open web browser
    webbrowser.open('http://localhost:8000')
    
    # Keep main thread running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down...")
        sys.exit(0)

if __name__ == '__main__':
    main()