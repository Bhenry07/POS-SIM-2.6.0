"""
Video Library API Endpoints

Handles:
- Listing staged videos
- Viewing metadata
- Assigning videos to verticals
- Re-analyzing videos
- Archiving/deleting videos
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from pathlib import Path

from app.services.video_staging_manager import video_staging_manager
from app.services.video_analysis_engine import video_analysis_engine
from app.utils.enhanced_logger import get_enhanced_logger

logger = get_enhanced_logger("video_library_api")

router = APIRouter(prefix="/api/video-library", tags=["video-library"])


# Pydantic Models
class AssignVideoRequest(BaseModel):
    video_file: str
    target_vertical: str


class ReanalyzeVideoRequest(BaseModel):
    video_file: str
    max_duration: Optional[float] = None


class ArchiveVideoRequest(BaseModel):
    video_file: str


class DeleteVideoRequest(BaseModel):
    video_file: str
    from_dir: str = "analyzed"  # or "archived"


# API Endpoints

@router.get("/list")
async def list_all_videos():
    """
    List all videos from staging and verticals (alias for /staged)
    
    Returns:
        List of video info with metadata and IDs
    """
    try:
        videos = video_staging_manager.list_all_videos()
        
        # Add ID field (use filename as ID)
        for i, video in enumerate(videos):
            if 'id' not in video:
                video['id'] = video.get('filename', f'video_{i}')
        
        return {
            "success": True,
            "count": len(videos),
            "videos": videos
        }
    except Exception as e:
        logger.error(f"Error listing videos: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/staged")
async def list_staged_videos():
    """
    List all videos from both staging and verticals
    
    Returns:
        List of video info with metadata
    """
    try:
        videos = video_staging_manager.list_all_videos()
        stats = video_staging_manager.get_stats()
        
        # Count assigned videos (those with a vertical)
        assigned_count = sum(1 for v in videos if v.get('vertical'))
        
        # Add ID field (use filename as ID)
        for i, video in enumerate(videos):
            if 'id' not in video:
                video['id'] = video.get('filename', f'video_{i}')
        
        return {
            "success": True,
            "count": len(videos),
            "videos": videos,
            "stats": {
                "total": len(videos),
                "analyzed": len(videos),
                "assigned": assigned_count,
                "pending": stats["raw"]["count"]
            }
        }
    except Exception as e:
        logger.error(f"Error listing videos: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{video_id}/metadata")
async def get_video_metadata_by_id(video_id: str):
    """
    Get metadata for a specific video by ID (filename)
    
    Args:
        video_id: Video ID (filename)
        
    Returns:
        Video metadata including events, analytics, transactions
    """
    from pathlib import Path
    import json
    from urllib.parse import unquote
    
    try:
        # Decode URL-encoded ID
        video_id = unquote(video_id)
        
        # Try staging first
        metadata_file = video_staging_manager.analyzed_dir / f"{Path(video_id).stem}_metadata.json"
        
        # If not in staging, check verticals
        if not metadata_file.exists():
            for vertical_dir in video_staging_manager.verticals_dir.iterdir():
                if vertical_dir.is_dir():
                    potential_path = vertical_dir / "videos" / f"{Path(video_id).stem}_metadata.json"
                    if potential_path.exists():
                        metadata_file = potential_path
                        break
        
        if not metadata_file.exists():
            # Return empty metadata structure if file doesn't exist
            logger.warning(f"Metadata not found for {video_id}, returning empty structure")
            return {
                "success": True,
                "video_id": video_id,
                "duration": 0,
                "fps": 30,
                "events": [],
                "analytics": {
                    "person_detection": [],
                    "motion_detection": [],
                    "object_detection": [],
                    "line_crossing": []
                },
                "transactions": []
            }
        
        with open(metadata_file, 'r') as f:
            metadata = json.load(f)
        
        # Ensure metadata has required fields
        if 'events' not in metadata:
            metadata['events'] = []
        if 'analytics' not in metadata:
            metadata['analytics'] = {
                "person_detection": [],
                "motion_detection": [],
                "object_detection": [],
                "line_crossing": []
            }
        if 'transactions' not in metadata:
            metadata['transactions'] = []
        
        return metadata
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting metadata for {video_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metadata/{video_file}")
async def get_video_metadata(video_file: str):
    """
    Get metadata for a specific video from staging or vertical (legacy endpoint)
    
    Args:
        video_file: Name of the video file
        
    Returns:
        Video metadata
    """
    # Just call the new endpoint
    return await get_video_metadata_by_id(video_file)


@router.get("/verticals")
async def list_available_verticals():
    """
    List all available verticals for assignment
    
    Returns:
        List of vertical names
    """
    try:
        verticals = video_staging_manager.list_available_verticals()
        
        return {
            "success": True,
            "count": len(verticals),
            "verticals": verticals
        }
    except Exception as e:
        logger.error(f"Error listing verticals: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/assign")
async def assign_video_to_vertical(request: AssignVideoRequest):
    """
    Assign a video to a vertical (move from staging to vertical folder)
    
    Args:
        request: AssignVideoRequest with video_file and target_vertical
        
    Returns:
        Assignment result with new paths
    """
    try:
        result = video_staging_manager.assign_to_vertical(
            request.video_file,
            request.target_vertical
        )
        
        logger.info(f"Assigned {request.video_file} to {request.target_vertical}")
        
        return {
            "success": True,
            "message": f"Video assigned to {request.target_vertical}",
            "video_file": request.video_file,
            "vertical": request.target_vertical,
            "video_path": result["video_path"],
            "metadata_path": result["metadata_path"]
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        logger.error(f"Error assigning video: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reanalyze")
async def reanalyze_video(request: ReanalyzeVideoRequest, background_tasks: BackgroundTasks):
    """
    Re-analyze a staged video
    
    Args:
        request: ReanalyzeVideoRequest with video_file
        background_tasks: FastAPI background tasks
        
    Returns:
        Status message
    """
    try:
        video_path = video_staging_manager.analyzed_dir / request.video_file
        
        if not video_path.exists():
            raise HTTPException(status_code=404, detail=f"Video not found: {request.video_file}")
        
        # Queue re-analysis in background
        async def _reanalyze_task():
            try:
                logger.info(f"Re-analyzing video: {request.video_file}")
                
                # Run analysis
                metadata = video_analysis_engine.analyze_video(
                    str(video_path),
                    request.max_duration
                )
                
                # Save updated metadata
                metadata_path = video_staging_manager.analyzed_dir / f"{Path(request.video_file).stem}_metadata.json"
                
                import json
                with open(metadata_path, 'w') as f:
                    json.dump({
                        "video_file": metadata.video_file,
                        "duration": metadata.duration,
                        "fps": metadata.fps,
                        "sync_mode": metadata.sync_mode,
                        "description": metadata.description,
                        "random_interval": metadata.random_interval,
                        "transaction_cues": [
                            {
                                "timestamp": cue.timestamp,
                                "transaction_type": cue.transaction_type,
                                "payment_method": cue.payment_method,
                                "description": cue.description
                            } for cue in metadata.transaction_cues
                        ]
                    }, f, indent=2)
                
                logger.info(f"Re-analysis complete: {request.video_file}")
            except Exception as e:
                logger.error(f"Re-analysis failed for {request.video_file}: {e}", exc_info=True)
        
        background_tasks.add_task(_reanalyze_task)
        
        return {
            "success": True,
            "message": "Video queued for re-analysis",
            "video_file": request.video_file
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error queueing re-analysis: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/archive")
async def archive_video(request: ArchiveVideoRequest):
    """
    Archive a video (move to archived folder)
    
    Args:
        request: ArchiveVideoRequest with video_file
        
    Returns:
        Status message
    """
    try:
        archived_path = video_staging_manager.archive_video(request.video_file)
        
        return {
            "success": True,
            "message": "Video archived",
            "video_file": request.video_file,
            "archived_path": str(archived_path)
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error archiving video: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/delete")
async def delete_video(request: DeleteVideoRequest):
    """
    Permanently delete a video
    
    Args:
        request: DeleteVideoRequest with video_file and from_dir
        
    Returns:
        Status message
    """
    try:
        deleted = video_staging_manager.delete_video(request.video_file, request.from_dir)
        
        if not deleted:
            raise HTTPException(status_code=404, detail=f"Video not found: {request.video_file}")
        
        return {
            "success": True,
            "message": "Video deleted",
            "video_file": request.video_file
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting video: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_staging_stats():
    """
    Get statistics about the staging area
    
    Returns:
        Counts and sizes for raw, analyzed, and archived
    """
    try:
        stats = video_staging_manager.get_stats()
        
        return {
            "success": True,
            "stats": stats
        }
    except Exception as e:
        logger.error(f"Error getting stats: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stream/{video_file}")
async def stream_video(video_file: str):
    """
    Stream a video file from staging/analyzed or vertical directory
    
    Args:
        video_file: Name of the video file to stream
        
    Returns:
        Video file stream
    """
    from fastapi.responses import FileResponse
    from urllib.parse import unquote
    
    try:
        # Decode URL-encoded filename
        video_file = unquote(video_file)
        
        # Try staging/analyzed first
        video_path = video_staging_manager.analyzed_dir / video_file
        
        # If not in staging, check verticals
        if not video_path.exists():
            # Search through all verticals
            for vertical_dir in video_staging_manager.verticals_dir.iterdir():
                if vertical_dir.is_dir():
                    potential_path = vertical_dir / "videos" / video_file
                    if potential_path.exists():
                        video_path = potential_path
                        break
        
        if not video_path.exists():
            raise HTTPException(status_code=404, detail=f"Video not found: {video_file}")
        
        logger.info(f"Streaming video: {video_file} from {video_path.parent.name}")
        
        return FileResponse(
            path=str(video_path),
            media_type="video/mp4",
            filename=video_file
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error streaming video {video_file}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """
    Health check endpoint
    
    Returns:
        Service status
    """
    return {
        "success": True,
        "service": "video-library",
        "status": "operational"
    }
