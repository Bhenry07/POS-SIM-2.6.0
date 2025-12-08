"""
Vertical Control API - Advanced stream and transaction management
This API provides independent control over Banking, QSR, and Retail verticals
while keeping your existing automation system intact.
"""

from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from typing import Dict, Any, List
import json
import os
from pathlib import Path
from app.services.vertical_manager import vertical_manager
from app.services.rtsp_streamer import rtsp_manager
from app.services.vertical_feed_manager import vertical_feed_manager
from app.utils.enhanced_logger import get_enhanced_logger

router = APIRouter()
logger = get_enhanced_logger("vertical_control")

# Store for active vertical sessions
active_verticals: Dict[str, Dict] = {}

@router.post("/api/verticals/{vertical_type}/streams/start")
async def start_vertical_streams(vertical_type: str, config: Dict[str, Any] = None):
    """Start all RTSP streams for a vertical based on terminal configuration"""
    try:
        # Load the vertical configuration
        vertical_config = vertical_manager.load_vertical_config(vertical_type)
        if not vertical_config:
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        # Extract stream configuration from request or use automation settings
        stream_config = config or {}
        use_automation_video = stream_config.get("use_automation_video", True)
        default_video = stream_config.get("default_video")
        
        # Get available videos for this vertical
        videos_dir = vertical_manager.verticals_dir / vertical_type / "videos"
        available_vertical_videos = []
        if videos_dir.exists():
            available_vertical_videos = [f.name for f in videos_dir.iterdir() if f.is_file()]
        
        # Get global videos as fallback
        global_videos = rtsp_manager.list_videos()
        
        # Choose default video if not specified
        if not default_video:
            if hasattr(vertical_config, 'automation_settings') and vertical_config.automation_settings:
                default_video = vertical_config.automation_settings.get('video_file')
            if not default_video and available_vertical_videos:
                default_video = available_vertical_videos[0]
            elif not default_video and global_videos:
                default_video = global_videos[0]
        
        if not default_video:
            raise HTTPException(400, f"No videos available for {vertical_type}")
        
        # Collect all terminals and their RTSP URLs
        streams_to_start = []
        terminals_info = []
        
        for site in vertical_config.sites:
            for terminal in site.terminals:
                # Determine video file for this terminal
                video_file = None
                
                # Priority 1: Terminal-specific video (if configured)
                if hasattr(terminal, 'video_file') and terminal.video_file:
                    if terminal.video_file in available_vertical_videos:
                        video_file = str(videos_dir / terminal.video_file)
                    elif terminal.video_file in global_videos:
                        video_file = terminal.video_file
                
                # Priority 2: Default video
                if not video_file:
                    if default_video in available_vertical_videos:
                        video_file = str(videos_dir / default_video)
                    elif default_video in global_videos:
                        video_file = default_video
                
                if not video_file:
                    logger.warning(f"No video file found for terminal {terminal.terminal_id}")
                    continue
                
                # Add to streams to start
                streams_to_start.append({
                    "terminal_id": terminal.terminal_id,
                    "rtsp_url": terminal.rtsp_url,
                    "video_file": video_file,
                    "operator": getattr(terminal, 'operator_name', 'Unknown'),
                    "site_id": site.site_id,
                    "terminal_type": getattr(terminal, 'terminal_type', 'POS')
                })
                
                terminals_info.append({
                    "terminal_id": terminal.terminal_id,
                    "site_id": site.site_id,
                    "operator": getattr(terminal, 'operator_name', 'Unknown'),
                    "rtsp_url": terminal.rtsp_url
                })
        
        if not streams_to_start:
            raise HTTPException(400, f"No valid terminals found for {vertical_type}")
        
        # Start all streams
        results = []
        successful_streams = 0
        
        for stream_info in streams_to_start:
            try:
                result = rtsp_manager.start_stream(
                    video=stream_info["video_file"],
                    url=stream_info["rtsp_url"]
                )
                result["terminal_id"] = stream_info["terminal_id"]
                result["site_id"] = stream_info["site_id"]
                result["operator"] = stream_info["operator"]
                results.append(result)
                
                if result.get("status") == "started":
                    successful_streams += 1
                    logger.info(f"Started stream for {stream_info['terminal_id']}: {stream_info['rtsp_url']}")
                else:
                    logger.warning(f"Failed to start stream for {stream_info['terminal_id']}: {result}")
                    
            except Exception as e:
                logger.error(f"Error starting stream for {stream_info['terminal_id']}: {e}")
                results.append({
                    "terminal_id": stream_info["terminal_id"],
                    "status": "error",
                    "error": str(e)
                })
        
        # Store vertical session info
        active_verticals[vertical_type] = {
            "active": True,
            "started_at": "now",
            "total_streams": len(streams_to_start),
            "successful_streams": successful_streams,
            "terminals": terminals_info,
            "default_video": default_video
        }
        
        return JSONResponse({
            "success": True,
            "message": f"Started {successful_streams}/{len(streams_to_start)} streams for {vertical_type}",
            "vertical_type": vertical_type,
            "chain_name": vertical_config.chain_name,
            "streams_started": successful_streams,
            "total_streams": len(streams_to_start),
            "default_video": default_video,
            "results": results
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting vertical streams: {e}")
        raise HTTPException(500, f"Failed to start streams for {vertical_type}: {str(e)}")

@router.post("/api/verticals/{vertical_type}/streams/stop")
async def stop_vertical_streams(vertical_type: str):
    """Stop all RTSP streams for a vertical"""
    try:
        # Load the vertical configuration to get terminal URLs
        vertical_config = vertical_manager.load_vertical_config(vertical_type)
        if not vertical_config:
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        # Collect all RTSP URLs for this vertical
        rtsp_urls = []
        for site in vertical_config.sites:
            for terminal in site.terminals:
                rtsp_urls.append(terminal.rtsp_url)
        
        # Stop all streams
        results = []
        stopped_streams = 0
        
        for url in rtsp_urls:
            try:
                result = rtsp_manager.stop_stream(url)
                results.append(result)
                
                if result.get("status") == "stopped":
                    stopped_streams += 1
                    logger.info(f"Stopped stream: {url}")
                    
            except Exception as e:
                logger.error(f"Error stopping stream {url}: {e}")
                results.append({
                    "url": url,
                    "status": "error", 
                    "error": str(e)
                })
        
        # Remove from active verticals
        if vertical_type in active_verticals:
            del active_verticals[vertical_type]
        
        return JSONResponse({
            "success": True,
            "message": f"Stopped {stopped_streams}/{len(rtsp_urls)} streams for {vertical_type}",
            "vertical_type": vertical_type,
            "streams_stopped": stopped_streams,
            "total_streams": len(rtsp_urls),
            "results": results
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error stopping vertical streams: {e}")
        raise HTTPException(500, f"Failed to stop streams for {vertical_type}: {str(e)}")

@router.get("/api/verticals/{vertical_type}/streams/status")
async def get_vertical_stream_status(vertical_type: str):
    """Get current stream status for a vertical"""
    try:
        # Load the vertical configuration
        vertical_config = vertical_manager.load_vertical_config(vertical_type)
        if not vertical_config:
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        # Get current running streams - run in executor to avoid blocking
        import asyncio
        loop = asyncio.get_event_loop()
        active_streams = await loop.run_in_executor(None, rtsp_manager.list_streams)
        active_urls = {stream['url'] for stream in active_streams}
        
        # Check status of each terminal
        terminal_status = []
        total_terminals = 0
        active_terminals = 0
        
        for site in vertical_config.sites:
            for terminal in site.terminals:
                total_terminals += 1
                is_streaming = terminal.rtsp_url in active_urls
                if is_streaming:
                    active_terminals += 1
                    
                # Find the video being used
                current_video = None
                if is_streaming:
                    for stream in active_streams:
                        if stream['url'] == terminal.rtsp_url:
                            current_video = stream.get('video')
                            break
                
                terminal_status.append({
                    "terminal_id": terminal.terminal_id,
                    "site_id": site.site_id,
                    "operator": getattr(terminal, 'operator_name', 'Unknown'),
                    "rtsp_url": terminal.rtsp_url,
                    "is_streaming": is_streaming,
                    "current_video": current_video,
                    "terminal_type": getattr(terminal, 'terminal_type', 'POS')
                })
        
        return JSONResponse({
            "success": True,
            "vertical_type": vertical_type,
            "chain_name": vertical_config.chain_name,
            "total_terminals": total_terminals,
            "active_streams": active_terminals,
            "terminal_status": terminal_status,
            "is_active": vertical_type in active_verticals
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting vertical stream status: {e}")
        raise HTTPException(500, f"Failed to get stream status for {vertical_type}: {str(e)}")

@router.post("/automation/start-vertical")
async def start_vertical_automation(request: Dict[str, Any]):
    """Start automation for a specific vertical"""
    try:
        vertical = request.get("vertical")
        frequency = request.get("frequency", 30)
        items_per_transaction = request.get("itemsPerTransaction", 3)
        
        if not vertical:
            raise HTTPException(status_code=400, detail="Vertical type required")
        
        # Load vertical configuration
        config = vertical_manager.load_vertical_config(vertical)
        if not config:
            raise HTTPException(404, f"Vertical {vertical} not found")
        
        # Start using the vertical feed manager
        config_dict = config.dict() if hasattr(config, 'dict') else config
        if hasattr(config, 'automation_settings'):
            config_dict['automation_settings'] = config.automation_settings
        
        result = await vertical_feed_manager.start_vertical_feed(vertical, config_dict)
        
        if result["success"]:
            active_verticals[vertical] = {
                "active": True,
                "frequency": frequency,
                "items_per_transaction": items_per_transaction,
                "start_time": "now",
                "type": "automation"
            }
        
        return JSONResponse(result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/automation/stop-vertical/{vertical}")
async def stop_vertical_automation(vertical: str):
    """Stop automation for a specific vertical"""
    try:
        result = await vertical_feed_manager.stop_vertical_feed(vertical)
        
        if vertical in active_verticals:
            del active_verticals[vertical]
        
        return JSONResponse(result)
        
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

@router.post("/api/verticals/{vertical_type}/videos/upload")
async def upload_video_to_vertical(
    vertical_type: str,
    file: UploadFile = File(...)
):
    """Upload video files to a specific vertical's video folder"""
    try:
        from pathlib import Path
        import shutil
        
        # Validate vertical type
        valid_verticals = ["banking", "qsr", "retail"]
        if vertical_type not in valid_verticals:
            raise HTTPException(status_code=400, detail=f"Invalid vertical type. Must be one of: {valid_verticals}")
        
        # Validate file type
        if not file.content_type or not file.content_type.startswith("video/"):
            raise HTTPException(status_code=400, detail="File must be a video")
        
        # Create vertical videos directory if it doesn't exist
        base_dir = Path("data/verticals") / vertical_type / "videos"
        base_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate safe filename
        safe_filename = file.filename.replace(" ", "_")
        file_path = base_dir / safe_filename
        
        # Check if file already exists
        if file_path.exists():
            # Add timestamp to make unique
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name_parts = safe_filename.rsplit(".", 1)
            if len(name_parts) == 2:
                safe_filename = f"{name_parts[0]}_{timestamp}.{name_parts[1]}"
            else:
                safe_filename = f"{safe_filename}_{timestamp}"
            file_path = base_dir / safe_filename
        
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"Video uploaded to {vertical_type}: {safe_filename} ({file.size} bytes)")
        
        return JSONResponse({
            "success": True,
            "message": f"Video uploaded successfully to {vertical_type}",
            "filename": safe_filename,
            "size": file.size,
            "path": str(file_path)
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading video to {vertical_type}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/rtsp/streams/status")
async def get_rtsp_status():
    """Get current RTSP stream status across all verticals"""
    try:
        # Get all currently running streams
        active_streams = rtsp_manager.list_streams()
        
        # Organize by vertical type (if we can determine it)
        stream_status = {
            "total_active": len(active_streams),
            "streams": active_streams,
            "by_vertical": {}
        }
        
        # Try to match streams to verticals
        for vertical_type in ["banking", "qsr", "retail"]:
            try:
                vertical_config = vertical_manager.load_vertical_config(vertical_type)
                if vertical_config:
                    vertical_urls = []
                    for site in vertical_config.sites:
                        for terminal in site.terminals:
                            vertical_urls.append(terminal.rtsp_url)
                    
                    # Find which of these URLs are currently streaming
                    active_for_vertical = [
                        stream for stream in active_streams 
                        if stream['url'] in vertical_urls
                    ]
                    
                    stream_status["by_vertical"][vertical_type] = {
                        "total_configured": len(vertical_urls),
                        "currently_active": len(active_for_vertical),
                        "active_streams": active_for_vertical
                    }
            except Exception:
                # Vertical doesn't exist or error loading
                stream_status["by_vertical"][vertical_type] = {
                    "total_configured": 0,
                    "currently_active": 0,
                    "active_streams": []
                }
        
        return JSONResponse({
            "success": True,
            **stream_status
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/vertical-control/status")
async def get_vertical_control_status():
    """Get overall vertical control status"""
    try:
        # Get current stream counts
        total_streams = len(rtsp_manager.list_streams())
        
        # Get feed manager status
        feed_status = vertical_feed_manager.get_all_active_feeds()
        
        return JSONResponse({
            "active_verticals": active_verticals,
            "feed_manager_status": feed_status,
            "total_streams": total_streams,
            "total_transactions": sum(v.get("transactions_sent", 0) for v in active_verticals.values())
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/api/verticals/active")
async def get_active_vertical():
    """Get the currently active vertical simulator"""
    try:
        if not active_verticals:
            return JSONResponse({
                "success": True,
                "active": False,
                "vertical_type": None,
                "chain_name": None,
                "started_at": None,
                "transactions_sent": 0
            })
        
        # Get the first active vertical (in a real multi-vertical scenario, 
        # you might want to track which one is "primary")
        vertical_type = list(active_verticals.keys())[0]
        vertical_info = active_verticals[vertical_type]
        
        # Load config to get chain name
        vertical_config = vertical_manager.load_vertical_config(vertical_type)
        chain_name = vertical_config.chain_name if vertical_config else vertical_type
        
        return JSONResponse({
            "success": True,
            "active": True,
            "vertical_type": vertical_type,
            "chain_name": chain_name,
            "started_at": vertical_info.get("started_at"),
            "transactions_sent": vertical_info.get("transactions_sent", 0),
            "active_streams": vertical_info.get("active_streams", 0)
        })
        
    except Exception as e:
        logger.error(f"Error getting active vertical: {e}")
        raise HTTPException(status_code=500, detail=str(e))