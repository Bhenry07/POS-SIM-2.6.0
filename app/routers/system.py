"""
System Control Router
Handles system-level operations like service management, process control, and health monitoring
Admin-only endpoints for controlling application services
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import JSONResponse
import subprocess
import psutil
import os
import signal
from pathlib import Path
from datetime import datetime

from app.utils.auth import PermissionChecker

router = APIRouter(prefix="/api/system", tags=["system"])

# Path to root directory
ROOT_DIR = Path(__file__).parent.parent.parent


def check_port_in_use(port: int) -> bool:
    """Check if a port is currently in use"""
    for conn in psutil.net_connections():
        if conn.laddr.port == port and conn.status == 'LISTEN':
            return True
    return False


def get_process_by_port(port: int) -> Optional[Dict[str, Any]]:
    """Get process information for a process listening on a specific port"""
    for conn in psutil.net_connections():
        if conn.laddr.port == port and conn.status == 'LISTEN':
            try:
                process = psutil.Process(conn.pid)
                return {
                    "pid": conn.pid,
                    "name": process.name(),
                    "status": process.status(),
                    "cpu_percent": process.cpu_percent(),
                    "memory_mb": process.memory_info().rss / 1024 / 1024,
                    "create_time": datetime.fromtimestamp(process.create_time()).isoformat()
                }
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                return None
    return None


def find_processes_by_name(name: str) -> List[Dict[str, Any]]:
    """Find all processes matching a name pattern"""
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'status', 'cpu_percent', 'memory_info', 'create_time']):
        try:
            if name.lower() in proc.info['name'].lower():
                processes.append({
                    "pid": proc.info['pid'],
                    "name": proc.info['name'],
                    "status": proc.info['status'],
                    "cpu_percent": proc.cpu_percent(),
                    "memory_mb": proc.info['memory_info'].rss / 1024 / 1024,
                    "create_time": datetime.fromtimestamp(proc.info['create_time']).isoformat()
                })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return processes


@router.get("/status")
async def get_system_status(
    _: None = Depends(PermissionChecker("view_admin_panel"))
) -> Dict[str, Any]:
    """
    Get current status of all system services
    Returns information about MediaMTX, FastAPI, and port usage
    """
    # Check critical ports
    ports_status = {
        "fastapi": {
            "port": 8090,
            "in_use": check_port_in_use(8090),
            "process": get_process_by_port(8090)
        },
        "mediamtx": {
            "port": 8554,
            "in_use": check_port_in_use(8554),
            "process": get_process_by_port(8554)
        },
        "hls": {
            "port": 8888,
            "in_use": check_port_in_use(8888),
            "process": get_process_by_port(8888)
        },
        "webrtc": {
            "port": 8889,
            "in_use": check_port_in_use(8889),
            "process": get_process_by_port(8889)
        }
    }
    
    # Find MediaMTX processes
    mediamtx_processes = find_processes_by_name("mediamtx")
    
    # Find Python/Uvicorn processes
    python_processes = find_processes_by_name("python")
    
    # System resources (use interval=0 for instant cached reading)
    cpu_percent = psutil.cpu_percent(interval=0)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage(str(ROOT_DIR))
    
    # Combine all processes for display
    all_processes = mediamtx_processes + [p for p in python_processes if p not in mediamtx_processes][:5]  # Limit to avoid slowness
    
    return {
        "timestamp": datetime.now().isoformat(),
        "services": {
            "fastapi": {
                "running": ports_status["fastapi"]["in_use"],
                "status": "running" if ports_status["fastapi"]["in_use"] else "stopped",
                "port": 8090
            },
            "mediamtx": {
                "running": ports_status["mediamtx"]["in_use"],
                "status": "running" if ports_status["mediamtx"]["in_use"] else "stopped",
                "port": 8554,
                "process_count": len(mediamtx_processes)
            }
        },
        "processes": all_processes,
        "system_resources": {
            "cpu_percent": cpu_percent,
            "memory": {
                "percent": memory.percent,
                "used": memory.used,
                "total": memory.total
            },
            "disk": {
                "percent": disk.percent,
                "used": disk.used,
                "total": disk.total
            }
        }
    }


@router.get("/resources")
async def get_system_resources() -> Dict[str, Any]:
    """
    Get current system resource utilization (CPU, memory, disk)
    Returns percentages and thresholds for high usage alerts
    """
    try:
        # Get system resources (use interval=0 for instant cached reading)
        cpu_percent = psutil.cpu_percent(interval=0)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage(str(ROOT_DIR))
        
        # Define thresholds
        cpu_threshold = 80.0
        memory_threshold = 85.0
        disk_threshold = 90.0
        
        return {
            "timestamp": datetime.now().isoformat(),
            "cpu": {
                "percent": round(cpu_percent, 1),
                "high": cpu_percent >= cpu_threshold,
                "threshold": cpu_threshold
            },
            "memory": {
                "percent": round(memory.percent, 1),
                "used_mb": round(memory.used / 1024 / 1024, 1),
                "total_mb": round(memory.total / 1024 / 1024, 1),
                "high": memory.percent >= memory_threshold,
                "threshold": memory_threshold
            },
            "disk": {
                "percent": round(disk.percent, 1),
                "used_gb": round(disk.used / 1024 / 1024 / 1024, 1),
                "total_gb": round(disk.total / 1024 / 1024 / 1024, 1),
                "high": disk.percent >= disk_threshold,
                "threshold": disk_threshold
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting system resources: {str(e)}")


@router.post("/restart/api")
async def restart_api(
    _: None = Depends(PermissionChecker("manage_system"))
) -> Dict[str, Any]:
    """
    Restart the FastAPI application
    WARNING: This will restart the current process
    """
    try:
        # Execute restart script
        script_path = ROOT_DIR / "restart_all.ps1"
        if not script_path.exists():
            raise HTTPException(status_code=404, detail="Restart script not found")
        
        # Start the restart process in background
        subprocess.Popen(
            ["powershell.exe", "-ExecutionPolicy", "Bypass", "-File", str(script_path)],
            cwd=str(ROOT_DIR),
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
        
        return {
            "status": "success",
            "message": "Restart initiated. Services will restart in a few seconds.",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to restart: {str(e)}")


@router.post("/stop/mediamtx")
async def stop_mediamtx(
    _: None = Depends(PermissionChecker("manage_system"))
) -> Dict[str, Any]:
    """
    Stop all MediaMTX processes
    """
    try:
        stopped_count = 0
        mediamtx_processes = find_processes_by_name("mediamtx")
        
        for proc_info in mediamtx_processes:
            try:
                process = psutil.Process(proc_info["pid"])
                process.terminate()
                stopped_count += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return {
            "status": "success",
            "message": f"Stopped {stopped_count} MediaMTX process(es)",
            "stopped_count": stopped_count,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to stop MediaMTX: {str(e)}")


@router.post("/start/mediamtx")
async def start_mediamtx(
    _: None = Depends(PermissionChecker("manage_system"))
) -> Dict[str, Any]:
    """
    Start MediaMTX RTSP server
    """
    try:
        mediamtx_path = ROOT_DIR / "app" / "services" / "bin" / "RTSP Helpers" / "mediamtx.exe"
        
        if not mediamtx_path.exists():
            raise HTTPException(status_code=404, detail=f"MediaMTX executable not found at {mediamtx_path}")
        
        # Start MediaMTX in a new console window
        subprocess.Popen(
            [str(mediamtx_path)],
            cwd=str(mediamtx_path.parent),
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
        
        return {
            "status": "success",
            "message": "MediaMTX started successfully",
            "path": str(mediamtx_path),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start MediaMTX: {str(e)}")


@router.post("/restart/mediamtx")
async def restart_mediamtx(
    _: None = Depends(PermissionChecker("manage_system"))
) -> Dict[str, Any]:
    """
    Restart MediaMTX RTSP server
    """
    try:
        # Stop first
        stop_result = await stop_mediamtx(_)
        
        # Wait a moment
        import time
        time.sleep(2)
        
        # Start again
        start_result = await start_mediamtx(_)
        
        return {
            "status": "success",
            "message": "MediaMTX restarted successfully",
            "stopped": stop_result["stopped_count"],
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to restart MediaMTX: {str(e)}")


@router.post("/stop/all")
async def stop_all_services(
    _: None = Depends(PermissionChecker("manage_system"))
) -> Dict[str, Any]:
    """
    Stop all POS-Sim-UI services (MediaMTX, Python processes)
    """
    try:
        # Execute stop script
        script_path = ROOT_DIR / "stop_all.ps1"
        if not script_path.exists():
            raise HTTPException(status_code=404, detail="Stop script not found")
        
        # Start the stop process in background
        subprocess.Popen(
            ["powershell.exe", "-ExecutionPolicy", "Bypass", "-File", str(script_path)],
            cwd=str(ROOT_DIR),
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
        
        return {
            "status": "success",
            "message": "Stop process initiated. Services will shut down shortly.",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to stop services: {str(e)}")


@router.get("/logs/list")
async def list_log_files(
    _: None = Depends(PermissionChecker("view_admin_panel"))
) -> Dict[str, Any]:
    """
    List available log files
    """
    logs_dir = ROOT_DIR / "Logs"
    log_files = []
    
    if logs_dir.exists():
        for category_dir in logs_dir.iterdir():
            if category_dir.is_dir():
                for log_file in category_dir.glob("*.log"):
                    stat = log_file.stat()
                    log_files.append({
                        "name": log_file.name,
                        "category": category_dir.name,
                        "path": str(log_file.relative_to(ROOT_DIR)),
                        "size_kb": stat.st_size / 1024,
                        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
                    })
    
    return {
        "status": "success",
        "log_files": sorted(log_files, key=lambda x: x["modified"], reverse=True),
        "total_files": len(log_files)
    }


@router.get("/health")
async def health_check(
    _: None = Depends(PermissionChecker("view_admin_panel"))
) -> Dict[str, Any]:
    """
    Comprehensive health check of all services
    """
    health_status = {
        "fastapi": check_port_in_use(8090),
        "mediamtx": check_port_in_use(8554),
        "database": False,
        "logs_directory": (ROOT_DIR / "Logs").exists(),
        "mediamtx_executable": (ROOT_DIR / "app" / "services" / "bin" / "RTSP Helpers" / "mediamtx.exe").exists()
    }
    
    # Check database
    try:
        db_path = ROOT_DIR / "pos_simulator.db"
        health_status["database"] = db_path.exists()
    except:
        pass
    
    all_healthy = all(health_status.values())
    
    return {
        "status": "healthy" if all_healthy else "degraded",
        "checks": health_status,
        "timestamp": datetime.now().isoformat()
    }
