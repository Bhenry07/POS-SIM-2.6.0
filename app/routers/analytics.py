"""
Analytics API Router
Endpoints for video analytics, detection, and transaction generation
"""

from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, BackgroundTasks, Body
from fastapi.responses import JSONResponse, FileResponse
from typing import List, Dict, Any, Optional
from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
import asyncio

from app.utils.database import get_db
from app.utils.enhanced_logger import get_enhanced_logger
from app.models.analytics import (
    VideoFile,
    DetectionZone,
    Detection,
    TransactionEvent,
    AnalyticsJob,
    ProcessingStatus,
    DetectionType,
    EventType
)
from app.services.analytics import (
    detection_engine,
    zone_manager,
    transaction_detector,
    batch_processor
)

router = APIRouter()
log = get_enhanced_logger("analytics_api")


# Background task wrapper to handle async DB session
async def _process_video_background(
    video_file_id: int,
    video_path: str,
    vertical_type: str,
    auto_create_zones: bool,
    detect_persons: bool,
    detect_objects: bool,
    frame_skip: int
):
    """Background task to process video with its own DB session"""
    from app.utils.database import AsyncSessionLocal
    
    # Create new async session for background task
    async with AsyncSessionLocal() as db:
        try:
            await batch_processor.process_single_video(
                db=db,
                video_path=video_path,
                vertical_type=vertical_type,
                auto_create_zones=auto_create_zones,
                detect_persons=detect_persons,
                detect_objects=detect_objects,
                frame_skip=frame_skip
            )
        except Exception as e:
            log.error(f"Background processing error: {e}", exc_info=True)
            # Update video status to failed
            stmt = select(VideoFile).where(VideoFile.id == video_file_id)
            result = await db.execute(stmt)
            video_file = result.scalar_one_or_none()
            if video_file:
                video_file.status = ProcessingStatus.FAILED.value
                await db.commit()


# Request models
class RegisterVideoRequest(BaseModel):
    file_path: str
    vertical_type: str = "banking"
    site_id: Optional[str] = None
    terminal_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "file_path": "H:\\videos\\bank_atm_001.mp4",
                "vertical_type": "banking"
            }
        }


@router.post("/api/analytics/videos/register")
async def register_video(
    request: RegisterVideoRequest,
    db: AsyncSession = Depends(get_db)
):
    """Register a video file for analytics processing"""
    log.info(f"Register video request: file_path={request.file_path}, vertical={request.vertical_type}")
    try:
        file_path = request.file_path
        vertical_type = request.vertical_type
        site_id = request.site_id
        terminal_id = request.terminal_id
        
        path = Path(file_path)
        log.info(f"Checking file exists: {path}")
        if not path.exists():
            log.error(f"Video file not found: {file_path}")
            return JSONResponse(
                status_code=404,
                content={
                    "success": False,
                    "message": f"Video file not found: {file_path}"
                }
            )
        
        # Check if already registered (async)
        stmt = select(VideoFile).where(VideoFile.file_path == file_path)
        result = await db.execute(stmt)
        existing = result.scalar_one_or_none()
        
        if existing:
            return JSONResponse({
                "success": True,
                "message": "Video already registered",
                "video_file_id": existing.id
            })
        
        # Register video
        import cv2
        cap = cv2.VideoCapture(file_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        cap.release()
        
        video_file = VideoFile(
            filename=path.name,
            file_path=file_path,
            file_size=path.stat().st_size,
            duration=total_frames / fps if fps > 0 else 0,
            fps=fps,
            resolution_width=width,
            resolution_height=height,
            vertical_type=vertical_type,
            site_id=site_id,
            terminal_id=terminal_id,
            status=ProcessingStatus.PENDING.value
        )
        
        db.add(video_file)
        await db.commit()
        await db.refresh(video_file)
        
        return JSONResponse({
            "success": True,
            "message": "Video registered successfully",
            "video_file_id": video_file.id,
            "filename": video_file.filename,
            "duration": video_file.duration,
            "fps": video_file.fps,
            "resolution": {
                "width": video_file.resolution_width,
                "height": video_file.resolution_height
            }
        })
        
    except Exception as e:
        log.error(f"Error registering video: {e}")
        raise HTTPException(500, f"Failed to register video: {str(e)}")


@router.post("/api/analytics/videos/{video_file_id}/zones")
async def create_zone(
    video_file_id: int,
    zone_name: str,
    zone_type: str,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    min_dwell_time: float = 3.0,
    trigger_on_person_enter: bool = True,
    trigger_on_person_exit: bool = False,
    transaction_config: Optional[Dict[str, Any]] = None,
    db: AsyncSession = Depends(get_db)
):
    """Create a detection zone in a video"""
    try:
        zone = zone_manager.create_zone(
            db=db,
            video_file_id=video_file_id,
            zone_name=zone_name,
            zone_type=DetectionType(zone_type),
            x1=x1,
            y1=y1,
            x2=x2,
            y2=y2,
            min_dwell_time=min_dwell_time,
            trigger_on_person_enter=trigger_on_person_enter,
            trigger_on_person_exit=trigger_on_person_exit,
            transaction_config=transaction_config
        )
        
        return JSONResponse({
            "success": True,
            "message": f"Zone '{zone_name}' created successfully",
            "zone": {
                "id": zone.id,
                "name": zone.zone_name,
                "type": zone.zone_type,
                "coordinates": {
                    "x1": zone.x1,
                    "y1": zone.y1,
                    "x2": zone.x2,
                    "y2": zone.y2
                },
                "settings": {
                    "min_dwell_time": zone.min_dwell_time,
                    "trigger_on_person_enter": zone.trigger_on_person_enter,
                    "trigger_on_person_exit": zone.trigger_on_person_exit
                }
            }
        })
        
    except Exception as e:
        log.error(f"Error creating zone: {e}")
        raise HTTPException(500, f"Failed to create zone: {str(e)}")


@router.get("/api/analytics/videos/{video_file_id}/zones")
async def get_zones(video_file_id: int, db: AsyncSession = Depends(get_db)):
    """Get all zones for a video"""
    try:
        zones = zone_manager.get_zones_for_video(db, video_file_id)
        
        return JSONResponse({
            "success": True,
            "zones": [
                {
                    "id": z.id,
                    "name": z.zone_name,
                    "type": z.zone_type,
                    "coordinates": {
                        "x1": z.x1,
                        "y1": z.y1,
                        "x2": z.x2,
                        "y2": z.y2
                    },
                    "settings": {
                        "min_dwell_time": z.min_dwell_time,
                        "trigger_on_person_enter": z.trigger_on_person_enter,
                        "trigger_on_person_exit": z.trigger_on_person_exit
                    },
                    "is_active": z.is_active
                }
                for z in zones
            ]
        })
        
    except Exception as e:
        log.error(f"Error getting zones: {e}")
        raise HTTPException(500, f"Failed to get zones: {str(e)}")


@router.post("/api/analytics/videos/{video_file_id}/process")
async def process_video(
    video_file_id: int,
    background_tasks: BackgroundTasks,
    detect_persons: bool = True,
    detect_objects: bool = False,
    auto_create_zones: bool = True,
    frame_skip: int = 2,
    confidence_threshold: float = 0.5,
    db: AsyncSession = Depends(get_db)
):
    """Process video for AI detection and transaction generation"""
    try:
        # Get video file (async)
        stmt = select(VideoFile).where(VideoFile.id == video_file_id)
        result = await db.execute(stmt)
        video_file = result.scalar_one_or_none()
        
        if not video_file:
            raise HTTPException(404, f"Video file {video_file_id} not found")
        
        # Start processing in background (pass file info, not session)
        background_tasks.add_task(
            _process_video_background,
            video_file_id=video_file.id,
            video_path=video_file.file_path,
            vertical_type=video_file.vertical_type or "banking",
            auto_create_zones=auto_create_zones,
            detect_persons=detect_persons,
            detect_objects=detect_objects,
            frame_skip=frame_skip
        )
        
        return JSONResponse({
            "success": True,
            "message": "Video processing started",
            "video_file_id": video_file_id,
            "filename": video_file.filename
        })
        
    except Exception as e:
        log.error(f"Error starting video processing: {e}")
        raise HTTPException(500, f"Failed to start processing: {str(e)}")


@router.post("/api/analytics/videos/{video_file_id}/cancel")
async def cancel_processing(
    video_file_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Cancel video processing"""
    try:
        # Get video file
        stmt = select(VideoFile).where(VideoFile.id == video_file_id)
        result = await db.execute(stmt)
        video_file = result.scalar_one_or_none()
        
        if not video_file:
            raise HTTPException(404, f"Video file {video_file_id} not found")
        
        # Update status to cancelled
        video_file.status = ProcessingStatus.CANCELLED.value
        video_file.error_message = "Processing cancelled by user"
        await db.commit()
        
        log.info(f"Processing cancelled for video {video_file_id}: {video_file.filename}")
        
        return JSONResponse({
            "success": True,
            "message": "Processing cancelled",
            "video_file_id": video_file_id
        })
        
    except Exception as e:
        log.error(f"Error cancelling processing: {e}", exc_info=True)
        raise HTTPException(500, f"Failed to cancel processing: {str(e)}")


@router.post("/api/analytics/batch-process")
async def batch_process_videos(
    video_paths: List[str],
    background_tasks: BackgroundTasks,
    vertical_type: str = "banking",
    auto_create_zones: bool = True,
    detect_persons: bool = True,
    detect_objects: bool = False,
    frame_skip: int = 2,
    confidence_threshold: float = 0.5,
    db: AsyncSession = Depends(get_db)
):
    """
    Batch process multiple videos
    Useful for processing large video collections (e.g., 100GB of videos)
    """
    try:
        # Validate video paths
        valid_paths = []
        for path_str in video_paths:
            path = Path(path_str)
            if path.exists():
                valid_paths.append(path_str)
            else:
                log.warning(f"Video not found, skipping: {path_str}")
        
        if not valid_paths:
            raise HTTPException(400, "No valid video paths provided")
        
        # Start batch processing in background
        background_tasks.add_task(
            batch_processor.process_video_batch,
            db=db,
            video_paths=valid_paths,
            vertical_type=vertical_type,
            auto_create_zones=auto_create_zones,
            detect_persons=detect_persons,
            detect_objects=detect_objects,
            frame_skip=frame_skip,
            confidence_threshold=confidence_threshold
        )
        
        return JSONResponse({
            "success": True,
            "message": f"Batch processing started for {len(valid_paths)} videos",
            "total_videos": len(valid_paths)
        })
        
    except Exception as e:
        log.error(f"Error starting batch processing: {e}")
        raise HTTPException(500, f"Failed to start batch processing: {str(e)}")


@router.get("/api/analytics/videos/{video_file_id}/status")
async def get_video_status(video_file_id: int, db: AsyncSession = Depends(get_db)):
    """Get processing status of a video"""
    try:
        # Get video file (async)
        stmt = select(VideoFile).where(VideoFile.id == video_file_id)
        result = await db.execute(stmt)
        video_file = result.scalar_one_or_none()
        
        if not video_file:
            raise HTTPException(404, f"Video file {video_file_id} not found")
        
        # Get counts (async)
        det_stmt = select(func.count()).select_from(Detection).where(Detection.video_file_id == video_file_id)
        det_result = await db.execute(det_stmt)
        total_detections = det_result.scalar()
        
        evt_stmt = select(func.count()).select_from(TransactionEvent).where(TransactionEvent.video_file_id == video_file_id)
        evt_result = await db.execute(evt_stmt)
        total_events = evt_result.scalar()
        
        zone_stmt = select(func.count()).select_from(DetectionZone).where(DetectionZone.video_file_id == video_file_id)
        zone_result = await db.execute(zone_stmt)
        total_zones = zone_result.scalar()
        
        def get_status_str(status_val):
            """Convert status to string safely"""
            if status_val is None:
                return "pending"
            if isinstance(status_val, str):
                return status_val
            if hasattr(status_val, 'value'):
                return status_val.value
            return str(status_val)
        
        return JSONResponse({
            "success": True,
            "video": {
                "id": video_file.id,
                "filename": video_file.filename,
                "status": get_status_str(video_file.status),
                "progress": video_file.processing_progress,
                "duration": video_file.duration,
                "fps": video_file.fps,
                "resolution": {
                    "width": video_file.resolution_width,
                    "height": video_file.resolution_height
                },
                "vertical_type": video_file.vertical_type,
                "processing_started_at": video_file.processing_started_at.isoformat() if video_file.processing_started_at else None,
                "processing_completed_at": video_file.processing_completed_at.isoformat() if video_file.processing_completed_at else None,
                "error_message": video_file.error_message
            },
            "stats": {
                "total_zones": total_zones,
                "total_detections": total_detections,
                "total_events": total_events
            }
        })
        
    except Exception as e:
        log.error(f"Error getting video status: {e}")
        raise HTTPException(500, f"Failed to get video status: {str(e)}")


@router.get("/api/analytics/videos/{video_file_id}/events")
async def get_video_events(
    video_file_id: int,
    event_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get transaction events for a video"""
    try:
        # Build async query
        stmt = select(TransactionEvent).where(TransactionEvent.video_file_id == video_file_id)
        
        if event_type:
            stmt = stmt.where(TransactionEvent.event_type == event_type)
        
        stmt = stmt.order_by(TransactionEvent.event_timestamp)
        
        result = await db.execute(stmt)
        events = result.scalars().all()
        
        return JSONResponse({
            "success": True,
            "total_events": len(events),
            "events": [
                {
                    "id": e.id,
                    "timestamp": e.event_timestamp,
                    "event_type": e.event_type,
                    "zone_id": e.zone_id,
                    "person_track_id": e.person_track_id,
                    "dwell_time": e.dwell_time,
                    "transaction_id": e.transaction_id,
                    "confidence": e.confidence,
                    "is_validated": e.is_validated,
                    "is_exported": e.is_exported,
                    "transaction_data": e.transaction_data
                }
                for e in events
            ]
        })
        
    except Exception as e:
        log.error(f"Error getting video events: {e}")
        raise HTTPException(500, f"Failed to get video events: {str(e)}")


@router.post("/api/analytics/videos/{video_file_id}/export")
async def export_transactions(video_file_id: int, db: AsyncSession = Depends(get_db)):
    """Export transactions to .txt file (Searchlight format)"""
    try:
        from app.utils.settings import get_base_dir
        output_dir = get_base_dir() / "data" / "analytics_output"
        
        export_path = transaction_detector.export_transactions_to_text(
            db=db,
            video_file_id=video_file_id,
            output_dir=str(output_dir)
        )
        
        if not export_path:
            raise HTTPException(404, "No transactions found to export")
        
        return JSONResponse({
            "success": True,
            "message": "Transactions exported successfully",
            "export_path": export_path
        })
        
    except Exception as e:
        log.error(f"Error exporting transactions: {e}")
        raise HTTPException(500, f"Failed to export transactions: {str(e)}")


@router.get("/api/analytics/jobs")
async def list_jobs(db: AsyncSession = Depends(get_db)):
    """List all analytics jobs"""
    try:
        stmt = select(AnalyticsJob).order_by(AnalyticsJob.created_at.desc())
        result = await db.execute(stmt)
        jobs = result.scalars().all()
        
        return JSONResponse({
            "success": True,
            "jobs": [
                {
                    "id": j.id,
                    "name": j.job_name,
                    "type": j.job_type,
                    "status": j.status,
                    "progress": j.progress,
                    "total_videos": j.total_videos,
                    "processed_videos": j.processed_videos,
                    "total_detections": j.total_detections,
                    "total_events": j.total_events,
                    "created_at": j.created_at.isoformat() if j.created_at else None,
                    "started_at": j.started_at.isoformat() if j.started_at else None,
                    "completed_at": j.completed_at.isoformat() if j.completed_at else None
                }
                for j in jobs
            ]
        })
        
    except Exception as e:
        log.error(f"Error listing jobs: {e}")
        raise HTTPException(500, f"Failed to list jobs: {str(e)}")


@router.get("/api/analytics/videos")
async def list_videos(
    status: Optional[str] = None,
    vertical_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """List all registered videos"""
    try:
        from sqlalchemy import select
        
        # Build async query
        stmt = select(VideoFile)
        
        if status:
            stmt = stmt.where(VideoFile.status == status)
        if vertical_type:
            stmt = stmt.where(VideoFile.vertical_type == vertical_type)
        
        stmt = stmt.order_by(VideoFile.created_at.desc())
        
        result = await db.execute(stmt)
        videos = result.scalars().all()
        
        def get_status_str(status_val):
            """Convert status to string safely"""
            if status_val is None:
                return "pending"
            if isinstance(status_val, str):
                return status_val
            if hasattr(status_val, 'value'):
                return status_val.value
            return str(status_val)
        
        # Return plain list for JSON serialization
        return [
            {
                "id": v.id,
                "filename": v.filename,
                "file_path": v.file_path,
                "status": get_status_str(v.status),
                "progress": v.processing_progress,
                "vertical_type": v.vertical_type,
                "duration": v.duration,
                "fps": v.fps,
                "resolution": {
                    "width": v.resolution_width,
                    "height": v.resolution_height
                }
            }
            for v in videos
        ]
        
    except Exception as e:
        log.error(f"Error listing videos: {e}", exc_info=True)
        raise HTTPException(500, f"Failed to list videos: {str(e)}")


@router.get("/api/analytics/scan-videos/{vertical_type}")
async def scan_vertical_videos(
    vertical_type: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Scan vertical directory for available video files
    Returns list of videos found in data/verticals/{vertical}/videos/
    """
    try:
        from pathlib import Path
        from sqlalchemy import select
        
        # Get base path
        base_path = Path("data/verticals") / vertical_type / "videos"
        
        if not base_path.exists():
            return JSONResponse({
                "success": False,
                "message": f"Vertical directory not found: {base_path}",
                "videos": []
            })
        
        def get_status_str(status_val):
            """Convert status to string safely"""
            if status_val is None:
                return None
            if isinstance(status_val, str):
                return status_val
            if hasattr(status_val, 'value'):
                return status_val.value
            return str(status_val)
        
        # Scan for video files
        video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm']
        found_videos = []
        
        for video_file in base_path.iterdir():
            if video_file.is_file() and video_file.suffix.lower() in video_extensions:
                # Check if already registered (async query)
                stmt = select(VideoFile).where(VideoFile.file_path == str(video_file.absolute()))
                result = await db.execute(stmt)
                existing = result.scalar_one_or_none()
                
                found_videos.append({
                    "filename": video_file.name,
                    "file_path": str(video_file.absolute()),
                    "size": video_file.stat().st_size,
                    "size_mb": round(video_file.stat().st_size / (1024 * 1024), 2),
                    "registered": existing is not None,
                    "video_id": existing.id if existing else None,
                    "status": get_status_str(existing.status) if existing else None
                })
        
        # Sort by filename
        found_videos.sort(key=lambda x: x['filename'])
        
        return JSONResponse({
            "success": True,
            "vertical": vertical_type,
            "directory": str(base_path.absolute()),
            "videos": found_videos,
            "total_count": len(found_videos),
            "registered_count": sum(1 for v in found_videos if v['registered']),
            "unregistered_count": sum(1 for v in found_videos if not v['registered'])
        })
        
    except Exception as e:
        log.error(f"Error scanning vertical videos: {e}", exc_info=True)
        raise HTTPException(500, f"Failed to scan videos: {str(e)}")


@router.get("/api/analytics/videos/{video_file_id}/metadata")
async def get_video_metadata(video_file_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get AI-generated metadata for a processed video
    Used by Multi-Vertical Management to preview AI Sync transaction data
    """
    try:
        import json
        from pathlib import Path
        from app.utils.settings import get_base_dir
        
        # Get video file
        stmt = select(VideoFile).where(VideoFile.id == video_file_id)
        result = await db.execute(stmt)
        video_file = result.scalar_one_or_none()
        
        if not video_file:
            raise HTTPException(404, f"Video file {video_file_id} not found")
        
        # Check if video has been processed
        if video_file.status != ProcessingStatus.COMPLETED.value and video_file.status != "completed":
            raise HTTPException(400, f"Video has not been processed yet. Status: {video_file.status}")
        
        # Try to load metadata file
        metadata = None
        metadata_path = None
        
        # Method 1: Check if metadata_file_path is stored in database
        if video_file.metadata_file_path:
            metadata_path = Path(video_file.metadata_file_path)
            if metadata_path.exists():
                # Read in thread pool to avoid blocking
                import asyncio
                def read_metadata():
                    with open(metadata_path, 'r', encoding='utf-8') as f:
                        return json.load(f)
                
                metadata = await asyncio.to_thread(read_metadata)
                log.info(f"Loaded metadata from database path: {metadata_path}")
        
        # Method 2: Search in analytics_output/metadata directory
        if not metadata:
            metadata_dir = get_base_dir() / "data" / "analytics_output" / "metadata"
            if metadata_dir.exists():
                # Look for metadata files matching this video
                pattern = f"{video_file.vertical_type}_*_metadata.json"
                metadata_files = sorted(
                    metadata_dir.glob(pattern),
                    key=lambda p: p.stat().st_mtime,
                    reverse=True
                )
                
                for meta_file in metadata_files:
                    try:
                        # Read in thread pool to avoid blocking
                        import asyncio
                        def read_meta():
                            with open(meta_file, 'r', encoding='utf-8') as f:
                                return json.load(f)
                        
                        meta_data = await asyncio.to_thread(read_meta)
                        
                        # Check if this metadata belongs to our video
                        if meta_data.get("video_file", {}).get("id") == video_file_id:
                            metadata = meta_data
                            metadata_path = meta_file
                            log.info(f"Loaded metadata from search: {meta_file.name}")
                            break
                    except Exception as e:
                        log.warning(f"Failed to load {meta_file}: {e}")
        
        if not metadata:
            raise HTTPException(404, f"No metadata found for video {video_file_id}. Process video with AI first.")
        
        # Get zone and transaction counts
        zone_stmt = select(func.count()).select_from(DetectionZone).where(DetectionZone.video_file_id == video_file_id)
        zone_result = await db.execute(zone_stmt)
        zone_count = zone_result.scalar()
        
        evt_stmt = select(func.count()).select_from(TransactionEvent).where(TransactionEvent.video_file_id == video_file_id)
        evt_result = await db.execute(evt_stmt)
        transaction_count = evt_result.scalar()
        
        # Return metadata with additional stats
        return JSONResponse({
            "success": True,
            "metadata_file_path": str(metadata_path) if metadata_path else None,
            "video_file": {
                "id": video_file.id,
                "filename": video_file.filename,
                "file_path": video_file.file_path,
                "vertical_type": video_file.vertical_type,
                "duration": metadata.get("video_file", {}).get("duration", video_file.duration),
                "fps": metadata.get("video_file", {}).get("fps", video_file.fps),
                "resolution": metadata.get("video_file", {}).get("resolution", [video_file.resolution_width, video_file.resolution_height]),
                "terminal_id": metadata.get("video_file", {}).get("terminal_id", "TERMINAL01")
            },
            "transactions": metadata.get("transactions", []),
            "zones": metadata.get("zones", []),
            "statistics": {
                "total_zones": zone_count,
                "total_transactions": transaction_count,
                "total_detections": metadata.get("statistics", {}).get("total_detections", 0),
                "detection_summary": metadata.get("statistics", {}).get("detection_summary", {})
            }
        })
        
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error getting video metadata: {e}", exc_info=True)
        raise HTTPException(500, f"Failed to get video metadata: {str(e)}")
