"""
Analytics Feeds Router - API endpoints for managing analytics-driven feeds
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

from app.utils.database import get_db
from app.utils.enhanced_logger import get_enhanced_logger
from app.services.analytics_feed_orchestrator import analytics_feed_orchestrator

log = get_enhanced_logger("analytics_feeds_api")

router = APIRouter(prefix="/api/analytics-feeds", tags=["analytics-feeds"], redirect_slashes=False)


# Request/Response Models
class TerminalConfig(BaseModel):
    """Terminal configuration for feed"""
    terminal_id: str
    site_id: str
    rtsp_url: Optional[str] = None
    transaction_host: str = "localhost"
    transaction_port: int = 8080
    transaction_protocol: str = "tcp"


class CreateFeedRequest(BaseModel):
    """Request to create analytics feed"""
    feed_name: str = Field(..., description="Name for the feed")
    video_file_id: int = Field(..., description="Video file ID")
    vertical_type: str = Field(..., description="Vertical type (banking, retail, qsr)")
    terminal_config: TerminalConfig = Field(..., description="Terminal configuration")


class StartFeedRequest(BaseModel):
    """Request to start feed"""
    loop_video: bool = Field(default=True, description="Loop video playback")


class FeedResponse(BaseModel):
    """Feed response"""
    success: bool
    feed_id: Optional[str] = None
    message: Optional[str] = None
    error: Optional[str] = None
    data: Optional[Dict[str, Any]] = None


# Endpoints
@router.get("/")
async def list_feeds(
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    List all analytics feeds
    """
    try:
        result = await analytics_feed_orchestrator.list_analytics_feeds()
        return result
    except Exception as e:
        log.error(f"Error listing analytics feeds: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/")
async def create_feed(
    request: CreateFeedRequest,
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    Create a new analytics feed
    """
    try:
        log.info(f"Creating analytics feed: {request.feed_name}")
        log.info(f"Video file ID: {request.video_file_id}")
        log.info(f"Vertical: {request.vertical_type}")
        
        result = await analytics_feed_orchestrator.create_analytics_feed(
            db=db,
            feed_name=request.feed_name,
            video_file_id=request.video_file_id,
            vertical_type=request.vertical_type,
            terminal_config=request.terminal_config.dict()
        )
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("error", "Failed to create feed")
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error creating analytics feed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/{feed_id}/start")
async def start_feed(
    feed_id: str,
    request: StartFeedRequest = StartFeedRequest(),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    Start streaming an analytics feed
    """
    try:
        log.info(f"Starting analytics feed: {feed_id}")
        
        result = await analytics_feed_orchestrator.start_analytics_feed(
            feed_id=feed_id,
            loop_video=request.loop_video
        )
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("error", "Failed to start feed")
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error starting analytics feed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/{feed_id}/stop")
async def stop_feed(
    feed_id: str,
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    Stop a running analytics feed
    """
    try:
        log.info(f"Stopping analytics feed: {feed_id}")
        
        result = await analytics_feed_orchestrator.stop_analytics_feed(feed_id)
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("error", "Failed to stop feed")
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error stopping analytics feed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{feed_id}/status")
async def get_feed_status(
    feed_id: str,
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get status of a feed
    """
    try:
        result = await analytics_feed_orchestrator.get_feed_status(feed_id)
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=result.get("error", "Feed not found")
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error getting feed status: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{feed_id}")
async def delete_feed(
    feed_id: str,
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    Delete an analytics feed configuration
    """
    try:
        from pathlib import Path
        from app.utils.settings import get_base_dir
        
        log.info(f"Deleting analytics feed: {feed_id}")
        
        # Stop feed if running
        if feed_id in analytics_feed_orchestrator.active_feeds:
            await analytics_feed_orchestrator.stop_analytics_feed(feed_id)
        
        # Delete configuration file
        config_dir = get_base_dir() / "data" / "analytics_feeds"
        config_file = config_dir / f"{feed_id}.json"
        
        if config_file.exists():
            config_file.unlink()
            log.info(f"Deleted feed configuration: {feed_id}")
            return {
                "success": True,
                "message": f"Feed {feed_id} deleted"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Feed {feed_id} not found"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error deleting feed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
