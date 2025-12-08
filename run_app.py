import os
import sys
import time
import threading
import webbrowser
import signal
import argparse
from pathlib import Path

def get_base_dir():
    """Get the base directory for the application"""
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        return Path(os.getcwd())
    else:
        # Running as script
        return Path(__file__).parent

def get_app_base_path():
    """Get the app base path for templates/static"""
    if getattr(sys, 'frozen', False):
        # Running as compiled executable - use the temp directory created by PyInstaller
        return sys._MEIPASS
    else:
        # Running as script
        return str(Path(__file__).parent)

def ensure_directories():
    """Ensure required directories exist next to executable"""
    base = get_base_dir()
    dirs = [
        base / 'data' / 'outbox',
        base / 'data' / 'automation',
        base / 'videos',
    ]
    for dir_path in dirs:
        dir_path.mkdir(parents=True, exist_ok=True)

def ensure_config_files():
    """Ensure config files exist with defaults"""
    base = get_base_dir()
    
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
        config_path.write_text(default_config, encoding='utf-8')
    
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
        catalog_path.write_text(default_catalog, encoding='utf-8')
    
    # Empty automation files
    schedules_path = base / 'data' / 'automation' / 'schedules.json'
    if not schedules_path.exists():
        schedules_path.write_text('[]', encoding='utf-8')
    
    tasks_path = base / 'data' / 'automation' / 'tasks.json'
    if not tasks_path.exists():
        tasks_path.write_text('[]', encoding='utf-8')

# Global variable to track the server
server = None
server_thread = None

def signal_handler(signum, frame):
    """Handle Ctrl+C gracefully"""
    print("\nShutting down server...")
    global server
    if server:
        server.shutdown()
    sys.exit(0)

def start_server():
    """Start the FastAPI server with production-ready settings"""
    global server
    import uvicorn
    
    # Get port and host from environment
    port = int(os.environ.get('PORT', '8090'))
    host = os.environ.get('HOST', '127.0.0.1')
    
    try:
        server = uvicorn.Server(uvicorn.Config(
            "app.main:app",
            host=host,
            port=port,
            log_level="info",
            reload=False,
            # Connection management settings
            timeout_keep_alive=30,  # Close idle connections after 30 seconds
            timeout_graceful_shutdown=10,  # Wait 10s for graceful shutdown
            limit_concurrency=100,  # Limit concurrent connections to prevent exhaustion
            limit_max_requests=10000,  # Restart worker after 10k requests to prevent memory leaks
            backlog=2048,  # Socket backlog size
            # HTTP settings
            h11_max_incomplete_event_size=16384,  # Limit incomplete event size
        ))
        server.run()
    except Exception as e:
        print(f"Server error: {e}")

def wait_for_server(host, port, timeout=30):
    """Wait for the server to be ready"""
    import socket
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((host, port))
            sock.close()
            if result == 0:
                return True
        except:
            pass
        time.sleep(0.5)
    return False

def main():
    print("Starting POS Trigger & Monitor...")
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='POS Trigger & Monitor')
    parser.add_argument('--port', type=int, default=8090, help='Port to run the server on (default: 8090)')
    parser.add_argument('--host', type=str, default='127.0.0.1', help='Host to bind the server to (default: 127.0.0.1)')
    args = parser.parse_args()
    
    # Set up signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Set up paths for frozen mode
    if getattr(sys, 'frozen', False):
        # Add the current working directory to Python path
        sys.path.insert(0, os.getcwd())
        
    # Set environment variable for app base path
    os.environ['APP_BASE_PATH'] = get_app_base_path()
    
    # Setup workspace
    ensure_directories()
    ensure_config_files()
    
    # Use command line arguments or environment variable
    port = args.port if args.port != 8090 else int(os.environ.get('PORT', '8090'))
    host = args.host
    url = f"http://{host}:{port}"
    
    print(f"Starting server on {url}...")
    
    # Set the port in environment for the server function
    os.environ['PORT'] = str(port)
    os.environ['HOST'] = host
    
    # Start the server in a separate thread
    global server_thread
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    
    # Wait for server to be ready
    print("Waiting for server to start...")
    if wait_for_server(host, port):
        print(f"Server is ready! Opening browser to {url}")
        time.sleep(1)  # Brief pause before opening browser
        webbrowser.open(url)
    else:
        print("Warning: Server may not have started properly")
        webbrowser.open(url)  # Try anyway
    
    print("Server is running. Press Ctrl+C to stop.")
    
    # Keep main thread running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        signal_handler(signal.SIGINT, None)

if __name__ == '__main__':
    main()