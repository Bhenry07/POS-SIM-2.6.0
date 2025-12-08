# app/routers/health.py
"""
Health monitoring API endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from datetime import datetime
import time

router = APIRouter(prefix="/api/health", tags=["health"])

@router.get("/heartbeat")
async def heartbeat() -> Dict[str, Any]:
    """Lightweight heartbeat endpoint for external monitoring.
    
    Returns minimal response to confirm server is alive and responding.
    This endpoint is designed for automated health checks.
    """
    try:
        from app.services.health_monitor import health_monitor
        uptime_seconds = None
        if health_monitor.last_heartbeat_time:
            uptime_seconds = int(time.time() - health_monitor.last_heartbeat_time)
        
        return {
            "status": "ok",
            "timestamp": datetime.now().isoformat(),
            "monitoring_active": health_monitor.monitoring,
            "uptime_seconds": uptime_seconds
        }
    except Exception as e:
        # Even if health monitor fails, return basic heartbeat
        return {
            "status": "ok",
            "timestamp": datetime.now().isoformat(),
            "error": str(e)
        }

@router.get("/status")
async def get_health_status() -> Dict[str, Any]:
    """Get current health monitoring status"""
    try:
        from app.services.health_monitor import health_monitor
        from app.utils.database import engine
        import time
        import asyncio
        
        # Calculate time since last heartbeat
        time_since_heartbeat = None
        if health_monitor.last_heartbeat_time:
            time_since_heartbeat = int(time.time() - health_monitor.last_heartbeat_time)
        
        # Get connection pool status
        pool_status = {
            "pool_size": engine.pool.size(),
            "checked_in": engine.pool.checkedin(),
            "checked_out": engine.pool.checkedout(),
            "overflow": engine.pool.overflow(),
            "total_connections": engine.pool.size() + engine.pool.overflow()
        }
        
        # Get asyncio task count
        all_tasks = asyncio.all_tasks()
        task_count = len(all_tasks)
        
        return {
            "monitoring_active": health_monitor.monitoring,
            "connection_pool": pool_status,
            "asyncio_tasks": {
                "total_tasks": task_count,
                "tasks": [
                    {
                        "name": t.get_name(),
                        "done": t.done(),
                        "cancelled": t.cancelled()
                    } for t in list(all_tasks)[:20]  # Limit to first 20 tasks
                ]
            },
            "heartbeat": {
                "last_heartbeat_time": health_monitor.last_heartbeat_time,
                "time_since_heartbeat_seconds": time_since_heartbeat,
                "heartbeat_interval_seconds": health_monitor.heartbeat_interval,
                "heartbeat_timeout_seconds": health_monitor.heartbeat_timeout,
                "heartbeat_alert_sent": health_monitor.heartbeat_alert_sent,
            },
            "legacy": {
                "last_transaction_time": health_monitor.last_transaction_time,
                "last_stream_check_time": health_monitor.last_stream_check_time,
                "transaction_alert_sent": health_monitor.transaction_alert_sent,
                "stream_alert_sent": health_monitor.stream_alert_sent,
                "transaction_timeout_seconds": health_monitor.transaction_timeout,
                "stream_check_interval_seconds": health_monitor.stream_check_interval
            }
        }
    except Exception as e:
        raise HTTPException(500, f"Failed to get health status: {e}")

@router.post("/test-transaction-alert")
async def test_transaction_alert():
    """Manually trigger a transaction stoppage alert (for testing)"""
    try:
        from app.services.health_monitor import health_monitor
        
        await health_monitor._send_alert(
            subject="🧪 TEST - Transaction Alert",
            alert_type="transaction_stopped",
            details={
                "last_transaction": "2025-11-24 10:00:00 (TEST)",
                "time_elapsed": "5 minutes (TEST)"
            }
        )
        
        return {"ok": True, "message": "Test transaction alert sent"}
    except Exception as e:
        raise HTTPException(500, f"Failed to send test alert: {e}")

@router.post("/test-stream-alert")
async def test_stream_alert():
    """Manually trigger a stream stoppage alert (for testing)"""
    try:
        from app.services.health_monitor import health_monitor
        
        await health_monitor._send_alert(
            subject="🧪 TEST - Stream Alert",
            alert_type="stream_stopped",
            details={
                "total_streams": 6,
                "active_streams": 0,
                "timestamp": "2025-11-24 10:00:00 (TEST)"
            }
        )
        
        return {"ok": True, "message": "Test stream alert sent"}
    except Exception as e:
        raise HTTPException(500, f"Failed to send test alert: {e}")

@router.post("/start")
async def start_monitoring():
    """Start health monitoring"""
    try:
        from app.services.health_monitor import health_monitor
        
        if health_monitor.monitoring:
            return {"ok": True, "message": "Health monitoring already running"}
        
        await health_monitor.start_monitoring()
        return {"ok": True, "message": "Health monitoring started"}
    except Exception as e:
        raise HTTPException(500, f"Failed to start health monitoring: {e}")

@router.post("/stop")
async def stop_monitoring():
    """Stop health monitoring"""
    try:
        from app.services.health_monitor import health_monitor
        
        if not health_monitor.monitoring:
            return {"ok": True, "message": "Health monitoring already stopped"}
        
        await health_monitor.stop_monitoring()
        return {"ok": True, "message": "Health monitoring stopped"}
    except Exception as e:
        raise HTTPException(500, f"Failed to stop health monitoring: {e}")
