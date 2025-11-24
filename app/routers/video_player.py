# app/routers/video_player.py
"""
API endpoints for Video Transaction Player
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from pathlib import Path

from ..services.video_transaction_player import get_player
from ..utils.enhanced_logger import get_enhanced_logger
from ..utils.settings import get_base_dir

log = get_enhanced_logger("video_player_api")
router = APIRouter(prefix="/api/video-player", tags=["Video Player"])


class StartPlaybackRequest(BaseModel):
    """Request to start video playback with transactions."""
    player_id: str = Field(..., description="Unique player ID")
    video_path: str = Field(..., description="Path to MP4 video file")
    vertical_type: str = Field(..., description="Vertical type: banking, retail, or qsr")
    terminal_id: str = Field(default="TERMINAL01", description="Terminal identifier")
    destination_ip: str = Field(..., description="IP address to send transactions to")
    destination_port: int = Field(..., description="Port to send transactions to")
    protocol: str = Field(default="TCP", description="TCP or UDP")
    message_format: str = Field(default="JSON", description="JSON or TEXT")
    rtsp_port: int = Field(default=8554, description="RTSP server port")
    rtsp_stream_name: Optional[str] = Field(default=None, description="RTSP stream name")
    transactions_per_minute: float = Field(default=2.0, description="Transaction rate")
    loop: bool = Field(default=True, description="Loop video and transactions")
    
    # Transaction generation parameters
    banking_sub_type: Optional[str] = Field(default="atm", description="Banking: atm or teller")
    min_items: Optional[int] = Field(default=1, description="Retail/QSR: minimum items")
    max_items: Optional[int] = Field(default=10, description="Retail/QSR: maximum items")


class StopPlaybackRequest(BaseModel):
    """Request to stop playback."""
    player_id: str


@router.post("/start")
async def start_playback(request: StartPlaybackRequest):
    """Start video playback with synchronized transactions."""
    try:
        player = get_player()
        
        # Build transaction kwargs
        transaction_kwargs = {}
        if request.vertical_type.lower() == "banking":
            transaction_kwargs["sub_type"] = request.banking_sub_type
        else:
            transaction_kwargs["min_items"] = request.min_items
            transaction_kwargs["max_items"] = request.max_items
        
        # Generate stream name if not provided
        if not request.rtsp_stream_name:
            stream_name = f"player_{request.player_id}"
        else:
            stream_name = request.rtsp_stream_name
        
        result = await player.start_playback(
            player_id=request.player_id,
            video_path=request.video_path,
            vertical_type=request.vertical_type,
            terminal_id=request.terminal_id,
            destination_ip=request.destination_ip,
            destination_port=request.destination_port,
            protocol=request.protocol,
            message_format=request.message_format,
            rtsp_port=request.rtsp_port,
            rtsp_stream_name=stream_name,
            transactions_per_minute=request.transactions_per_minute,
            loop=request.loop,
            **transaction_kwargs
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Unknown error"))
        
        return result
        
    except Exception as e:
        log.error(f"Error starting playback: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stop")
async def stop_playback(request: StopPlaybackRequest):
    """Stop video playback."""
    try:
        player = get_player()
        result = await player.stop_playback(request.player_id)
        
        if not result.get("success"):
            raise HTTPException(status_code=404, detail=result.get("error", "Player not found"))
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error stopping playback: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{player_id}")
async def get_status(player_id: str):
    """Get status of a player."""
    try:
        player = get_player()
        status = await player.get_status(player_id)
        
        if status is None:
            raise HTTPException(status_code=404, detail="Player not found")
        
        return status
        
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error getting status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list")
async def list_players():
    """List all active players."""
    try:
        player = get_player()
        players = await player.list_players()
        return {"players": players}
        
    except Exception as e:
        log.error(f"Error listing players: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/videos")
async def list_videos():
    """List available video files."""
    try:
        videos_dir = get_base_dir() / "videos"
        if not videos_dir.exists():
            return {"videos": []}
        
        videos = []
        for video_file in videos_dir.rglob("*.mp4"):
            try:
                stat = video_file.stat()
                videos.append({
                    "path": str(video_file),
                    "name": video_file.name,
                    "size": stat.st_size,
                    "modified": stat.st_mtime
                })
            except Exception:
                continue
        
        return {"videos": videos}
        
    except Exception as e:
        log.error(f"Error listing videos: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
