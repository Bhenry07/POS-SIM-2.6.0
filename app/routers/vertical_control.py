"""
Vertical Control API - Advanced stream and transaction management
This API provides independent control over Banking, QSR, and Retail verticals
while keeping your existing automation system intact.
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from typing import Dict, Any
import json
import os
from pathlib import Path

router = APIRouter()

# Store for active vertical sessions
active_verticals: Dict[str, Dict] = {}

@router.post("/automation/start-vertical")
async def start_vertical_automation(request: Dict[str, Any]):
    """Start automation for a specific vertical"""
    try:
        vertical = request.get("vertical")
        frequency = request.get("frequency", 30)
        items_per_transaction = request.get("itemsPerTransaction", 3)
        
        if not vertical:
            raise HTTPException(status_code=400, detail="Vertical type required")
        
        # Create vertical-specific automation using your existing system
        # This will integrate with your current automation API
        
        # For now, let's use your existing automation endpoints
        # but with vertical-specific configuration
        
        vertical_config = {
            "banking": {
                "terminals": ["Register1", "Register2", "Terminal1", "Terminal2"],
                "products": "banking_catalog.json",
                "schedule": "24/7"
            },
            "qsr": {
                "terminals": ["POS1", "POS2", "POS3", "DriveThru1"],
                "products": "qsr_catalog.json", 
                "schedule": "24/7"
            },
            "retail": {
                "terminals": ["Checkout1", "Checkout2", "Checkout3", "SelfCheckout1"],
                "products": "retail_catalog.json",
                "schedule": "24/7"
            }
        }
        
        config = vertical_config.get(vertical, {})
        
        # Store active vertical info
        active_verticals[vertical] = {
            "active": True,
            "frequency": frequency,
            "items_per_transaction": items_per_transaction,
            "terminals": config.get("terminals", []),
            "start_time": "now",
            "transactions_sent": 0
        }
        
        return JSONResponse({
            "success": True,
            "message": f"Started {vertical} automation",
            "config": active_verticals[vertical]
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/automation/stop-vertical/{vertical}")
async def stop_vertical_automation(vertical: str):
    """Stop automation for a specific vertical"""
    try:
        if vertical in active_verticals:
            del active_verticals[vertical]
        
        return JSONResponse({
            "success": True,
            "message": f"Stopped {vertical} automation"
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/videos/list")
async def list_videos():
    """List available video files"""
    try:
        # Get videos from your videos directory
        from app.utils.settings import get_base_dir
        
        videos_dir = get_base_dir() / "videos"
        videos = []
        
        if videos_dir.exists():
            for video_file in videos_dir.glob("*.mp4"):
                videos.append({
                    "filename": video_file.name,
                    "display_name": video_file.stem,
                    "size": video_file.stat().st_size,
                    "path": str(video_file)
                })
        
        return JSONResponse({"videos": videos})
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/videos/upload")
async def upload_video():
    """Upload video files for verticals"""
    # This will integrate with your existing video upload system
    # For now, return a placeholder
    return JSONResponse({
        "success": True,
        "message": "Video upload endpoint ready"
    })

@router.get("/rtsp/streams/status")
async def get_rtsp_status():
    """Get current RTSP stream status"""
    try:
        # This will integrate with your existing RTSP status system
        # For now, return a placeholder structure
        
        streams = {}
        
        # Banking streams (1-5)
        for i in range(1, 6):
            streams[f"rtsp://192.168.1.10:8554/stream{i}"] = {
                "active": False,
                "viewers": 0,
                "vertical": "banking"
            }
        
        # QSR streams (6-10)  
        for i in range(6, 11):
            streams[f"rtsp://192.168.1.10:8554/stream{i}"] = {
                "active": False,
                "viewers": 0, 
                "vertical": "qsr"
            }
            
        # Retail streams (11-15)
        for i in range(11, 16):
            streams[f"rtsp://192.168.1.10:8554/stream{i}"] = {
                "active": False,
                "viewers": 0,
                "vertical": "retail"
            }
        
        return JSONResponse({
            "success": True,
            "streams": streams,
            "total_active": 0
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/vertical-control/status")
async def get_vertical_control_status():
    """Get overall vertical control status"""
    try:
        return JSONResponse({
            "active_verticals": active_verticals,
            "total_streams": 0,
            "total_transactions": sum(v.get("transactions_sent", 0) for v in active_verticals.values())
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))