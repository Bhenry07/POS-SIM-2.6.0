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
    
    # Default catalog.json
    catalog_path = base / 'data' / 'catalog.json'
    if not catalog_path.exists():
        default_catalog = '''[
  {"sku":"SKU-1001","name":"Milk","price":3.99,"description":"1 Gallon","category":"Grocery"},
  {"sku":"SKU-1002","name":"Bread","price":2.49,"description":"Whole Wheat","category":"Grocery"},
  {"sku":"SKU-1003","name":"Eggs","price":4.29,"description":"Dozen","category":"Grocery"},
  {"sku":"SKU-1004","name":"Apples","price":0.79,"description":"Per unit","category":"Grocery"},
  {"sku":"SKU-1005","name":"Candy","price":1.49,"description":"Chocolate bar","category":"Snacks"},
  {"sku":"SKU-1006","name":"Outerwear","price":10.21,"description":"Light jacket","category":"Apparel"},
  {"sku":"SKU-1007","name":"Cappuccino","price":4.75,"description":"12oz hot","category":"Drinks"},
  {"sku":"SKU-1008","name":"Phone Case","price":14.99,"description":"Universal","category":"Electronics"},
  {"sku":"SKU-1009","name":"USB-C Cable","price":9.99,"description":"1m braided","category":"Electronics"},
  {"sku":"SKU-1010","name":"Wireless Mouse","price":24.99,"description":"Ergonomic","category":"Electronics"}
]'''
        catalog_path.write_text(default_catalog)
    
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
    
    base_dir = os.getcwd()
    # Add the current directory to Python path
    if getattr(sys, 'frozen', False):
        sys.path.insert(0, base_dir)
        # Set environment variable for static/template paths
        os.environ['APP_BASE_PATH'] = os.path.join(sys._MEIPASS)
    else:
        os.environ['APP_BASE_PATH'] = base_dir
    
    # Setup workspace
    ensure_directories()
    ensure_config_files()
    
    # Start RTSP server
    start_mediamtx()
    
    # Start FastAPI server using uvicorn
    import uvicorn
    import app.main
    
    # Use a separate thread for the server
    import threading
    server_thread = threading.Thread(
        target=uvicorn.run,
        args=(app.main.app,),
        kwargs={
            "host": "0.0.0.0",
            "port": 8000,
            "reload": False,
            "log_level": "info"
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