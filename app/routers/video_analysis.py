"""
Video Analysis API Endpoints

Provides REST API for video analysis and auto-generation of transaction cues.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from pathlib import Path
from datetime import datetime
import asyncio

from app.services.video_analysis_engine import video_analysis_engine
from app.services.video_sync_manager import video_sync_manager, VideoMetadata
from app.services.video_staging_manager import VideoStagingManager
from app.utils.enhanced_logger import get_enhanced_logger

logger = get_enhanced_logger("video_analysis_api")
video_staging = VideoStagingManager()

router = APIRouter(prefix="/api/video-analysis", tags=["video-analysis"])

class AnalysisRequest(BaseModel):
    video_file: str
    vertical_type: Optional[str] = None
    max_duration: Optional[float] = None
    auto_save: bool = True

class AnalysisResult(BaseModel):
    success: bool
    video_file: str
    duration: float
    cues_detected: int
    sync_mode: str
    metadata: Optional[Dict[Any, Any]] = None
    message: str

class AnalysisProgress(BaseModel):
    video_file: str
    status: str  # "queued", "analyzing", "completed", "failed"
    progress: float  # 0.0 to 1.0
    message: str
    result: Optional[AnalysisResult] = None

# Track analysis progress
analysis_progress: Dict[str, AnalysisProgress] = {}

@router.post("/analyze", response_model=AnalysisResult)
async def analyze_video(request: AnalysisRequest):
    """
    Analyze a video file to automatically detect transaction moments
    """
    try:
        logger.info(f"Starting video analysis: {request.video_file}")
        
        # Check if video exists
        video_path = None
        
        # Try root videos directory first
        videos_dir = Path(__file__).parent.parent.parent / "videos"
        candidate_path = videos_dir / request.video_file
        if candidate_path.exists():
            video_path = candidate_path
        
        # Try verticals directory structure
        if not video_path:
            verticals_dir = Path(__file__).parent.parent.parent / "data" / "verticals"
            # Search all verticals for the video
            for vertical_folder in verticals_dir.glob("*/videos"):
                candidate_path = vertical_folder / request.video_file
                if candidate_path.exists():
                    video_path = candidate_path
                    break
        
        # Try exact path
        if not video_path:
            video_path = Path(request.video_file)
            if not video_path.exists():
                video_path = None
        
        if not video_path:
            raise HTTPException(
                status_code=404, 
                detail=f"Video file not found: {request.video_file}"
            )
        
        # Analyze the video
        metadata = video_analysis_engine.analyze_video(
            str(video_path), 
            request.max_duration
        )
        
        # Auto-save if requested
        saved = False
        if request.auto_save:
            saved = video_sync_manager.save_video_metadata(
                request.video_file,
                metadata,
                request.vertical_type
            )
        
        # Prepare result
        result = AnalysisResult(
            success=True,
            video_file=request.video_file,
            duration=metadata.duration,
            cues_detected=len(metadata.transaction_cues),
            sync_mode=metadata.sync_mode,
            metadata={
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
            },
            message=f"Analysis complete: {len(metadata.transaction_cues)} cues detected"
            + (f" and saved" if saved else "")
        )
        
        logger.info(f"Analysis completed for {request.video_file}: {len(metadata.transaction_cues)} cues")
        return result
        
    except Exception as e:
        logger.error(f"Error analyzing video {request.video_file}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze-people-count", response_model=AnalysisResult)
async def analyze_video_people_count(request: AnalysisRequest, people_threshold: int = 1):
    """
    Analyze video using people-count logic:
    - Start transaction when >people_threshold people present
    - Stop transaction when ≤people_threshold people remain
    - Each window = 1 transaction
    """
    try:
        logger.info(f"Starting people-count analysis: {request.video_file} (threshold: >{people_threshold})")
        
        # Find video path (same logic as regular analyze)
        video_path = None
        videos_dir = Path(__file__).parent.parent.parent / "videos"
        candidate_path = videos_dir / request.video_file
        if candidate_path.exists():
            video_path = candidate_path
        
        if not video_path:
            verticals_dir = Path(__file__).parent.parent.parent / "data" / "verticals"
            for vertical_folder in verticals_dir.glob("*/videos"):
                candidate_path = vertical_folder / request.video_file
                if candidate_path.exists():
                    video_path = candidate_path
                    break
        
        if not video_path:
            video_path = Path(request.video_file)
            if not video_path.exists():
                video_path = None
        
        if not video_path:
            raise HTTPException(status_code=404, detail=f"Video file not found: {request.video_file}")
        
        # Analyze with people-count method
        metadata = video_analysis_engine.analyze_video_people_count(
            str(video_path),
            request.max_duration,
            people_threshold=people_threshold
        )
        
        # Auto-save if requested
        saved = False
        if request.auto_save:
            saved = video_sync_manager.save_video_metadata(
                request.video_file,
                metadata,
                request.vertical_type
            )
        
        result = AnalysisResult(
            success=True,
            video_file=request.video_file,
            duration=metadata.duration,
            cues_detected=len(metadata.transaction_cues),
            sync_mode=metadata.sync_mode,
            metadata={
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
            },
            message=f"People-count analysis complete: {len(metadata.transaction_cues)} transactions detected"
            + (f" and saved" if saved else "")
        )
        
        logger.info(f"People-count analysis completed: {len(metadata.transaction_cues)} transactions")
        return result
        
    except Exception as e:
        logger.error(f"Error in people-count analysis {request.video_file}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze-async", response_model=Dict[str, str])
async def analyze_video_async(request: AnalysisRequest, background_tasks: BackgroundTasks):
    """
    Start video analysis in the background
    """
    
    # Create progress tracker
    progress = AnalysisProgress(
        video_file=request.video_file,
        status="queued",
        progress=0.0,
        message="Analysis queued"
    )
    
    analysis_progress[request.video_file] = progress
    
    # Start background analysis
    background_tasks.add_task(
        _background_analysis_task,
        request.video_file,
        request.vertical_type,
        request.max_duration,
        request.auto_save
    )
    
    return {
        "message": f"Analysis started for {request.video_file}",
        "video_file": request.video_file,
        "status": "queued"
    }

@router.get("/progress/{video_file}", response_model=AnalysisProgress)
async def get_analysis_progress(video_file: str):
    """
    Get the progress of a video analysis
    """
    
    if video_file not in analysis_progress:
        raise HTTPException(
            status_code=404,
            detail=f"No analysis found for video: {video_file}"
        )
    
    return analysis_progress[video_file]

@router.get("/progress", response_model=List[AnalysisProgress])
async def get_all_analysis_progress():
    """
    Get progress of all video analyses
    """
    return list(analysis_progress.values())

@router.delete("/progress/{video_file}")
async def clear_analysis_progress(video_file: str):
    """
    Clear analysis progress for a specific video
    """
    
    if video_file in analysis_progress:
        del analysis_progress[video_file]
        return {"message": f"Progress cleared for {video_file}"}
    else:
        raise HTTPException(
            status_code=404,
            detail=f"No analysis found for video: {video_file}"
        )

@router.post("/batch-analyze")
async def batch_analyze_videos(
    video_files: List[str],
    vertical_type: Optional[str] = None,
    max_duration: Optional[float] = None,
    auto_save: bool = True,
    background_tasks: BackgroundTasks = None
):
    """
    Analyze multiple videos in batch
    """
    
    if not video_files:
        raise HTTPException(status_code=400, detail="No video files provided")
    
    results = []
    
    for video_file in video_files:
        try:
            # Create analysis request
            request = AnalysisRequest(
                video_file=video_file,
                vertical_type=vertical_type,
                max_duration=max_duration,
                auto_save=auto_save
            )
            
            if background_tasks:
                # Async analysis
                progress = AnalysisProgress(
                    video_file=video_file,
                    status="queued",
                    progress=0.0,
                    message="Batch analysis queued"
                )
                analysis_progress[video_file] = progress
                
                background_tasks.add_task(
                    _background_analysis_task,
                    video_file,
                    vertical_type,
                    max_duration,
                    auto_save
                )
                
                results.append({
                    "video_file": video_file,
                    "status": "queued"
                })
            else:
                # Synchronous analysis
                result = await analyze_video(request)
                results.append(result.dict())
                
        except Exception as e:
            logger.error(f"Error in batch analysis for {video_file}: {e}")
            results.append({
                "video_file": video_file,
                "status": "failed",
                "error": str(e)
            })
    
    return {
        "message": f"Batch analysis {'started' if background_tasks else 'completed'} for {len(video_files)} videos",
        "results": results
    }

@router.post("/bulk-upload-analyze")
async def bulk_upload_and_analyze(
    vertical_type: str,
    background_tasks: BackgroundTasks,
    files: List[bytes] = None
):
    """
    Upload multiple videos and analyze them in bulk
    Note: For file uploads, use multipart/form-data
    This endpoint queues all videos for background analysis
    """
    
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    
    # Get the vertical's videos directory
    verticals_dir = Path(__file__).parent.parent.parent / "data" / "verticals"
    vertical_videos_dir = verticals_dir / vertical_type / "videos"
    
    if not vertical_videos_dir.exists():
        vertical_videos_dir.mkdir(parents=True, exist_ok=True)
    
    uploaded_files = []
    queued_analyses = []
    
    for i, file_content in enumerate(files):
        try:
            # Generate filename (you may want to extract from multipart data)
            filename = f"uploaded_video_{i}_{int(asyncio.get_event_loop().time())}.mp4"
            file_path = vertical_videos_dir / filename
            
            # Save file
            with open(file_path, 'wb') as f:
                f.write(file_content)
            
            uploaded_files.append(filename)
            
            # Queue for analysis
            progress = AnalysisProgress(
                video_file=filename,
                status="queued",
                progress=0.0,
                message="Queued for bulk analysis"
            )
            analysis_progress[filename] = progress
            
            background_tasks.add_task(
                _background_analysis_task,
                filename,
                vertical_type,
                None,  # No max duration limit
                True   # Auto-save metadata
            )
            
            queued_analyses.append({
                "filename": filename,
                "status": "queued"
            })
            
        except Exception as e:
            logger.error(f"Error uploading file {i}: {e}")
            queued_analyses.append({
                "filename": f"file_{i}",
                "status": "failed",
                "error": str(e)
            })
    
    return {
        "message": f"Uploaded and queued {len(uploaded_files)} videos for analysis",
        "uploaded": uploaded_files,
        "analyses": queued_analyses
    }

@router.get("/capabilities")
async def get_analysis_capabilities():
    """
    Get information about video analysis capabilities
    """
    
    return {
        "supported_formats": [".mp4", ".avi", ".mov", ".mkv", ".webm"],
        "detection_methods": [
            "motion_detection",
            "scene_change_detection", 
            "activity_peaks",
            "temporal_analysis"
        ],
        "max_recommended_duration": 600.0,  # 10 minutes
        "min_cue_separation": 5.0,
        "confidence_threshold": 0.6,
        "features": {
            "auto_transaction_typing": True,
            "payment_method_suggestion": True,
            "activity_grouping": True,
            "temporal_optimization": True
        }
    }

@router.get("/videos/{vertical_type}")
async def list_videos_for_vertical(vertical_type: str):
    """
    List all available videos for a specific vertical
    """
    try:
        # Get the vertical's videos directory
        verticals_dir = Path(__file__).parent.parent.parent / "data" / "verticals"
        vertical_videos_dir = verticals_dir / vertical_type / "videos"
        
        if not vertical_videos_dir.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Vertical '{vertical_type}' not found or has no videos directory"
            )
        
        # Get all video files
        video_files = []
        for video_path in sorted(vertical_videos_dir.glob("*")):
            if video_path.is_file() and video_path.suffix.lower() in [".mp4", ".avi", ".mov", ".mkv", ".webm"]:
                video_files.append({
                    "name": video_path.name,
                    "size": video_path.stat().st_size,
                    "path": str(video_path.relative_to(verticals_dir))
                })
        
        return {
            "vertical_type": vertical_type,
            "video_count": len(video_files),
            "videos": video_files
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing videos for vertical {vertical_type}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/test-analysis")
async def test_analysis_on_sample():
    """
    Test the analysis engine on a sample video (for debugging)
    """
    
    # Look for any sample video in the videos directory
    videos_dir = Path(__file__).parent.parent.parent / "videos"
    
    sample_videos = list(videos_dir.glob("*.mp4")) + list(videos_dir.glob("*.avi"))
    
    if not sample_videos:
        raise HTTPException(
            status_code=404,
            detail="No sample videos found in videos directory"
        )
    
    # Use the first available video
    sample_video = sample_videos[0]
    
    try:
        # Analyze just the first 30 seconds for testing
        metadata = video_analysis_engine.analyze_video(str(sample_video), max_duration=30.0)
        
        return {
            "success": True,
            "sample_video": sample_video.name,
            "duration_analyzed": 30.0,
            "cues_detected": len(metadata.transaction_cues),
            "sync_mode": metadata.sync_mode,
            "cues": [
                {
                    "timestamp": cue.timestamp,
                    "transaction_type": cue.transaction_type,
                    "payment_method": cue.payment_method,
                    "description": cue.description
                } for cue in metadata.transaction_cues
            ],
            "message": "Test analysis completed successfully"
        }
        
    except Exception as e:
        logger.error(f"Test analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Test analysis failed: {e}")

async def _background_analysis_task(video_file: str, vertical_type: Optional[str],
                                  max_duration: Optional[float], auto_save: bool):
    """
    Enhanced background task with proper progress tracking
    """
    
    try:
        # Initialize progress
        analysis_progress[video_file] = AnalysisProgress(
            video_file=video_file,
            status="analyzing",
            progress=0.0,
            message="Starting analysis..."
        )
        
        # Find video path
        analysis_progress[video_file].progress = 0.05
        analysis_progress[video_file].message = "Finding video file..."
        
        video_path = None

        # Try staging directories first (raw and analyzed)
        staging_dir = Path(__file__).parent.parent.parent / "data" / "video_staging"
        for subdir in ["raw", "analyzed"]:
            candidate_path = staging_dir / subdir / video_file
            if candidate_path.exists():
                video_path = candidate_path
                break

        # Try root videos directory
        if not video_path:
            videos_dir = Path(__file__).parent.parent.parent / "videos"
            candidate_path = videos_dir / video_file
            if candidate_path.exists():
                video_path = candidate_path

        # Try verticals directory structure
        if not video_path:
            verticals_dir = Path(__file__).parent.parent.parent / "data" / "verticals"
            for vertical_folder in verticals_dir.glob("*/videos"):
                candidate_path = vertical_folder / video_file
                if candidate_path.exists():
                    video_path = candidate_path
                    break

        # Try exact path
        if not video_path:
            video_path = Path(video_file)
            if not video_path.exists():
                video_path = None

        if not video_path:
            raise FileNotFoundError(f"Video file not found: {video_file}")
        
        # Update progress
        analysis_progress[video_file].progress = 0.10
        analysis_progress[video_file].message = "Loading video..."
        
        # Define thread-safe progress callback
        def on_progress(percent, message):
            """Thread-safe progress update"""
            try:
                if video_file in analysis_progress:
                    # Convert percent to 0-1 range if needed
                    progress_value = percent / 100.0 if percent > 1 else percent
                    analysis_progress[video_file].progress = progress_value
                    analysis_progress[video_file].message = message
                    logger.debug(f"Progress update: {progress_value*100:.1f}% - {message}")
            except Exception as e:
                logger.error(f"Progress callback error: {e}")
        
        # Run analysis in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        
        metadata = await loop.run_in_executor(
            None,  # Use default thread pool
            lambda: video_analysis_engine.analyze_video(
                str(video_path), 
                max_duration,
                progress_callback=on_progress
            )
        )
        
        # Update progress
        if video_file in analysis_progress:
            analysis_progress[video_file].progress = 0.85
            analysis_progress[video_file].message = "Processing results..."
        
        # Auto-save if requested
        saved = False
        if auto_save:
            analysis_progress[video_file].progress = 0.90
            analysis_progress[video_file].message = "Saving metadata..."

            # Save metadata to staging (move from raw to analyzed)
            try:
                metadata_dict = {
                    "video_file": metadata.video_file,
                    "duration": metadata.duration,
                    "fps": metadata.fps,
                    "sync_mode": metadata.sync_mode,
                    "description": metadata.description,
                    "random_interval": metadata.random_interval,
                    "cue_count": len(metadata.transaction_cues),
                    "quality_score": 0.85,  # TODO: Calculate quality
                    "analyzed_at": datetime.now().isoformat(),
                    "transaction_cues": [
                        {
                            "timestamp": cue.timestamp,
                            "transaction_type": cue.transaction_type,
                            "payment_method": cue.payment_method,
                            "description": cue.description
                        } for cue in metadata.transaction_cues
                    ]
                }
                
                # Move to analyzed folder with metadata
                video_staging.move_to_analyzed(video_file, metadata_dict)
                saved = True
                
            except Exception as e:
                logger.error(f"Failed to move video to analyzed: {e}")
                # Fall back to old save method
                saved = video_sync_manager.save_video_metadata(
                    video_file,
                    metadata,
                    vertical_type
                )
        
        # Create result
        result = AnalysisResult(
            success=True,
            video_file=video_file,
            duration=metadata.duration,
            cues_detected=len(metadata.transaction_cues),
            sync_mode=metadata.sync_mode,
            metadata={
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
            },
            message=f"Analysis complete: {len(metadata.transaction_cues)} cues detected"
            + (f" and saved" if saved else "")
        )
        
        # Mark complete
        analysis_progress[video_file].status = "completed"
        analysis_progress[video_file].progress = 1.0
        analysis_progress[video_file].message = "Complete!"
        analysis_progress[video_file].result = result
        
        logger.info(f"Analysis completed: {video_file} - {len(metadata.transaction_cues)} cues")
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}", exc_info=True)
        if video_file in analysis_progress:
            analysis_progress[video_file].status = "failed"
            analysis_progress[video_file].progress = 0.0
            analysis_progress[video_file].message = f"Analysis failed: {str(e)}"