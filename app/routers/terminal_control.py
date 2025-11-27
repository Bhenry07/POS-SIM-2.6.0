"""
Terminal Control API - Unified control for individual terminals
Start/stop RTSP stream + transaction feed together in one action
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from typing import Dict, Any
import time
from app.services.rtsp_streamer import rtsp_manager
from app.services.video_sync_manager import video_sync_manager
from app.services.vertical_manager import vertical_manager
from app.utils.enhanced_logger import get_enhanced_logger
from pathlib import Path

router = APIRouter()
logger = get_enhanced_logger("terminal_control")

@router.post("/api/terminals/{vertical_type}/{terminal_id}/start")
async def start_terminal(vertical_type: str, terminal_id: str):
    """
    Start BOTH RTSP stream and transaction feed for a single terminal
    
    This is the unified "one button" approach - starts everything together
    and syncs them to the same timestamp.
    """
    try:
        # Load vertical config to get terminal details
        vertical_config = vertical_manager.load_vertical_config(vertical_type)
        if not vertical_config:
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        # Find the specific terminal
        terminal = None
        for site in vertical_config.sites:
            for term in site.terminals:
                if term.terminal_id == terminal_id:
                    terminal = term
                    break
            if terminal:
                break
        
        if not terminal:
            raise HTTPException(404, f"Terminal {terminal_id} not found in {vertical_type}")
        
        # Get video file for this terminal
        video_file = terminal.video_file if hasattr(terminal, 'video_file') and terminal.video_file else None
        
        # Fallback to vertical default if terminal doesn't have specific video
        if not video_file:
            if hasattr(vertical_config, 'automation_settings'):
                video_file = vertical_config.automation_settings.get('video_file')
        
        if not video_file:
            raise HTTPException(400, f"No video file configured for terminal {terminal_id}")
        
        # Build absolute path to video file - check multiple locations
        video_path = None
        
        # Try vertical-specific videos directory first
        vertical_video_path = Path(f"data/verticals/{vertical_type}/videos/{video_file}")
        if vertical_video_path.exists():
            video_path = vertical_video_path.resolve()
        else:
            # Try global videos directory
            global_video_path = Path(f"data/videos/{video_file}")
            if global_video_path.exists():
                video_path = global_video_path.resolve()
            else:
                # Try relative to current directory
                relative_path = Path(video_file)
                if relative_path.exists():
                    video_path = relative_path.resolve()
        
        if not video_path:
            raise HTTPException(404, f"Video file not found: {video_file} (checked vertical videos, global videos, and relative path)")
        
        rtsp_url = terminal.rtsp_url
        
        # Check transaction mode
        transaction_mode = "random"
        if hasattr(terminal, 'transaction_mode'):
            transaction_mode = terminal.transaction_mode
        elif hasattr(vertical_config, 'transaction_control'):
            transaction_mode = vertical_config.transaction_control.get('transaction_mode', 'random')
        
        logger.info(f"Starting terminal {terminal_id}: video={video_file}, mode={transaction_mode}")
        
        # Step 1: Start RTSP stream with ABSOLUTE path
        logger.info(f"Attempting to start RTSP stream: {rtsp_url} with video {video_path.absolute()}")
        rtsp_result = rtsp_manager.start_stream(str(video_path.absolute()), rtsp_url)
        logger.info(f"RTSP start result for {terminal_id}: {rtsp_result}")
        
        if rtsp_result.get('status') not in ['started', 'already_running']:
            error_msg = f"Failed to start RTSP stream: {rtsp_result.get('error', rtsp_result)}"
            logger.error(f"RTSP stream failed for {terminal_id}: {error_msg}")
            raise HTTPException(400, error_msg)
        
        # Record the exact start time
        start_timestamp = time.time()
        
        # Step 2: Start transaction feed
        transaction_result = None
        
        # Start synchronized feed for BOTH ai_sync and random modes
        # Pass terminal's transaction_mode to respect terminal config
        sync_result = await video_sync_manager.start_synchronized_feed(
            rtsp_url=rtsp_url,
            video_path=video_file,
            terminals=[terminal_id],
            vertical_type=vertical_type,
            sync_offset_seconds=0.0,
            terminal_transaction_mode=transaction_mode
        )
        
        if sync_result.get("success"):
            transaction_result = {
                "success": True,
                "mode": transaction_mode,
                "cue_count": sync_result.get("cue_count", 0) if transaction_mode == "ai_sync" else 0,
                "sync_mode": sync_result.get("sync_mode", transaction_mode)
            }
        else:
            # RTSP started but transactions failed
            transaction_result = {
                "success": False,
                "mode": transaction_mode,
                "error": sync_result.get("error")
            }
        
        return JSONResponse({
            "success": True,
            "message": f"Started terminal {terminal_id}",
            "terminal_id": terminal_id,
            "vertical_type": vertical_type,
            "rtsp_url": rtsp_url,
            "video_file": video_file,
            "transaction_mode": transaction_mode,
            "start_timestamp": start_timestamp,
            "rtsp": {
                "status": rtsp_result.get('status'),
                "url": rtsp_url
            },
            "transactions": transaction_result
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting terminal {terminal_id}: {e}", exc_info=True)
        raise HTTPException(500, f"Failed to start terminal: {str(e)}")


@router.post("/api/terminals/{vertical_type}/{terminal_id}/stop")
async def stop_terminal(vertical_type: str, terminal_id: str):
    """
    Stop BOTH RTSP stream and transaction feed for a single terminal
    """
    try:
        # Load vertical config to get terminal details
        vertical_config = vertical_manager.load_vertical_config(vertical_type)
        if not vertical_config:
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        # Find the specific terminal
        terminal = None
        for site in vertical_config.sites:
            for term in site.terminals:
                if term.terminal_id == terminal_id:
                    terminal = term
                    break
            if terminal:
                break
        
        if not terminal:
            raise HTTPException(404, f"Terminal {terminal_id} not found")
        
        rtsp_url = terminal.rtsp_url
        
        # Step 1: Stop RTSP stream
        rtsp_result = rtsp_manager.stop_stream(rtsp_url)
        
        # Step 2: Stop transaction feed
        transaction_result = await video_sync_manager.stop_synchronized_feed(rtsp_url)
        
        return JSONResponse({
            "success": True,
            "message": f"Stopped terminal {terminal_id}",
            "terminal_id": terminal_id,
            "rtsp": rtsp_result,
            "transactions": transaction_result
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error stopping terminal {terminal_id}: {e}")
        raise HTTPException(500, f"Failed to stop terminal: {str(e)}")


@router.get("/api/terminals/{vertical_type}/{terminal_id}/status")
async def get_terminal_status(vertical_type: str, terminal_id: str):
    """
    Get unified status of a terminal (RTSP + transactions)
    """
    try:
        # Load vertical config
        vertical_config = vertical_manager.load_vertical_config(vertical_type)
        if not vertical_config:
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        # Find terminal
        terminal = None
        for site in vertical_config.sites:
            for term in site.terminals:
                if term.terminal_id == terminal_id:
                    terminal = term
                    break
            if terminal:
                break
        
        if not terminal:
            raise HTTPException(404, f"Terminal {terminal_id} not found")
        
        rtsp_url = terminal.rtsp_url
        
        # Check RTSP status
        active_streams = rtsp_manager.list_streams()
        rtsp_active = any(s['url'] == rtsp_url for s in active_streams)
        
        # Check transaction feed status
        transaction_active = video_sync_manager.is_feed_active(rtsp_url)
        
        return JSONResponse({
            "terminal_id": terminal_id,
            "vertical_type": vertical_type,
            "rtsp_url": rtsp_url,
            "rtsp_streaming": rtsp_active,
            "transaction_feed_active": transaction_active,
            "fully_active": rtsp_active and transaction_active
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting terminal status: {e}")
        raise HTTPException(500, f"Failed to get status: {str(e)}")


@router.put("/api/terminals/{vertical_type}/{terminal_id}/settings")
async def update_terminal_settings(
    vertical_type: str, 
    terminal_id: str,
    settings: Dict[str, Any]
):
    """
    Update terminal settings (video_path, metadata_path, transaction_mode)
    """
    try:
        import json
        
        # Load vertical config
        config_path = Path(f"data/verticals/{vertical_type}/config.json")
        if not config_path.exists():
            raise HTTPException(404, f"Config not found for vertical: {vertical_type}")
        
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Find and update terminal
        terminal_found = False
        for site in config.get('sites', []):
            for terminal in site.get('terminals', []):
                if terminal.get('terminal_id') == terminal_id:
                    # Update the settings
                    if 'video_path' in settings:
                        terminal['video_file'] = settings['video_path']
                    if 'metadata_path' in settings:
                        terminal['metadata_path'] = settings['metadata_path']
                        terminal['ai_metadata_file'] = settings['metadata_path']  # Keep both in sync
                    if 'transaction_mode' in settings:
                        terminal['transaction_mode'] = settings['transaction_mode']
                    if 'destination_host' in settings:
                        terminal['destination_host'] = settings['destination_host']
                    if 'destination_port' in settings:
                        terminal['destination_port'] = settings['destination_port']
                    
                    terminal_found = True
                    break
            if terminal_found:
                break
        
        if not terminal_found:
            raise HTTPException(404, f"Terminal {terminal_id} not found in {vertical_type}")
        
        # Save updated config
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        # Clear the cache and reload from disk
        vertical_manager._config_cache.pop(vertical_type, None)
        vertical_manager.load_vertical_config(vertical_type)
        
        return JSONResponse({
            "success": True,
            "message": f"Updated settings for terminal {terminal_id}",
            "settings": settings
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating terminal settings: {e}", exc_info=True)
        raise HTTPException(500, f"Failed to update settings: {str(e)}")
