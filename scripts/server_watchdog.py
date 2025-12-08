"""
Emergency Server Freeze Detection and Auto-Restart Script

This script monitors the POS-Sim-UI server for freeze conditions and automatically
restarts it if unresponsive. Deploy this as a separate process from the main server.

Usage:
    python scripts/server_watchdog.py

Configuration:
    - CHECK_INTERVAL: How often to check server health (seconds)
    - TIMEOUT: How long to wait for server response (seconds)
    - MAX_FAILURES: How many consecutive failures before restart
    - SERVER_URL: URL to check for heartbeat
    - RESTART_COMMAND: Command to restart the server

Author: System Analysis
Date: December 5, 2025
Issue: SERVER_FREEZE_MIDNIGHT_2025-12-05
"""

import time
import subprocess
import requests
import psutil
import sys
import os
from datetime import datetime
from pathlib import Path

# Configuration
CHECK_INTERVAL = 60  # Check every 60 seconds
TIMEOUT = 10  # Wait up to 10 seconds for response
MAX_FAILURES = 3  # Restart after 3 consecutive failures
SERVER_URL = "http://localhost:8090/api/health/heartbeat"
SERVER_PORT = 8090

# Paths
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
LOG_FILE = PROJECT_ROOT / "Logs" / "watchdog.log"
ALERT_FILE = PROJECT_ROOT / "server_freeze_detected.flag"
VENV_PYTHON = PROJECT_ROOT / "venv" / "Scripts" / "python.exe"

# Ensure log directory exists
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

def log(message: str, level: str = "INFO"):
    """Write log message to file and console"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[{timestamp}] [{level}] {message}"
    
    # Write to file
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_message + "\n")
    except Exception as e:
        print(f"Failed to write to log file: {e}")
    
    # Print to console
    print(log_message)

def check_server_health() -> bool:
    """Check if server is responding to HTTP requests"""
    try:
        response = requests.get(SERVER_URL, timeout=TIMEOUT)
        
        # Accept 200 OK or 401 Unauthorized (means server is alive but needs auth)
        if response.status_code in [200, 401]:
            return True
        else:
            log(f"Server returned unexpected status code: {response.status_code}", "WARNING")
            return False
            
    except requests.exceptions.Timeout:
        log("Server timeout - no response within timeout period", "WARNING")
        return False
    except requests.exceptions.ConnectionError:
        log("Server connection error - port may be closed", "WARNING")
        return False
    except Exception as e:
        log(f"Unexpected error checking server health: {e}", "ERROR")
        return False

def find_server_process():
    """Find the running server process"""
    try:
        for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'create_time']):
            try:
                cmdline = proc.info['cmdline']
                if cmdline and 'uvicorn' in ' '.join(cmdline):
                    return proc
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return None
    except Exception as e:
        log(f"Error finding server process: {e}", "ERROR")
        return None

def kill_server_process():
    """Force kill the frozen server process"""
    log("Attempting to kill frozen server process...", "WARNING")
    
    proc = find_server_process()
    if proc:
        try:
            log(f"Found server process (PID: {proc.pid})", "INFO")
            log(f"Process uptime: {time.time() - proc.create_time():.0f} seconds", "INFO")
            
            # Try graceful termination first
            proc.terminate()
            
            # Wait up to 10 seconds for graceful shutdown
            try:
                proc.wait(timeout=10)
                log("Server process terminated gracefully", "INFO")
            except psutil.TimeoutExpired:
                # Force kill if it doesn't terminate
                log("Graceful termination failed, force killing...", "WARNING")
                proc.kill()
                proc.wait(timeout=5)
                log("Server process force killed", "INFO")
            
            return True
        except Exception as e:
            log(f"Failed to kill process: {e}", "ERROR")
            return False
    else:
        log("No server process found to kill", "WARNING")
        return True  # Not an error if already dead

def restart_server():
    """Restart the server"""
    log("="*60, "INFO")
    log("RESTARTING SERVER DUE TO FREEZE DETECTION", "WARNING")
    log("="*60, "INFO")
    
    # Create alert flag file
    try:
        with open(ALERT_FILE, 'w') as f:
            f.write(f"Server freeze detected and restart initiated at {datetime.now().isoformat()}\n")
        log(f"Alert flag created: {ALERT_FILE}", "INFO")
    except Exception as e:
        log(f"Failed to create alert flag: {e}", "ERROR")
    
    # Kill frozen process
    if not kill_server_process():
        log("Failed to kill frozen process, aborting restart", "ERROR")
        return False
    
    # Wait a moment for port to be released
    time.sleep(5)
    
    # Start new server process
    try:
        # Change to project directory
        os.chdir(PROJECT_ROOT)
        
        # Build restart command
        cmd = [
            str(VENV_PYTHON),
            "-m", "uvicorn",
            "app.main:app",
            "--host", "0.0.0.0",
            "--port", str(SERVER_PORT),
            "--reload"
        ]
        
        log(f"Starting server with command: {' '.join(cmd)}", "INFO")
        
        # Start process in background
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=PROJECT_ROOT,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == 'win32' else 0
        )
        
        log(f"Server restarted successfully (PID: {process.pid})", "INFO")
        
        # Wait a bit for server to start
        time.sleep(10)
        
        # Verify server is responding
        if check_server_health():
            log("✅ Server restart successful and responding to requests", "INFO")
            return True
        else:
            log("⚠️ Server restarted but not yet responding (may need more time)", "WARNING")
            return True
            
    except Exception as e:
        log(f"❌ Failed to restart server: {e}", "ERROR")
        return False

def main():
    """Main monitoring loop"""
    log("="*60, "INFO")
    log("POS-Sim-UI Server Watchdog Started", "INFO")
    log(f"Check interval: {CHECK_INTERVAL} seconds", "INFO")
    log(f"Timeout: {TIMEOUT} seconds", "INFO")
    log(f"Max failures before restart: {MAX_FAILURES}", "INFO")
    log(f"Server URL: {SERVER_URL}", "INFO")
    log("="*60, "INFO")
    
    consecutive_failures = 0
    last_success_time = time.time()
    
    while True:
        try:
            # Check server health
            is_healthy = check_server_health()
            
            if is_healthy:
                if consecutive_failures > 0:
                    log(f"Server recovered after {consecutive_failures} failures", "INFO")
                consecutive_failures = 0
                last_success_time = time.time()
                log("Server health check: OK", "INFO")
            else:
                consecutive_failures += 1
                downtime = time.time() - last_success_time
                log(f"Server health check: FAILED (consecutive failures: {consecutive_failures}/{MAX_FAILURES}, downtime: {downtime:.0f}s)", "ERROR")
                
                # Check if we should restart
                if consecutive_failures >= MAX_FAILURES:
                    log(f"⚠️ FREEZE DETECTED: Server failed {consecutive_failures} consecutive health checks", "ERROR")
                    
                    # Attempt restart
                    if restart_server():
                        consecutive_failures = 0
                        last_success_time = time.time()
                        log("Server restart completed", "INFO")
                    else:
                        log("Server restart failed - will retry on next check", "ERROR")
            
            # Wait before next check
            time.sleep(CHECK_INTERVAL)
            
        except KeyboardInterrupt:
            log("Watchdog stopped by user (Ctrl+C)", "INFO")
            break
        except Exception as e:
            log(f"Unexpected error in watchdog loop: {e}", "ERROR")
            time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"Fatal error in watchdog: {e}", "ERROR")
        sys.exit(1)
