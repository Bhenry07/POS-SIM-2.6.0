"""
Video Synchronization API endpoints
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, List, Optional, Any
from pydantic import BaseModel
from app.services.video_sync_manager import video_sync_manager, VideoMetadata, TransactionCue

router = APIRouter(prefix="/api/video-sync", tags=["video-sync"])

class TransactionCueRequest(BaseModel):
    timestamp: float
    transaction_type: str
    terminal_id: Optional[str] = None
    items: Optional[List[Dict]] = None
    payment_method: str = "Cash"
    amount_range: Optional[tuple] = None
    description: str = ""

class VideoMetadataRequest(BaseModel):
    video_file: str
    duration: float
    fps: float = 30.0
    sync_mode: str = "random"
    transaction_cues: List[TransactionCueRequest] = []
    random_interval: float = 30.0
    description: str = ""

@router.get("/videos/metadata")
async def list_video_metadata(vertical_type: Optional[str] = None):
    """List all video metadata files"""
    try:
        # This would scan the metadata directories
        # For now, return a simple response
        return {
            "success": True,
            "metadata_files": [],
            "message": "Video metadata listing"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/videos/{video_file}/metadata")
async def get_video_metadata(video_file: str, vertical_type: Optional[str] = None):
    """Get metadata for a specific video file"""
    try:
        metadata = video_sync_manager.load_video_metadata(video_file, vertical_type)
        
        if not metadata:
            raise HTTPException(status_code=404, detail="Video metadata not found")
        
        return {
            "success": True,
            "metadata": {
                "video_file": metadata.video_file,
                "duration": metadata.duration,
                "fps": metadata.fps,
                "sync_mode": metadata.sync_mode,
                "random_interval": metadata.random_interval,
                "description": metadata.description,
                "transaction_cues": [
                    {
                        "timestamp": cue.timestamp,
                        "transaction_type": cue.transaction_type,
                        "terminal_id": cue.terminal_id,
                        "items": cue.items,
                        "payment_method": cue.payment_method,
                        "amount_range": cue.amount_range,
                        "description": cue.description
                    }
                    for cue in metadata.transaction_cues
                ]
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/videos/{video_file}/metadata")
async def save_video_metadata(video_file: str, metadata_request: VideoMetadataRequest, 
                             vertical_type: Optional[str] = None):
    """Save metadata for a video file"""
    try:
        # Convert request to VideoMetadata object
        transaction_cues = [
            TransactionCue(
                timestamp=cue.timestamp,
                transaction_type=cue.transaction_type,
                terminal_id=cue.terminal_id,
                items=cue.items,
                payment_method=cue.payment_method,
                amount_range=cue.amount_range,
                description=cue.description
            )
            for cue in metadata_request.transaction_cues
        ]
        
        metadata = VideoMetadata(
            video_file=video_file,
            duration=metadata_request.duration,
            fps=metadata_request.fps,
            sync_mode=metadata_request.sync_mode,
            transaction_cues=transaction_cues,
            random_interval=metadata_request.random_interval,
            description=metadata_request.description
        )
        
        success = video_sync_manager.save_video_metadata(video_file, metadata, vertical_type)
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to save video metadata")
        
        return {
            "success": True,
            "message": f"Saved metadata for {video_file}",
            "cue_count": len(transaction_cues)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/active-syncs")
async def list_active_syncs():
    """List all active synchronized feeds"""
    try:
        active_syncs = video_sync_manager.list_active_syncs()
        
        return {
            "success": True,
            "active_syncs": active_syncs,
            "count": len(active_syncs)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sync-status/{rtsp_url:path}")
async def get_sync_status(rtsp_url: str):
    """Get status of a specific synchronized feed"""
    try:
        # Decode the URL
        import urllib.parse
        decoded_url = urllib.parse.unquote(rtsp_url)
        
        status = video_sync_manager.get_sync_status(decoded_url)
        
        if not status:
            raise HTTPException(status_code=404, detail="Synchronized feed not found")
        
        return {
            "success": True,
            "status": status
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/test-sync")
async def test_video_sync(
    video_file: str,
    rtsp_url: str,
    terminals: List[str],
    vertical_type: Optional[str] = None
):
    """Test video synchronization for a specific setup"""
    try:
        result = await video_sync_manager.start_synchronized_feed(
            rtsp_url=rtsp_url,
            video_path=video_file,
            terminals=terminals,
            vertical_type=vertical_type
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/test-sync/{rtsp_url:path}")
async def stop_test_sync(rtsp_url: str):
    """Stop a test video synchronization"""
    try:
        # Decode the URL
        import urllib.parse
        decoded_url = urllib.parse.unquote(rtsp_url)
        
        result = await video_sync_manager.stop_synchronized_feed(decoded_url)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))