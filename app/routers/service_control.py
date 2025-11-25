"""
Service Control API Router
Provides endpoints for managing application services via the UI
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import asyncio

from app.services.service_manager import get_service_manager
from app.utils.enhanced_logger import get_enhanced_logger

router = APIRouter(prefix="/api/services", tags=["services"])
log = get_enhanced_logger("service_control")


@router.get("/status")
async def get_all_services_status() -> Dict[str, Any]:
    """Get status of all services"""
    try:
        manager = get_service_manager()
        return {
            "success": True,
            "services": manager.get_all_services_status()
        }
    except Exception as e:
        log.error(f"Error getting services status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ==================== MediaMTX Endpoints ====================

@router.post("/mediamtx/start")
async def start_mediamtx() -> Dict[str, Any]:
    """Start MediaMTX RTSP server"""
    try:
        log.info("API: Starting MediaMTX")
        manager = get_service_manager()
        result = await manager.start_mediamtx()
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["message"])
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error starting MediaMTX: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/mediamtx/stop")
async def stop_mediamtx() -> Dict[str, Any]:
    """Stop MediaMTX RTSP server"""
    try:
        log.info("API: Stopping MediaMTX")
        manager = get_service_manager()
        result = await manager.stop_mediamtx()
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["message"])
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error stopping MediaMTX: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/mediamtx/restart")
async def restart_mediamtx() -> Dict[str, Any]:
    """Restart MediaMTX RTSP server"""
    try:
        log.info("API: Restarting MediaMTX")
        manager = get_service_manager()
        result = await manager.restart_mediamtx()
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["message"])
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error restarting MediaMTX: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/mediamtx/status")
async def get_mediamtx_status() -> Dict[str, Any]:
    """Get detailed MediaMTX status"""
    try:
        manager = get_service_manager()
        return {
            "success": True,
            "service": manager.get_mediamtx_status()
        }
    except Exception as e:
        log.error(f"Error getting MediaMTX status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Health Monitor Endpoints ====================

@router.post("/health-monitor/restart")
async def restart_health_monitor() -> Dict[str, Any]:
    """Restart Health Monitor service"""
    try:
        log.info("API: Restarting Health Monitor")
        manager = get_service_manager()
        result = await manager.restart_health_monitor()
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["message"])
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error restarting health monitor: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health-monitor/status")
async def get_health_monitor_status() -> Dict[str, Any]:
    """Get Health Monitor status"""
    try:
        manager = get_service_manager()
        return {
            "success": True,
            "service": manager.get_health_monitor_status()
        }
    except Exception as e:
        log.error(f"Error getting health monitor status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ==================== File Watchdog Endpoints ====================

@router.post("/file-watchdog/restart")
async def restart_file_watchdog() -> Dict[str, Any]:
    """Restart File Watchdog service"""
    try:
        log.info("API: Restarting File Watchdog")
        manager = get_service_manager()
        result = await manager.restart_file_watchdog()
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["message"])
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error restarting file watchdog: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/file-watchdog/status")
async def get_file_watchdog_status() -> Dict[str, Any]:
    """Get File Watchdog status"""
    try:
        manager = get_service_manager()
        return {
            "success": True,
            "service": manager.get_file_watchdog_status()
        }
    except Exception as e:
        log.error(f"Error getting file watchdog status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
