"""
API endpoints for managing continuous vertical feeds
"""

from fastapi import APIRouter, HTTPException
from app.services.vertical_feed_manager import vertical_feed_manager
from app.services.vertical_manager import vertical_manager

router = APIRouter(prefix="/api", tags=["vertical-feeds"])

@router.post("/verticals/{vertical_type}/feeds/start")
async def start_vertical_feed(vertical_type: str, sync_mode: str = "auto"):
    """Start continuous video and transaction feeds for a vertical
    
    Args:
        vertical_type: The vertical type (banking, qsr, retail)
        sync_mode: "auto", "synchronized", or "random" for video-transaction synchronization
    """
    try:
        # Load vertical configuration
        vertical_config = vertical_manager.load_vertical_config(vertical_type)
        if not vertical_config:
            raise HTTPException(status_code=404, detail=f"Vertical configuration not found: {vertical_type}")
        
        # Start the feed with sync mode (pass dict, not pydantic model)
        result = await vertical_feed_manager.start_vertical_feed(
            vertical_type, 
            vertical_config.model_dump(), 
            sync_mode=sync_mode
        )

        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start vertical feed: {str(e)}")

@router.post("/verticals/{vertical_type}/feeds/stop")
async def stop_vertical_feed(vertical_type: str):
    """Stop continuous feeds for a vertical"""
    try:
        result = await vertical_feed_manager.stop_vertical_feed(vertical_type)
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to stop vertical feed: {str(e)}")

@router.get("/verticals/{vertical_type}/feeds/status")
async def get_vertical_feed_status(vertical_type: str):
    """Get status of a vertical feed"""
    status = vertical_feed_manager.get_feed_status(vertical_type)
    
    if status is None:
        return {
            "active": False,
            "vertical_type": vertical_type,
            "message": "No active feed"
        }
    
    return {
        "active": True,
        **status
    }

@router.get("/verticals/feeds/status")
async def get_all_feeds_status():
    """Get status of all active vertical feeds"""
    return {
        "active_feeds": vertical_feed_manager.get_all_active_feeds()
    }