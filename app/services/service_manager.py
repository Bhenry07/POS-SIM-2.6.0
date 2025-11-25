"""
Service Manager - Manages external processes and internal services
Controls MediaMTX, Health Monitor, File Watchdog, and other services
"""

import os
import subprocess
import psutil
import asyncio
import time
from pathlib import Path
from typing import Dict, Optional, List, Any
from datetime import datetime
from enum import Enum

from app.utils.enhanced_logger import get_enhanced_logger
from app.utils.settings import get_base_dir

log = get_enhanced_logger("service_manager")


class ServiceStatus(str, Enum):
    RUNNING = "running"
    STOPPED = "stopped"
    STARTING = "starting"
    STOPPING = "stopping"
    ERROR = "error"
    UNKNOWN = "unknown"


class ServiceManager:
    """
    Manages all application services including:
    - MediaMTX RTSP Server (external process)
    - Health Monitor (internal async task)
    - File Watchdog (internal async task)
    """
    
    def __init__(self):
        self.base_dir = Path(get_base_dir())
        self.mediamtx_process: Optional[subprocess.Popen] = None
        self.mediamtx_pid: Optional[int] = None
        
        # Service status tracking
        self.services_status: Dict[str, Dict[str, Any]] = {
            "mediamtx": {
                "name": "MediaMTX RTSP Server",
                "status": ServiceStatus.STOPPED,
                "pid": None,
                "start_time": None,
                "port": 8554,
                "type": "external"
            },
            "health_monitor": {
                "name": "Health Monitor",
                "status": ServiceStatus.UNKNOWN,
                "pid": None,
                "start_time": None,
                "type": "internal"
            },
            "file_watchdog": {
                "name": "File Watchdog",
                "status": ServiceStatus.UNKNOWN,
                "pid": None,
                "start_time": None,
                "type": "internal"
            }
        }
    
    # ==================== MediaMTX Management ====================
    
    def _get_mediamtx_path(self) -> Optional[Path]:
        """Get the path to MediaMTX executable"""
        # Check multiple possible locations
        possible_paths = [
            self.base_dir / "mediamtx" / "mediamtx.exe",
            self.base_dir / "app" / "services" / "bin" / "RTSP Helpers" / "mediamtx.exe",
            self.base_dir / "MediaMTX.exe"
        ]
        
        for path in possible_paths:
            if path.exists():
                return path
        
        return None
    
    def _find_mediamtx_process(self) -> Optional[psutil.Process]:
        """Find running MediaMTX process"""
        try:
            for proc in psutil.process_iter(['pid', 'name', 'exe']):
                try:
                    if proc.info['name'] and 'mediamtx' in proc.info['name'].lower():
                        return proc
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except Exception as e:
            log.error(f"Error finding MediaMTX process: {e}")
        return None
    
    def _check_port_listening(self, port: int) -> bool:
        """Check if a port is listening"""
        import socket
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(1)
                result = sock.connect_ex(('127.0.0.1', port))
                return result == 0
        except Exception:
            return False
    
    async def start_mediamtx(self) -> Dict[str, Any]:
        """Start MediaMTX RTSP server"""
        try:
            # Check if already running
            existing_proc = self._find_mediamtx_process()
            if existing_proc:
                log.warning(f"MediaMTX already running (PID: {existing_proc.pid})")
                return {
                    "success": False, 
                    "message": f"MediaMTX is already running (PID: {existing_proc.pid}). Please stop it first.",
                    "existing_pid": existing_proc.pid
                }
            
            # Find executable
            mediamtx_path = self._get_mediamtx_path()
            if not mediamtx_path:
                log.error("MediaMTX executable not found")
                return {"success": False, "message": "MediaMTX executable not found"}
            
            log.info(f"Starting MediaMTX from: {mediamtx_path}")
            
            # Update status
            self.services_status["mediamtx"]["status"] = ServiceStatus.STARTING
            
            # Start process (hidden window)
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            
            # Check for config file in same directory as executable
            config_path = mediamtx_path.parent / "mediamtx.yml"
            cmd = [str(mediamtx_path)]
            if config_path.exists():
                cmd.append(str(config_path))
                log.info(f"Using MediaMTX config: {config_path}")
            
            self.mediamtx_process = subprocess.Popen(
                cmd,
                cwd=str(mediamtx_path.parent),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                startupinfo=startupinfo,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            
            self.mediamtx_pid = self.mediamtx_process.pid
            
            # Wait for MediaMTX to fully initialize and start listening
            # MediaMTX needs time to parse config and bind to ports
            await asyncio.sleep(3)
            
            # Verify it's running
            if self._find_mediamtx_process():
                self.services_status["mediamtx"]["status"] = ServiceStatus.RUNNING
                self.services_status["mediamtx"]["pid"] = self.mediamtx_pid
                self.services_status["mediamtx"]["start_time"] = datetime.now().isoformat()
                
                log.info(f"MediaMTX started successfully (PID: {self.mediamtx_pid})")
                return {
                    "success": True,
                    "message": "MediaMTX started successfully",
                    "pid": self.mediamtx_pid
                }
            else:
                self.services_status["mediamtx"]["status"] = ServiceStatus.ERROR
                log.error("MediaMTX failed to start")
                return {"success": False, "message": "MediaMTX failed to start"}
                
        except Exception as e:
            self.services_status["mediamtx"]["status"] = ServiceStatus.ERROR
            log.error(f"Error starting MediaMTX: {e}", exc_info=True)
            return {"success": False, "message": f"Error: {str(e)}"}
    
    async def stop_mediamtx(self) -> Dict[str, Any]:
        """Stop MediaMTX RTSP server"""
        try:
            log.info("Stopping MediaMTX...")
            self.services_status["mediamtx"]["status"] = ServiceStatus.STOPPING
            
            # Find and kill process
            proc = self._find_mediamtx_process()
            if proc:
                proc.terminate()
                
                # Wait for graceful shutdown
                try:
                    proc.wait(timeout=5)
                except psutil.TimeoutExpired:
                    # Force kill if not responding
                    proc.kill()
                
                log.info("MediaMTX stopped")
            else:
                log.warning("MediaMTX process not found")
            
            # Update status
            self.services_status["mediamtx"]["status"] = ServiceStatus.STOPPED
            self.services_status["mediamtx"]["pid"] = None
            self.services_status["mediamtx"]["start_time"] = None
            self.mediamtx_process = None
            self.mediamtx_pid = None
            
            return {"success": True, "message": "MediaMTX stopped"}
            
        except Exception as e:
            log.error(f"Error stopping MediaMTX: {e}", exc_info=True)
            return {"success": False, "message": f"Error: {str(e)}"}
    
    async def restart_mediamtx(self) -> Dict[str, Any]:
        """Restart MediaMTX RTSP server"""
        log.info("Restarting MediaMTX...")
        stop_result = await self.stop_mediamtx()
        if not stop_result["success"]:
            return stop_result
        
        await asyncio.sleep(1)
        return await self.start_mediamtx()
    
    def get_mediamtx_status(self) -> Dict[str, Any]:
        """Get detailed MediaMTX status"""
        proc = self._find_mediamtx_process()
        
        if proc:
            try:
                cpu_percent = proc.cpu_percent(interval=0.1)
                memory_info = proc.memory_info()
                memory_mb = memory_info.rss / (1024 * 1024)
                
                # Calculate uptime
                create_time = proc.create_time()
                uptime_seconds = time.time() - create_time
                uptime_str = self._format_uptime(uptime_seconds)
                
                # Check if port 8554 is actually listening
                port_listening = self._check_port_listening(8554)
                
                self.services_status["mediamtx"]["status"] = ServiceStatus.RUNNING
                self.services_status["mediamtx"]["pid"] = proc.pid
                
                return {
                    "status": ServiceStatus.RUNNING,
                    "pid": proc.pid,
                    "cpu_percent": round(cpu_percent, 1),
                    "memory_mb": round(memory_mb, 1),
                    "uptime": uptime_str,
                    "uptime_seconds": int(uptime_seconds),
                    "port": 8554,
                    "port_listening": port_listening
                }
            except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
                log.warning(f"Error getting MediaMTX stats: {e}")
        
        # Not running
        self.services_status["mediamtx"]["status"] = ServiceStatus.STOPPED
        self.services_status["mediamtx"]["pid"] = None
        
        return {
            "status": ServiceStatus.STOPPED,
            "pid": None,
            "cpu_percent": 0,
            "memory_mb": 0,
            "uptime": "Not running",
            "uptime_seconds": 0,
            "port": 8554
        }
    
    # ==================== Internal Services Management ====================
    
    def get_health_monitor_status(self) -> Dict[str, Any]:
        """Get Health Monitor status"""
        try:
            from app.services.health_monitor import health_monitor
            
            is_running = health_monitor.monitoring_task is not None
            status = ServiceStatus.RUNNING if is_running else ServiceStatus.STOPPED
            
            self.services_status["health_monitor"]["status"] = status
            
            return {
                "status": status,
                "type": "internal",
                "running": is_running
            }
        except Exception as e:
            log.error(f"Error getting health monitor status: {e}")
            return {
                "status": ServiceStatus.UNKNOWN,
                "type": "internal",
                "running": False
            }
    
    def get_file_watchdog_status(self) -> Dict[str, Any]:
        """Get File Watchdog status"""
        try:
            from app.services.file_watchdog import get_file_watchdog
            
            watchdog = get_file_watchdog()
            is_running = watchdog.running
            status = ServiceStatus.RUNNING if is_running else ServiceStatus.STOPPED
            
            self.services_status["file_watchdog"]["status"] = status
            
            stats = watchdog.get_statistics() if is_running else {}
            
            return {
                "status": status,
                "type": "internal",
                "running": is_running,
                "directories_watched": len(watchdog.observers) if is_running else 0,
                "event_counts": stats
            }
        except Exception as e:
            log.error(f"Error getting file watchdog status: {e}")
            return {
                "status": ServiceStatus.UNKNOWN,
                "type": "internal",
                "running": False
            }
    
    async def restart_health_monitor(self) -> Dict[str, Any]:
        """Restart Health Monitor"""
        try:
            from app.services.health_monitor import health_monitor
            
            # Stop if running
            if health_monitor.monitoring_task:
                await health_monitor.stop_monitoring()
                await asyncio.sleep(1)
            
            # Start
            await health_monitor.start_monitoring()
            
            return {"success": True, "message": "Health Monitor restarted"}
        except Exception as e:
            log.error(f"Error restarting health monitor: {e}", exc_info=True)
            return {"success": False, "message": f"Error: {str(e)}"}
    
    async def restart_file_watchdog(self) -> Dict[str, Any]:
        """Restart File Watchdog"""
        try:
            from app.services.file_watchdog import get_file_watchdog
            
            watchdog = get_file_watchdog()
            
            # Stop if running
            if watchdog.running:
                watchdog.stop()
                await asyncio.sleep(1)
            
            # Start
            watchdog.start()
            
            return {"success": True, "message": "File Watchdog restarted"}
        except Exception as e:
            log.error(f"Error restarting file watchdog: {e}", exc_info=True)
            return {"success": False, "message": f"Error: {str(e)}"}
    
    # ==================== Utility Methods ====================
    
    def _format_uptime(self, seconds: float) -> str:
        """Format uptime in human-readable format"""
        days = int(seconds // 86400)
        hours = int((seconds % 86400) // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        parts = []
        if days > 0:
            parts.append(f"{days}d")
        if hours > 0:
            parts.append(f"{hours}h")
        if minutes > 0:
            parts.append(f"{minutes}m")
        if secs > 0 or not parts:
            parts.append(f"{secs}s")
        
        return " ".join(parts)
    
    def get_web_server_status(self) -> Dict[str, Any]:
        """Get Web Server (current process) status"""
        try:
            current_proc = psutil.Process(os.getpid())
            cpu_percent = current_proc.cpu_percent(interval=0.1)
            memory_info = current_proc.memory_info()
            memory_mb = memory_info.rss / (1024 * 1024)
            
            # Calculate uptime
            create_time = current_proc.create_time()
            uptime_seconds = time.time() - create_time
            uptime_str = self._format_uptime(uptime_seconds)
            
            return {
                "status": ServiceStatus.RUNNING,
                "pid": current_proc.pid,
                "cpu_percent": round(cpu_percent, 1),
                "memory_mb": round(memory_mb, 1),
                "uptime": uptime_str,
                "uptime_seconds": int(uptime_seconds),
                "port": 8090,
                "type": "web_server"
            }
        except Exception as e:
            log.error(f"Error getting web server status: {e}")
            return {
                "status": ServiceStatus.UNKNOWN,
                "pid": None,
                "type": "web_server"
            }
    
    def get_all_services_status(self) -> Dict[str, Any]:
        """Get status of all services"""
        return {
            "web_server": self.get_web_server_status(),
            "mediamtx": self.get_mediamtx_status(),
            "health_monitor": self.get_health_monitor_status(),
            "file_watchdog": self.get_file_watchdog_status()
        }


# Global singleton instance
_service_manager: Optional[ServiceManager] = None


def get_service_manager() -> ServiceManager:
    """Get or create the global service manager instance"""
    global _service_manager
    if _service_manager is None:
        _service_manager = ServiceManager()
    return _service_manager
