from fastapi import APIRouter, HTTPException, Request, UploadFile, File, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from typing import Dict, Any, List
from app.services.vertical_manager import vertical_manager
from app.services.vm_protection import vm_protection
from app.utils.enhanced_logger import get_enhanced_logger
from app.utils.auth import PermissionChecker, get_current_user
from app.models.auth import User
from app.utils.structured_exceptions import (
    StructuredHTTPException, 
    create_validation_error, 
    create_not_found_error, 
    create_system_error
)
from app.utils.error_codes import ErrorCodes
from pathlib import Path
import os
import json
import httpx

router = APIRouter(prefix="/api/verticals", tags=["verticals"])
logger = get_enhanced_logger("verticals_api")

# Add template handling for catalog editor
templates = Jinja2Templates(directory="app/templates")

# Terminal automation status tracking
# Format: {vertical_type: {terminal_id: {"status": "running"|"stopped", "task": task_ref, "frequency": seconds}}}
terminal_automation_status: Dict[str, Dict[str, Dict]] = {}

@router.get("/", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def list_verticals():
    """Get all available verticals with summary info"""
    try:
        verticals = []
        for vertical_type in vertical_manager.get_available_verticals():
            summary = vertical_manager.get_vertical_summary(vertical_type)
            verticals.append(summary)
        
        return {"verticals": verticals}
    except Exception as e:
        logger.error(f"Error listing verticals: {e}")
        raise create_system_error(
            ErrorCodes.SERVICE_UNAVAILABLE,
            technical_details=f"Failed to retrieve verticals: {str(e)}",
            custom_message="Unable to load vertical list. Please try again in a moment."
        )


@router.get("/active")
async def get_active_vertical():
    """Get the currently active vertical simulator for dashboard display"""
    try:
        # Import here to avoid circular dependency
        from app.routers.vertical_control import active_verticals
        
        if not active_verticals:
            return {
                "success": True,
                "active": False,
                "vertical_type": None,
                "chain_name": None,
                "started_at": None,
                "transactions_sent": 0,
                "active_streams": 0
            }
        
        # Get the first active vertical
        vertical_type = list(active_verticals.keys())[0]
        vertical_info = active_verticals[vertical_type]
        
        # Load config to get chain name
        vertical_config = vertical_manager.load_vertical_config(vertical_type)
        chain_name = vertical_config.chain_name if vertical_config else vertical_type
        
        return {
            "success": True,
            "active": True,
            "vertical_type": vertical_type,
            "chain_name": chain_name,
            "started_at": vertical_info.get("started_at"),
            "transactions_sent": vertical_info.get("transactions_sent", 0),
            "active_streams": vertical_info.get("active_streams", 0)
        }
        
    except Exception as e:
        logger.error(f"Error getting active vertical: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{vertical_type}", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def get_vertical_details(vertical_type: str):
    """Get detailed information for a specific vertical"""
    try:
        config = vertical_manager.load_vertical_config(vertical_type)
        catalog = vertical_manager.load_vertical_catalog(vertical_type)
        
        if not config:
            raise create_not_found_error(
                ErrorCodes.VERTICAL_NOT_FOUND,
                resource_type="vertical",
                resource_id=vertical_type,
                custom_message=f"The vertical '{vertical_type}' could not be found. It may have been deleted or the name is incorrect."
            )
        
        return {
            "config": config.dict() if config else None,
            "catalog": catalog.dict() if catalog else None,
            "summary": vertical_manager.get_vertical_summary(vertical_type)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting vertical details: {e}")
        raise create_system_error(
            ErrorCodes.SERVICE_UNAVAILABLE,
            technical_details=f"Failed to get details for {vertical_type}: {str(e)}",
            custom_message=f"Unable to load details for vertical '{vertical_type}'. Please try again."
        )

@router.get("/{vertical_type}/videos-with-metadata", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def get_videos_with_metadata(vertical_type: str):
    """
    Get all videos for a vertical with their processing status and metadata info.
    This unified endpoint simplifies the UX by providing everything in one call.
    """
    try:
        from app.utils.database import AsyncSessionLocal
        from app.models.analytics import VideoFile, ProcessingStatus
        from sqlalchemy import select
        
        videos_dir = Path(f"data/verticals/{vertical_type}/videos")
        # Use AI Video Cue metadata location (from Analyze Videos feature)
        metadata_dir = Path(f"data/verticals/{vertical_type}/video_metadata")
        
        videos_data = []
        
        # Get all video files from filesystem
        if videos_dir.exists():
            for video_file in videos_dir.glob("*.mp4"):
                video_info = {
                    "filename": video_file.name,
                    "display_name": video_file.stem.replace("_", " ").replace("-", " "),
                    "file_path": str(video_file),
                    "size_mb": round(video_file.stat().st_size / (1024 * 1024), 2),
                    "processing_status": "unprocessed",
                    "processing_progress": 0,
                    "metadata_file": None,
                    "metadata_exists": False,
                    "has_metadata": False,  # For JS compatibility
                    "metadata_files": [],  # For JS compatibility
                    "transaction_count": 0,
                    "zones": [],
                    "duration": 0,
                    "ready_for_use": False,
                    "generated_at": None,
                    "resolution": None,
                    "fps": None
                }
                
                # Check database for processing status
                async with AsyncSessionLocal() as db:
                    result = await db.execute(
                        select(VideoFile).where(VideoFile.file_path == str(video_file))
                    )
                    db_video = result.scalar_one_or_none()
                    
                    if db_video:
                        # Get status from database
                        status_map = {
                            ProcessingStatus.PENDING: "pending",
                            ProcessingStatus.PROCESSING: "processing",
                            ProcessingStatus.COMPLETED: "completed",
                            ProcessingStatus.FAILED: "failed"
                        }
                        video_info["processing_status"] = status_map.get(db_video.status, "unprocessed")
                        video_info["processing_progress"] = db_video.progress or 0
                        video_info["duration"] = db_video.duration or 0
                    
                    # Search for metadata file by reading all JSON files and matching video filename
                    # AI Video Cue metadata format: {"video_file": "filename.mp4", "transaction_cues": [...]}
                    # Check for metadata regardless of database status
                    if metadata_dir.exists():
                        for metadata_file in metadata_dir.glob("*.json"):
                            try:
                                with open(metadata_file, 'r', encoding='utf-8') as f:
                                    metadata = json.load(f)
                                    
                                    # AI Video Cue format: "video_file" is a string
                                    metadata_video_filename = metadata.get("video_file", "")
                                    if isinstance(metadata_video_filename, dict):
                                        # Legacy format: {"video_file": {"filename": "..."}}
                                        metadata_video_filename = metadata_video_filename.get("filename", "")
                                    
                                    # Check if this metadata file matches our video
                                    if metadata_video_filename == video_file.name:
                                        video_info["metadata_file"] = metadata_file.name
                                        video_info["metadata_exists"] = True
                                        video_info["has_metadata"] = True
                                        
                                        # AI Video Cue format: transaction_cues (not transactions)
                                        transaction_cues = metadata.get("transaction_cues", [])
                                        video_info["transaction_count"] = len(transaction_cues)
                                        
                                        # Extract transaction types for display
                                        video_info["zones"] = list(set([cue.get("transaction_type", "Unknown") for cue in transaction_cues]))
                                        
                                        # Duration and fps from AI Video Cue metadata
                                        video_info["duration"] = metadata.get("duration", 0)
                                        video_info["fps"] = metadata.get("fps", 30.0)
                                        video_info["resolution"] = None  # Not stored in AI Video Cue format
                                        video_info["generated_at"] = None  # Not stored in AI Video Cue format
                                        
                                        # Create metadata_files array for JS
                                        video_info["metadata_files"] = [{
                                            "filename": metadata_file.name,
                                            "total_transactions": len(transaction_cues),
                                            "zones": video_info["zones"],
                                            "sync_mode": metadata.get("sync_mode", "cues"),
                                            "description": metadata.get("description", "")
                                        }]
                                        break  # Found matching metadata, stop searching
                            except Exception as e:
                                logger.warning(f"Could not read metadata file {metadata_file.name}: {e}")
                                continue
                    
                    # Video is ready if processing is complete and metadata exists
                    video_info["ready_for_use"] = (
                        video_info["processing_status"] == "completed" and
                        video_info["metadata_exists"]
                    )
                
                videos_data.append(video_info)
        
        # Sort: ready videos first, then by name
        videos_data.sort(key=lambda x: (not x["ready_for_use"], x["filename"]))
        
        return {
            "vertical_type": vertical_type,
            "videos": videos_data,
            "total_count": len(videos_data),
            "ready_count": sum(1 for v in videos_data if v["ready_for_use"]),
            "processing_count": sum(1 for v in videos_data if v["processing_status"] == "processing")
        }
        
    except Exception as e:
        logger.error(f"Error getting videos with metadata for {vertical_type}: {e}")
        raise create_system_error(
            ErrorCodes.SERVICE_UNAVAILABLE,
            technical_details=f"Failed to retrieve videos: {str(e)}",
            custom_message="Unable to load video list. Please try again."
        )

@router.post("/", dependencies=[Depends(PermissionChecker("create_vertical"))])
async def create_vertical(payload: Dict[str, Any]):
    """Create a new vertical configuration"""
    try:
        # Validate required fields
        if not payload.get("vertical_type"):
            raise create_validation_error(
                ErrorCodes.MISSING_REQUIRED_FIELD,
                resource_type="vertical",
                custom_message="Vertical type is required to create a new vertical.",
                technical_details="Missing 'vertical_type' in request payload"
            )
        
        if not payload.get("chain_name"):
            raise create_validation_error(
                ErrorCodes.INVALID_CHAIN_NAME,
                resource_type="vertical",
                resource_id=payload.get("vertical_type"),
                custom_message="Chain name is required when creating a vertical.",
                technical_details="Missing 'chain_name' in request payload"
            )
        
        # Check if vertical already exists
        existing_config = vertical_manager.load_vertical_config(payload.get("vertical_type"))
        if existing_config:
            raise create_validation_error(
                ErrorCodes.DUPLICATE_VERTICAL_NAME,
                resource_type="vertical",
                resource_id=payload.get("vertical_type"),
                custom_message=f"A vertical named '{payload.get('vertical_type')}' already exists."
            )
        
        success = vertical_manager.create_new_vertical(payload)
        if not success:
            raise create_system_error(
                ErrorCodes.PROCESSING_FAILED,
                technical_details="vertical_manager.create_new_vertical() returned False",
                custom_message="Failed to create the vertical due to an internal error. Please try again."
            )
        
        return {"message": "Vertical created successfully", "vertical_type": payload.get("vertical_type")}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating vertical: {e}")
        raise create_system_error(
            ErrorCodes.PROCESSING_FAILED,
            technical_details=f"Failed to create vertical: {str(e)}",
            custom_message="An unexpected error occurred while creating the vertical. Please try again."
        )

@router.put("/{vertical_type}", dependencies=[Depends(PermissionChecker("edit_vertical"))])
async def update_vertical(vertical_type: str, payload: Dict[str, Any]):
    """Update existing vertical configuration"""
    try:
        success = vertical_manager.update_vertical_config(vertical_type, payload)
        if not success:
            raise HTTPException(400, f"Failed to update vertical {vertical_type}")
        
        return {"message": "Vertical updated successfully", "vertical_type": vertical_type}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating vertical: {e}")
        raise HTTPException(500, f"Failed to update {vertical_type}")

@router.patch("/{vertical_type}/destination", dependencies=[Depends(PermissionChecker("edit_vertical"))])
async def update_vertical_destination(vertical_type: str, payload: Dict[str, Any]):
    """Update transaction destination IP address for a vertical"""
    try:
        # Load existing config
        config = vertical_manager.load_vertical_config(vertical_type)
        if not config:
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        # Extract new IP address
        target_host = payload.get("target_host")
        
        if not target_host:
            raise HTTPException(400, "target_host is required")
        
        # Preserve existing port if not provided
        existing_port = config.target_port if hasattr(config, 'target_port') else 1003
        
        # Prepare update with transaction_control structure
        update_data = {
            "target_host": target_host,
            "target_port": existing_port,
            "transaction_control": {
                "destination": {
                    "host": target_host,
                    "port": existing_port,
                    "protocol": "TCP",
                    "format": "TEXT",
                    "endpoint": "/api/transactions"
                }
            }
        }
        
        # Use the update_vertical_config which now does deep merge
        success = vertical_manager.update_vertical_config(vertical_type, update_data)
        if not success:
            raise HTTPException(400, f"Failed to update destination for {vertical_type}")
        
        return {
            "message": "Destination IP address updated successfully",
            "vertical_type": vertical_type,
            "target_host": target_host,
            "target_port": existing_port
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating vertical destination: {e}")
        raise HTTPException(500, f"Failed to update destination for {vertical_type}")

@router.post("/{vertical_type}/clear-terminal-destinations", dependencies=[Depends(PermissionChecker("edit_vertical"))])
async def clear_terminal_destinations(vertical_type: str):
    """Clear terminal-specific destination overrides so they inherit global settings"""
    try:
        # Load existing config as dict to manipulate it
        config_path = Path(f"data/verticals/{vertical_type}/config.json")
        if not config_path.exists():
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
        
        # Clear destination_host and destination_port from all terminals
        cleared_count = 0
        for site in config_data.get("sites", []):
            for terminal in site.get("terminals", []):
                # Check if terminal has override fields (not just default values)
                if "destination_host" in terminal or "destination_port" in terminal:
                    # Remove the fields entirely so they inherit from global
                    terminal.pop("destination_host", None)
                    terminal.pop("destination_port", None)
                    cleared_count += 1
        
        # Save the updated config
        if cleared_count > 0:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2)
            
            # Clear cache so next load gets fresh data
            if vertical_type in vertical_manager._config_cache:
                del vertical_manager._config_cache[vertical_type]
        
        logger.info(f"Cleared destination overrides from {cleared_count} terminals in {vertical_type}")
        return {
            "message": f"Cleared {cleared_count} terminal destination overrides",
            "vertical_type": vertical_type,
            "cleared_count": cleared_count
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error clearing terminal destinations: {e}")
        raise HTTPException(500, f"Failed to clear terminal destinations for {vertical_type}")

@router.get("/{vertical_type}/terminals", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def get_vertical_terminals(vertical_type: str):
    """Get all terminals for a vertical"""
    try:
        config = vertical_manager.load_vertical_config(vertical_type)
        if not config:
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        terminals = vertical_manager.get_all_terminals(vertical_type)
        return {
            "vertical_type": vertical_type,
            "chain_name": config.chain_name,
            "base_rtsp_port": config.base_rtsp_port,
            "terminals": [
                {
                    "terminal_id": t.terminal_id,
                    "terminal_name": t.terminal_name,
                    "camera_id": t.camera_id,
                    "rtsp_url": t.rtsp_url,
                    "rtsp_port": t.rtsp_port,
                    "operator_id": t.operator_id,
                    "operator_name": t.operator_name,
                    "site_id": next((s.site_id for s in config.sites for term in s.terminals if term.terminal_id == t.terminal_id), None)
                }
                for t in terminals
            ]
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting terminals: {e}")
        raise HTTPException(500, f"Failed to get terminals for {vertical_type}")

@router.patch("/{vertical_type}/terminals/{terminal_id}", dependencies=[Depends(PermissionChecker("edit_vertical"))])
async def update_terminal(vertical_type: str, terminal_id: str, update_data: Dict[str, Any]):
    """Update a specific terminal's configuration (name, RTSP settings)
    
    Note: terminal_id is immutable and used as the system identifier.
    Use terminal_name for display purposes which can be updated.
    """
    try:
        config = vertical_manager.load_vertical_config(vertical_type)
        if not config:
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        # Find the terminal in all sites (terminal_id is the immutable key)
        terminal_found = False
        
        for site in config.sites:
            for terminal in site.terminals:
                if terminal.terminal_id == terminal_id:
                    # Update terminal_name (display name)
                    if "terminal_name" in update_data:
                        new_name = update_data["terminal_name"].strip()
                        if not new_name:
                            raise HTTPException(400, "Terminal name cannot be empty")
                        terminal.terminal_name = new_name
                    
                    # Update RTSP URL
                    if "rtsp_url" in update_data and update_data["rtsp_url"]:
                        terminal.rtsp_url = update_data["rtsp_url"].strip()
                    
                    # Update RTSP port
                    if "rtsp_port" in update_data and update_data["rtsp_port"]:
                        try:
                            terminal.rtsp_port = int(update_data["rtsp_port"])
                        except (ValueError, TypeError):
                            raise HTTPException(400, "Invalid rtsp_port value - must be a number")
                    
                    terminal_found = True
                    break
            if terminal_found:
                break
        
        if not terminal_found:
            raise HTTPException(404, f"Terminal {terminal_id} not found in {vertical_type}")
        
        # Save the updated configuration
        vertical_manager.save_vertical_config(config)
        
        logger.info(f"Updated terminal {terminal_id} in {vertical_type}: {update_data}")
        return {
            "success": True,
            "message": "Terminal updated successfully",
            "terminal_id": terminal_id
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating terminal {terminal_id}: {e}", exc_info=True)
        raise HTTPException(500, f"Failed to update terminal: {str(e)}")

@router.get("/{vertical_type}/catalog", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def get_vertical_catalog(vertical_type: str):
    """Get product catalog for a vertical"""
    try:
        catalog = vertical_manager.load_vertical_catalog(vertical_type)
        if not catalog:
            raise HTTPException(404, f"Catalog for {vertical_type} not found")
        
        return {
            "vertical_type": catalog.vertical_type,
            "chain_name": catalog.chain_name,
            "items": [
                {
                    "sku": item.sku,
                    "name": item.name,
                    "price": item.price,
                    "category": item.category,
                    "description": item.description,
                    "cost": item.cost,
                    "returnable": item.returnable,
                    "exchangeable": item.exchangeable,
                    "age_restricted": item.age_restricted,
                    "loyalty_points": item.loyalty_points
                }
                for item in catalog.items
            ],
            "transaction_patterns": catalog.transaction_patterns,
            "seasonal_multipliers": catalog.seasonal_multipliers,
            "categories": list(set(item.category for item in catalog.items))
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting catalog: {e}")
        raise HTTPException(500, f"Failed to get catalog for {vertical_type}")

@router.post("/generate_terminals", dependencies=[Depends(PermissionChecker("create_vertical"))])
async def generate_terminals(payload: Dict[str, Any]):
    """Generate terminal configurations for a new chain with customizable naming"""
    try:
        chain_name = payload.get("chain_name")
        site_count = int(payload.get("site_count", 1))
        terminals_per_site = int(payload.get("terminals_per_site", 2))
        terminal_naming_per_site = payload.get("terminal_naming_per_site", [])
        
        if not chain_name:
            raise create_validation_error(
                ErrorCodes.INVALID_CHAIN_NAME,
                resource_type="vertical",
                custom_message="Chain name is required to generate terminal configurations.",
                technical_details="Missing 'chain_name' in request payload"
            )
        
        terminals = vertical_manager.generate_terminal_ids(
            chain_name, site_count, terminals_per_site, terminal_naming_per_site
        )
        
        return {
            "chain_name": chain_name,
            "site_count": site_count,
            "terminals_per_site": terminals_per_site,
            "terminal_naming_per_site": terminal_naming_per_site,
            "total_terminals": len(terminals),
            "terminals": terminals
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating terminals: {e}")
        raise HTTPException(500, "Failed to generate terminals")

@router.get("/{vertical_type}/rtsp_urls", dependencies=[Depends(PermissionChecker("view_streams"))])
async def get_vertical_rtsp_urls(vertical_type: str):
    """Get all RTSP URLs for a vertical (for MediaMTX configuration)"""
    try:
        urls = vertical_manager.get_rtsp_urls_for_vertical(vertical_type)
        config = vertical_manager.load_vertical_config(vertical_type)
        
        if not config:
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        return {
            "vertical_type": vertical_type,
            "chain_name": config.chain_name,
            "base_rtsp_port": config.base_rtsp_port,
            "rtsp_urls": urls,
            "total_streams": len(urls)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting RTSP URLs: {e}")
        raise HTTPException(500, f"Failed to get RTSP URLs for {vertical_type}")

    
@router.get("/{vertical_type}/videos", dependencies=[Depends(PermissionChecker("view_streams"))])
async def list_vertical_videos(vertical_type: str):
    """List available videos for a vertical (in data/verticals/<type>/videos)."""
    try:
        base_dir = vertical_manager.verticals_dir / vertical_type / "videos"
        if not base_dir.exists():
            return {"vertical_type": vertical_type, "videos": []}
        videos = [p.name for p in base_dir.iterdir() if p.is_file()]
        return {"vertical_type": vertical_type, "videos": videos}
    except Exception as e:
        logger.error(f"Error listing videos: {e}")
        raise HTTPException(500, f"Failed to list videos for {vertical_type}")

@router.post("/{vertical_type}/videos", dependencies=[Depends(PermissionChecker("configure_streams"))])
async def upload_vertical_video(vertical_type: str, file: UploadFile = File(...)):
    """Upload a video into data/verticals/<type>/videos."""
    try:
        videos_dir = vertical_manager.verticals_dir / vertical_type / "videos"
        videos_dir.mkdir(parents=True, exist_ok=True)
        dest = videos_dir / file.filename
        # Save file in chunks
        with dest.open("wb") as f:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                f.write(chunk)
        return {"message": "uploaded", "filename": file.filename}
    except Exception as e:
        logger.error(f"Error uploading video: {e}")
        raise HTTPException(500, f"Failed to upload video for {vertical_type}")

@router.post("/{vertical_type}/videos/multiple", dependencies=[Depends(PermissionChecker("configure_streams"))])
async def upload_multiple_vertical_videos(vertical_type: str, files: list[UploadFile] = File(...)):
    """Upload multiple videos into data/verticals/<type>/videos."""
    try:
        videos_dir = vertical_manager.verticals_dir / vertical_type / "videos"
        videos_dir.mkdir(parents=True, exist_ok=True)
        
        uploaded_files = []
        failed_files = []
        
        for file in files:
            try:
                dest = videos_dir / file.filename
                # Save file in chunks
                with dest.open("wb") as f:
                    while True:
                        chunk = await file.read(1024 * 1024)
                        if not chunk:
                            break
                        f.write(chunk)
                uploaded_files.append(file.filename)
            except Exception as e:
                logger.error(f"Error uploading video {file.filename}: {e}")
                failed_files.append({"filename": file.filename, "error": str(e)})
        
        return {
            "message": "upload_complete",
            "uploaded_count": len(uploaded_files),
            "failed_count": len(failed_files),
            "uploaded_files": uploaded_files,
            "failed_files": failed_files
        }
    except Exception as e:
        logger.error(f"Error uploading videos: {e}")
        raise HTTPException(500, f"Failed to upload videos for {vertical_type}")

@router.delete("/{vertical_type}/videos/{filename}", dependencies=[Depends(PermissionChecker("configure_streams"))])
async def delete_vertical_video(vertical_type: str, filename: str):
    """Delete a video from data/verticals/<type>/videos."""
    try:
        path = vertical_manager.verticals_dir / vertical_type / "videos" / filename
        if not path.exists():
            raise HTTPException(404, "Video not found")
        path.unlink()
        return {"message": "deleted", "filename": filename}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting video: {e}")
        raise HTTPException(500, f"Failed to delete video for {vertical_type}")

@router.put("/{vertical_type}/catalog", dependencies=[Depends(PermissionChecker("edit_catalog_items"))])
async def update_vertical_catalog(vertical_type: str, catalog_data: Dict[str, Any]):
    """Update the product catalog for a vertical"""
    try:
        success = vertical_manager.update_vertical_catalog(vertical_type, catalog_data)
        if not success:
            raise HTTPException(400, f"Failed to update catalog for {vertical_type}")
        
        return {"message": "Catalog updated successfully", "vertical_type": vertical_type}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating vertical catalog: {e}")
        raise HTTPException(500, f"Failed to update catalog for {vertical_type}")

@router.post("/test-transaction-connection", dependencies=[Depends(PermissionChecker("send_transaction"))])
async def test_transaction_connection(connection_data: Dict[str, Any]):
    """Test a transaction destination connection and send test message"""
    try:
        host = connection_data.get("host", "127.0.0.1")
        port = int(connection_data.get("port", 8080))
        protocol = connection_data.get("protocol", "TCP")
        endpoint = connection_data.get("endpoint", "/api/transactions")
        vertical_type = connection_data.get("vertical_type", "Unknown")
        
        import socket
        import time
        import json
        from datetime import datetime
        
        if protocol.upper() in ["TCP", "HTTP", "HTTPS"]:
            # Test TCP connection
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5.0)
            try:
                result = sock.connect_ex((host, port))
                if result == 0:
                    # Send test message after successful connection
                    test_message = f"{vertical_type.title()} Transaction Test successful - {datetime.now().isoformat()}"
                    
                    if protocol.upper() == "TCP":
                        # Send raw TCP message
                        sock.send(test_message.encode('utf-8'))
                    else:
                        # For HTTP/HTTPS, send as JSON payload
                        test_payload = {
                            "test": True,
                            "message": test_message,
                            "vertical_type": vertical_type,
                            "timestamp": datetime.now().isoformat(),
                            "source": "POS-Sim-UI"
                        }
                        json_data = json.dumps(test_payload).encode('utf-8')
                        
                        # Send HTTP POST request
                        http_request = f"POST {endpoint} HTTP/1.1\r\n"
                        http_request += f"Host: {host}:{port}\r\n"
                        http_request += "Content-Type: application/json\r\n"
                        http_request += f"Content-Length: {len(json_data)}\r\n"
                        http_request += "Connection: close\r\n\r\n"
                        
                        sock.send(http_request.encode('utf-8'))
                        sock.send(json_data)
                    
                    return {
                        "success": True,
                        "message": f"Successfully connected to {host}:{port} and sent test message",
                        "test_message": test_message,
                        "protocol": protocol,
                        "response_time_ms": 50  # Simulated
                    }
                else:
                    raise ConnectionError(f"Cannot connect to {host}:{port}")
            finally:
                sock.close()
        elif protocol.upper() == "UDP":
            # Test UDP connection (send a test packet)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(5.0)
            try:
                test_message = f"{vertical_type.title()} Transaction Test successful - {datetime.now().isoformat()}"
                sock.sendto(test_message.encode('utf-8'), (host, port))
                return {
                    "success": True,
                    "message": f"Test message sent to {host}:{port} via UDP",
                    "test_message": test_message,
                    "protocol": protocol
                }
            finally:
                sock.close()
        else:
            raise ValueError(f"Unsupported protocol: {protocol}")
            
    except Exception as e:
        logger.error(f"Transaction connection test failed: {e}")
        raise HTTPException(400, f"Connection test failed: {str(e)}")

@router.put("/{vertical_type}/transaction-control", dependencies=[Depends(PermissionChecker("edit_vertical"))])
async def update_transaction_control(vertical_type: str, transaction_control: Dict[str, Any]):
    """Update transaction control settings for a vertical"""
    try:
        # Validate vertical type
        if vertical_type not in ["banking", "qsr", "retail"]:
            raise HTTPException(400, "Invalid vertical type")
        
        config_path = os.path.join("data", "verticals", vertical_type, "config.json")
        
        # Read existing config
        if not os.path.exists(config_path):
            raise HTTPException(404, f"Config file not found for {vertical_type}")
        
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Update transaction control section
        config["transaction_control"] = transaction_control
        
        # Save updated config
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Updated transaction control settings for {vertical_type}")
        return {"message": "Transaction control settings updated successfully", "vertical_type": vertical_type}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating transaction control: {e}")
        raise HTTPException(500, f"Failed to update transaction control for {vertical_type}")

@router.put("/{vertical_type}/bad-actors", dependencies=[Depends(PermissionChecker("create_bad_actor_scenarios"))])
async def update_bad_actors(vertical_type: str, bad_actors: Dict[str, Any]):
    """Update bad actors configuration for a vertical"""
    try:
        # Validate vertical type
        if vertical_type not in ["banking", "qsr", "retail"]:
            raise HTTPException(400, "Invalid vertical type")
        
        config_path = os.path.join("data", "verticals", vertical_type, "config.json")
        
        # Read existing config
        if not os.path.exists(config_path):
            raise HTTPException(404, f"Config file not found for {vertical_type}")
        
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Update bad actors section
        config["bad_actors"] = bad_actors
        
        # Save updated config
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Updated bad actors configuration for {vertical_type}")
        return {"message": "Bad actors configuration updated successfully", "vertical_type": vertical_type}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating bad actors: {e}")
        raise HTTPException(500, f"Failed to update bad actors for {vertical_type}")

@router.get("/vm-protection/status", dependencies=[Depends(PermissionChecker("view_system_resources"))])
async def get_vm_protection_status():
    """Get VM protection monitoring status"""
    try:
        status = vm_protection.get_status_report()
        return {
            "status": "success",
            "vm_protection": status,
            "timestamp": json.loads(json.dumps(status, default=str))
        }
    except Exception as e:
        logger.error(f"Error getting VM protection status: {e}")
        raise HTTPException(500, f"Failed to get VM protection status: {e}")

@router.get("/{vertical_type}/metadata-files", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def list_metadata_files(vertical_type: str):
    """List available AI metadata files for a vertical"""
    try:
        # Use AI Video Cue metadata location (from Analyze Videos feature)
        metadata_dir = os.path.join("data", "verticals", vertical_type, "video_metadata")
        
        if not os.path.exists(metadata_dir):
            return {
                "vertical_type": vertical_type,
                "metadata_files": []
            }
        
        # Find all JSON files in metadata directory that match this vertical
        metadata_files = []
        for filename in os.listdir(metadata_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(metadata_dir, filename)
                try:
                    # Try to read basic info from metadata file
                    with open(filepath, 'r', encoding='utf-8') as f:
                        metadata = json.load(f)
                    
                    # AI Video Cue format: "video_file" is a string, not an object
                    video_filename = metadata.get("video_file", "unknown")
                    if isinstance(video_filename, dict):
                        # Legacy format
                        video_filename = video_filename.get("filename", "unknown")
                    
                    # AI Video Cue uses transaction_cues, not transactions
                    transaction_cues = metadata.get("transaction_cues", [])
                    
                    # Since these are in vertical-specific folders, they all belong to this vertical
                    metadata_files.append({
                        "filename": filename,
                        "video_file": video_filename,
                        "duration": metadata.get("duration", 0),
                        "total_transactions": len(transaction_cues),
                        "vertical_type": vertical_type,
                        "sync_mode": metadata.get("sync_mode", "cues"),
                        "description": metadata.get("description", "")
                    })
                except Exception as e:
                    logger.warning(f"Could not read metadata file {filename}: {e}")
                    continue
        
        return {
            "vertical_type": vertical_type,
            "metadata_files": metadata_files
        }
        
    except Exception as e:
        logger.error(f"Error listing metadata files: {e}")
        raise HTTPException(500, f"Failed to list metadata files for {vertical_type}")

@router.get("/{vertical_type}/terminal-status", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def get_terminal_status(vertical_type: str):
    """Get the current automation status for all terminals in a vertical"""
    try:
        # Initialize status dict for this vertical if it doesn't exist
        if vertical_type not in terminal_automation_status:
            terminal_automation_status[vertical_type] = {}
        
        # Build response without the task objects (they can't be serialized)
        terminals_status = {}
        for terminal_id, terminal_info in terminal_automation_status.get(vertical_type, {}).items():
            terminals_status[terminal_id] = {
                "status": terminal_info.get("status", "stopped"),
                "mode": terminal_info.get("mode", "random"),
                "frequency": terminal_info.get("frequency"),
                "metadata_file": terminal_info.get("metadata_file"),
                "last_transaction": terminal_info.get("last_transaction")
            }
        
        return {
            "vertical_type": vertical_type,
            "terminals": terminals_status
        }
    except Exception as e:
        logger.error(f"Error getting terminal status: {e}")
        raise HTTPException(500, f"Failed to get terminal status for {vertical_type}")

@router.post("/{vertical_type}/terminals/{terminal_id}/start-transactions", dependencies=[Depends(PermissionChecker("send_transaction"))])
async def start_terminal_transactions(vertical_type: str, terminal_id: str):
    """Start transaction automation for a specific terminal (supports both Random and AI Sync modes)"""
    try:
        # Validate vertical type
        if vertical_type not in ["banking", "qsr", "retail"]:
            raise HTTPException(400, "Invalid vertical type")
        
        # Load vertical config
        config_path = os.path.join("data", "verticals", vertical_type, "config.json")
        if not os.path.exists(config_path):
            raise HTTPException(404, f"Config file not found for {vertical_type}")
        
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Find the terminal
        terminal_found = False
        terminal_config = None
        for site in config.get("sites", []):
            for terminal in site.get("terminals", []):
                if terminal["terminal_id"] == terminal_id:
                    terminal_found = True
                    terminal_config = terminal
                    break
            if terminal_found:
                break
        
        if not terminal_found:
            raise HTTPException(404, f"Terminal {terminal_id} not found in {vertical_type}")
        
        # Check transaction mode
        transaction_mode = terminal_config.get("transaction_mode", "random")
        
        if transaction_mode == "ai_sync":
            # AI Sync Mode - use AI-generated transactions
            from app.services.ai_sync_manager import ai_sync_manager
            
            metadata_file = terminal_config.get("ai_metadata_file")
            if not metadata_file:
                raise HTTPException(400, f"Terminal {terminal_id} is set to AI sync mode but no metadata file is configured")
            
            # Build full path to metadata file
            metadata_path = os.path.join("data", "verticals", vertical_type, "metadata", metadata_file)
            if not os.path.exists(metadata_path):
                raise HTTPException(404, f"AI metadata file not found: {metadata_file}")
            
            # Get transaction control settings for target host/port
            transaction_control = config.get("transaction_control", {})
            target_host = transaction_control.get("target_host", "127.0.0.1")
            target_port = transaction_control.get("target_port", 9001)
            protocol = transaction_control.get("protocol", "tcp")
            
            # Start AI sync playback
            result = await ai_sync_manager.start_terminal(
                terminal_id=terminal_id,
                metadata_path=metadata_path,
                target_host=target_host,
                target_port=target_port,
                protocol=protocol,
                loop_video=True
            )
            
            if not result.get("success"):
                raise HTTPException(500, f"Failed to start AI sync: {result.get('error')}")
            
            # Track in automation status
            if vertical_type not in terminal_automation_status:
                terminal_automation_status[vertical_type] = {}
            terminal_automation_status[vertical_type][terminal_id] = {
                "status": "running",
                "mode": "ai_sync",
                "task": None,  # Managed by ai_sync_manager
                "metadata_file": metadata_file,
                "last_transaction": None
            }
            
            logger.info(f"Started AI sync for terminal {terminal_id} in {vertical_type}")
            return {
                "message": f"AI sync transaction playback started for terminal {terminal_id}",
                "terminal_id": terminal_id,
                "vertical_type": vertical_type,
                "mode": "ai_sync",
                "metadata_file": metadata_file,
                "total_transactions": result.get("metadata_summary", {}).get("total_transactions", 0)
            }
        
        else:
            # Random Mode - generate random transactions
            from app.services.automation.random_transaction import send_random_transaction
            import asyncio
            
            # Get frequency from automation_settings (primary) or transaction_control (fallback)
            automation_settings = config.get("automation_settings", {})
            frequency_seconds = automation_settings.get("transaction_frequency_seconds")
            
            # Fallback to transaction_control if automation_settings not set
            if not frequency_seconds:
                transaction_control = config.get("transaction_control", {})
                terminal_control = transaction_control.get("terminal_control", {}).get(terminal_id, {})
                frequency_seconds = terminal_control.get("frequency_override") or transaction_control.get("frequency", {}).get("base_seconds", 300)
            
            # Create a simple background task to send transactions
            async def send_periodic_transactions():
                while True:
                    try:
                        await send_random_transaction([terminal_id], 1, 5, None, vertical_type)
                        await asyncio.sleep(frequency_seconds)
                    except Exception as e:
                        logger.error(f"Error sending transaction for {terminal_id}: {e}")
                        break
            
            # Start the background task
            task = asyncio.create_task(send_periodic_transactions())
            
            # Track the terminal status
            if vertical_type not in terminal_automation_status:
                terminal_automation_status[vertical_type] = {}
            terminal_automation_status[vertical_type][terminal_id] = {
                "status": "running",
                "mode": "random",
                "task": task,
                "frequency": frequency_seconds,
                "last_transaction": None
            }
            
            logger.info(f"Started random transaction automation for terminal {terminal_id} in {vertical_type}")
            return {
                "message": f"Random transaction automation started for terminal {terminal_id}",
                "terminal_id": terminal_id,
                "vertical_type": vertical_type,
                "mode": "random",
                "frequency_seconds": frequency_seconds
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting terminal transactions: {e}")
        raise HTTPException(500, f"Failed to start transactions for terminal {terminal_id}")

@router.post("/{vertical_type}/terminals/{terminal_id}/stop-transactions", dependencies=[Depends(PermissionChecker("send_transaction"))])
async def stop_terminal_transactions(vertical_type: str, terminal_id: str):
    """Stop transaction automation for a specific terminal (supports both Random and AI Sync modes)"""
    try:
        # Check if terminal is tracked
        if (vertical_type in terminal_automation_status and 
            terminal_id in terminal_automation_status[vertical_type]):
            terminal_info = terminal_automation_status[vertical_type][terminal_id]
            mode = terminal_info.get("mode", "random")
            
            if mode == "ai_sync":
                # Stop AI sync playback
                from app.services.ai_sync_manager import ai_sync_manager
                result = await ai_sync_manager.stop_terminal(terminal_id)
                
                if not result.get("success"):
                    logger.warning(f"AI sync stop returned error: {result.get('error')}")
            else:
                # Stop random transaction task
                if "task" in terminal_info and terminal_info["task"]:
                    terminal_info["task"].cancel()
            
            # Update status to stopped
            terminal_automation_status[vertical_type][terminal_id]["status"] = "stopped"
        
        logger.info(f"Stopped transaction automation for terminal {terminal_id} in {vertical_type}")
        return {
            "message": f"Transaction automation stopped for terminal {terminal_id}",
            "terminal_id": terminal_id,
            "vertical_type": vertical_type
        }
        
    except Exception as e:
        logger.error(f"Error stopping terminal transactions: {e}")
        raise HTTPException(500, f"Failed to stop transactions for terminal {terminal_id}")

@router.post("/{vertical_type}/terminals/{terminal_id}/start-all", dependencies=[Depends(PermissionChecker("send_transaction"))])
async def start_terminal_complete(vertical_type: str, terminal_id: str):
    """
    🚀 SIMPLIFIED: One-button start for both video stream AND transactions.
    Auto-detects mode (AI Sync or Random) and starts everything.
    """
    try:
        # Load vertical config
        config_path = os.path.join("data", "verticals", vertical_type, "config.json")
        if not os.path.exists(config_path):
            raise HTTPException(404, f"Config file not found for {vertical_type}")
        
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Find the terminal
        terminal_config = None
        for site in config.get("sites", []):
            for terminal in site.get("terminals", []):
                if terminal["terminal_id"] == terminal_id:
                    terminal_config = terminal
                    break
            if terminal_config:
                break
        
        if not terminal_config:
            raise HTTPException(404, f"Terminal {terminal_id} not found")
        
        results = {
            "terminal_id": terminal_id,
            "vertical_type": vertical_type,
            "stream_started": False,
            "transactions_started": False,
            "errors": []
        }
        
        # Step 1: Start RTSP Stream
        try:
            from app.services.rtsp.rtsp_manager import rtsp_manager
            
            video_file = terminal_config.get("video_file")
            rtsp_url = terminal_config.get("rtsp_url", terminal_id)
            rtsp_port = terminal_config.get("rtsp_port", 8554)
            
            if video_file:
                video_path = os.path.join("data", "verticals", vertical_type, "videos", video_file)
                
                await rtsp_manager.start_stream(
                    rtsp_url=rtsp_url,
                    file_path=video_path,
                    rtsp_port=rtsp_port,
                    loop=True
                )
                results["stream_started"] = True
                results["stream_url"] = f"rtsp://localhost:{rtsp_port}/{rtsp_url}"
                results["video_file"] = video_file
                logger.info(f"[RTSP] Started stream for {terminal_id}")
        except Exception as e:
            logger.error(f"Failed to start RTSP stream: {e}")
            results["errors"].append(f"Stream error: {str(e)}")
        
        # Step 2: Start Transactions (auto-detect mode)
        try:
            transaction_mode = terminal_config.get("transaction_mode", "random")
            results["transaction_mode"] = transaction_mode
            
            if transaction_mode == "ai_sync":
                # AI Sync Mode
                from app.services.ai_sync_manager import ai_sync_manager
                
                metadata_file = terminal_config.get("ai_metadata_file")
                if not metadata_file:
                    # Auto-detect metadata file based on video filename
                    if video_file:
                        video_stem = Path(video_file).stem
                        metadata_file = f"{video_stem}_metadata.json"
                        logger.info(f"Auto-detected metadata file: {metadata_file}")
                
                if metadata_file:
                    metadata_path = os.path.join("data", "analytics_output", "metadata", metadata_file)
                    
                    if os.path.exists(metadata_path):
                        # Get transaction control settings
                        transaction_control = config.get("transaction_control", {})
                        target_host = transaction_control.get("target_host", "127.0.0.1")
                        target_port = transaction_control.get("target_port", 9001)
                        protocol = transaction_control.get("protocol", "tcp")
                        
                        # Start AI sync
                        result = await ai_sync_manager.start_terminal(
                            terminal_id=terminal_id,
                            metadata_path=metadata_path,
                            target_host=target_host,
                            target_port=target_port,
                            protocol=protocol,
                            loop_video=True
                        )
                        
                        if result.get("success"):
                            results["transactions_started"] = True
                            results["transaction_count"] = result.get("metadata_summary", {}).get("total_transactions", 0)
                            
                            # Track status
                            if vertical_type not in terminal_automation_status:
                                terminal_automation_status[vertical_type] = {}
                            terminal_automation_status[vertical_type][terminal_id] = {
                                "status": "running",
                                "mode": "ai_sync",
                                "metadata_file": metadata_file
                            }
                            logger.info(f"[AI-SYNC] Started transactions for {terminal_id}")
                        else:
                            results["errors"].append(f"AI Sync error: {result.get('error')}")
                    else:
                        results["errors"].append(f"Metadata file not found: {metadata_file}")
                else:
                    results["errors"].append("No metadata file configured or detected")
            
            else:
                # Random Mode
                from app.services.automation.random_transaction import send_random_transaction
                import asyncio
                
                # Get frequency from automation_settings (primary) or transaction_control (fallback)
                automation_settings = config.get("automation_settings", {})
                frequency = automation_settings.get("transaction_frequency_seconds")
                
                # Fallback to transaction_control if automation_settings not set
                if not frequency:
                    transaction_control = config.get("transaction_control", {})
                    terminal_control = transaction_control.get("terminal_control", {}).get(terminal_id, {})
                    frequency = terminal_control.get("frequency", 300)
                else:
                    transaction_control = config.get("transaction_control", {})
                
                target_host = transaction_control.get("target_host", "127.0.0.1")
                target_port = transaction_control.get("target_port", 9001)
                
                async def transaction_loop():
                    while True:
                        try:
                            await send_random_transaction(
                                vertical_type=vertical_type,
                                terminal_id=terminal_id,
                                target_host=target_host,
                                target_port=target_port
                            )
                        except Exception as e:
                            logger.error(f"Random transaction error: {e}")
                        await asyncio.sleep(frequency)
                
                task = asyncio.create_task(transaction_loop())
                
                # Track status
                if vertical_type not in terminal_automation_status:
                    terminal_automation_status[vertical_type] = {}
                terminal_automation_status[vertical_type][terminal_id] = {
                    "status": "running",
                    "mode": "random",
                    "task": task,
                    "frequency": frequency
                }
                
                results["transactions_started"] = True
                results["frequency_seconds"] = frequency
                logger.info(f"[RANDOM] Started transactions for {terminal_id}")
        
        except Exception as e:
            logger.error(f"Failed to start transactions: {e}")
            results["errors"].append(f"Transaction error: {str(e)}")
        
        # Determine overall success
        if results["stream_started"] and results["transactions_started"]:
            results["status"] = "success"
            results["message"] = f"[SUCCESS] Terminal {terminal_id} is now streaming video and sending transactions"
        elif results["stream_started"]:
            results["status"] = "partial"
            results["message"] = f"[WARNING] Terminal {terminal_id} is streaming but transactions failed to start"
        elif results["transactions_started"]:
            results["status"] = "partial"
            results["message"] = f"[WARNING] Terminal {terminal_id} transactions started but stream failed"
        else:
            results["status"] = "failed"
            results["message"] = f"[ERROR] Failed to start terminal {terminal_id}"
        
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in start-all for terminal {terminal_id}: {e}")
        raise HTTPException(500, f"Failed to start terminal: {str(e)}")

@router.post("/{vertical_type}/terminals/{terminal_id}/stop-all", dependencies=[Depends(PermissionChecker("send_transaction"))])
async def stop_terminal_complete(vertical_type: str, terminal_id: str):
    """
    🛑 SIMPLIFIED: One-button stop for both video stream AND transactions.
    """
    try:
        results = {
            "terminal_id": terminal_id,
            "vertical_type": vertical_type,
            "stream_stopped": False,
            "transactions_stopped": False,
            "errors": []
        }
        
        # Stop RTSP Stream
        try:
            from app.services.rtsp.rtsp_manager import rtsp_manager
            
            # Load config to get rtsp_url
            config_path = os.path.join("data", "verticals", vertical_type, "config.json")
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    config = json.load(f)
                
                for site in config.get("sites", []):
                    for terminal in site.get("terminals", []):
                        if terminal["terminal_id"] == terminal_id:
                            rtsp_url = terminal.get("rtsp_url", terminal_id)
                            await rtsp_manager.stop_stream(rtsp_url)
                            results["stream_stopped"] = True
                            break
            logger.info(f"[RTSP] Stopped stream for {terminal_id}")
        except Exception as e:
            logger.error(f"Failed to stop RTSP stream: {e}")
            results["errors"].append(f"Stream stop error: {str(e)}")
        
        # Stop Transactions
        try:
            if (vertical_type in terminal_automation_status and 
                terminal_id in terminal_automation_status[vertical_type]):
                
                terminal_info = terminal_automation_status[vertical_type][terminal_id]
                mode = terminal_info.get("mode", "random")
                
                if mode == "ai_sync":
                    from app.services.ai_sync_manager import ai_sync_manager
                    result = await ai_sync_manager.stop_terminal(terminal_id)
                    if result.get("success"):
                        results["transactions_stopped"] = True
                else:
                    if "task" in terminal_info and terminal_info["task"]:
                        terminal_info["task"].cancel()
                        results["transactions_stopped"] = True
                
                terminal_automation_status[vertical_type][terminal_id]["status"] = "stopped"
                logger.info(f"[TERMINAL] Stopped transactions for {terminal_id}")
        except Exception as e:
            logger.error(f"Failed to stop transactions: {e}")
            results["errors"].append(f"Transaction stop error: {str(e)}")
        
        results["status"] = "success" if (results["stream_stopped"] or results["transactions_stopped"]) else "failed"
        results["message"] = f"Terminal {terminal_id} stopped"
        
        return results
        
    except Exception as e:
        logger.error(f"Error in stop-all for terminal {terminal_id}: {e}")
        raise HTTPException(500, f"Failed to stop terminal: {str(e)}")

@router.post("/{vertical_type}/terminals/{terminal_id}/set-transaction-mode", dependencies=[Depends(PermissionChecker("edit_automation"))])
async def set_terminal_transaction_mode(vertical_type: str, terminal_id: str, request: Request):
    """Set transaction mode for a terminal (random or ai_sync)"""
    try:
        body = await request.json()
        mode = body.get("mode", "random")  # "random" or "ai_sync"
        metadata_file = body.get("metadata_file")  # Required for ai_sync mode
        
        if mode not in ["random", "ai_sync"]:
            raise HTTPException(400, "Mode must be 'random' or 'ai_sync'")
        
        if mode == "ai_sync" and not metadata_file:
            raise HTTPException(400, "metadata_file is required for ai_sync mode")
        
        # Load vertical config
        config_path = os.path.join("data", "verticals", vertical_type, "config.json")
        if not os.path.exists(config_path):
            raise HTTPException(404, f"Config file not found for {vertical_type}")
        
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Find and update the terminal
        terminal_found = False
        for site in config.get("sites", []):
            for terminal in site.get("terminals", []):
                if terminal["terminal_id"] == terminal_id:
                    terminal["transaction_mode"] = mode
                    if mode == "ai_sync":
                        terminal["ai_metadata_file"] = metadata_file
                    terminal_found = True
                    break
            if terminal_found:
                break
        
        if not terminal_found:
            raise HTTPException(404, f"Terminal {terminal_id} not found in {vertical_type}")
        
        # Save updated config
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Updated transaction mode for terminal {terminal_id} to {mode}")
        return {
            "message": f"Transaction mode updated for terminal {terminal_id}",
            "terminal_id": terminal_id,
            "vertical_type": vertical_type,
            "mode": mode,
            "metadata_file": metadata_file if mode == "ai_sync" else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating terminal transaction mode: {e}")
        raise HTTPException(500, f"Failed to update transaction mode for terminal {terminal_id}")

@router.post("/{vertical_type}/terminals/{terminal_id}/update-frequency", dependencies=[Depends(PermissionChecker("edit_automation"))])
async def update_terminal_frequency(vertical_type: str, terminal_id: str, request: Request):
    """Update the transaction frequency for a specific terminal"""
    try:
        body = await request.json()
        frequency_seconds = body.get("frequency")
        
        if not frequency_seconds or frequency_seconds < 1:
            raise HTTPException(400, "Frequency must be at least 1 second")
        
        # Update the frequency in the status tracker
        if (vertical_type in terminal_automation_status and 
            terminal_id in terminal_automation_status[vertical_type]):
            terminal_automation_status[vertical_type][terminal_id]["frequency"] = frequency_seconds
            
            # If terminal is running, restart it with new frequency
            terminal_info = terminal_automation_status[vertical_type][terminal_id]
            if terminal_info["status"] == "running":
                # Cancel existing task
                if "task" in terminal_info and terminal_info["task"]:
                    terminal_info["task"].cancel()
                
                # Start new task with updated frequency
                from app.services.automation.random_transaction import send_random_transaction
                import asyncio
                
                async def send_periodic_transactions():
                    while True:
                        try:
                            await send_random_transaction([terminal_id], 1, 5, None, vertical_type)
                            await asyncio.sleep(frequency_seconds)
                        except Exception as e:
                            logger.error(f"Error sending transaction for {terminal_id}: {e}")
                            break
                
                task = asyncio.create_task(send_periodic_transactions())
                terminal_automation_status[vertical_type][terminal_id]["task"] = task
        else:
            # Terminal not currently tracked, just note the frequency
            if vertical_type not in terminal_automation_status:
                terminal_automation_status[vertical_type] = {}
            terminal_automation_status[vertical_type][terminal_id] = {
                "status": "stopped",
                "task": None,
                "frequency": frequency_seconds,
                "last_transaction": None
            }
        
        logger.info(f"Updated frequency for terminal {terminal_id} in {vertical_type} to {frequency_seconds} seconds")
        return {
            "message": f"Frequency updated for terminal {terminal_id}",
            "terminal_id": terminal_id,
            "vertical_type": vertical_type,
            "frequency_seconds": frequency_seconds
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating terminal frequency: {e}")
        raise HTTPException(500, f"Failed to update frequency for terminal {terminal_id}")


# Advanced Configuration Endpoints
@router.get("/{vertical_type}/advanced-config", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def get_advanced_config(vertical_type: str):
    """Get advanced configuration settings for a vertical"""
    try:
        config = vertical_manager.get_vertical_config(vertical_type)
        
        # Extract or create advanced configuration section
        advanced_config = config.get("advanced_settings", {
            "api_settings": {
                "webhook_url": "",
                "webhook_enabled": False,
                "webhook_authentication": {
                    "type": "none",  # none, bearer_token, api_key, basic_auth
                    "bearer_token": "",
                    "api_key": "",
                    "basic_username": "",
                    "basic_password": ""
                },
                "webhook_events": ["transaction_start", "transaction_complete", "terminal_status_change"],
                "retry_attempts": 3,
                "timeout_seconds": 30
            },
            "custom_fields": {
                "enabled": False,
                "fields": [
                    {"name": "employee_id", "type": "string", "required": False, "default": ""},
                    {"name": "department", "type": "select", "options": ["Electronics", "Clothing", "Grocery"], "default": ""},
                    {"name": "discount_code", "type": "string", "required": False, "default": ""}
                ]
            },
            "data_export": {
                "auto_export_enabled": False,
                "export_format": "json",  # json, csv, xml
                "export_destination": "local",  # local, ftp, sftp, webhook
                "export_schedule": "daily",  # hourly, daily, weekly
                "export_path": "/exports/",
                "retention_days": 30
            },
            "integration": {
                "external_pos_system": {
                    "enabled": False,
                    "system_type": "generic",  # generic, square, stripe, toast
                    "api_endpoint": "",
                    "api_key": "",
                    "sync_enabled": False
                },
                "database_sync": {
                    "enabled": False,
                    "connection_string": "",
                    "sync_interval": 300,  # seconds
                    "tables": ["transactions", "products", "customers"]
                }
            },
            "performance": {
                "max_concurrent_transactions": 10,
                "transaction_buffer_size": 100,
                "memory_limit_mb": 512,
                "log_level": "INFO",
                "enable_profiling": False
            },
            "security": {
                "encrypt_data": True,
                "require_ssl": True,
                "allowed_ips": [],
                "rate_limiting": {
                    "enabled": False,
                    "requests_per_minute": 60
                }
            }
        })
        
        return {"advanced_config": advanced_config}
        
    except Exception as e:
        logger.error(f"Error getting advanced config for {vertical_type}: {e}")
        raise create_system_error(
            ErrorCodes.SERVICE_UNAVAILABLE,
            technical_details=f"Failed to get advanced config: {str(e)}",
            custom_message="Unable to load advanced configuration. Please try again."
        )


@router.put("/{vertical_type}/advanced-config", dependencies=[Depends(PermissionChecker("edit_vertical"))])
async def update_advanced_config(vertical_type: str, advanced_config: Dict[str, Any]):
    """Update advanced configuration settings for a vertical"""
    try:
        # Get current config
        config = vertical_manager.get_vertical_config(vertical_type)
        
        # Update advanced settings section
        config["advanced_settings"] = advanced_config
        
        # Save updated config
        vertical_manager.save_vertical_config(vertical_type, config)
        
        logger.info(f"Updated advanced config for vertical {vertical_type}")
        return {
            "message": f"Advanced configuration updated for {vertical_type}",
            "success": True
        }
        
    except Exception as e:
        logger.error(f"Error updating advanced config for {vertical_type}: {e}")
        raise create_system_error(
            ErrorCodes.SERVICE_UNAVAILABLE,
            technical_details=f"Failed to update advanced config: {str(e)}",
            custom_message="Unable to save advanced configuration. Please try again."
        )


@router.post("/{vertical_type}/test-webhook", dependencies=[Depends(PermissionChecker("edit_vertical"))])
async def test_webhook(vertical_type: str, webhook_config: Dict[str, Any]):
    """Test webhook configuration"""
    try:
        import time
        
        webhook_url = webhook_config.get("webhook_url")
        if not webhook_url:
            raise HTTPException(400, "Webhook URL is required")
        
        # Prepare test payload
        test_payload = {
            "event": "test",
            "vertical_type": vertical_type,
            "timestamp": int(time.time()),
            "data": {
                "message": "This is a test webhook from POS Simulator",
                "source": "pos-sim-ui"
            }
        }
        
        # Prepare headers based on authentication
        headers = {"Content-Type": "application/json"}
        auth_config = webhook_config.get("webhook_authentication", {})
        auth_type = auth_config.get("type", "none")
        
        if auth_type == "bearer_token" and auth_config.get("bearer_token"):
            headers["Authorization"] = f"Bearer {auth_config['bearer_token']}"
        elif auth_type == "api_key" and auth_config.get("api_key"):
            headers["X-API-Key"] = auth_config["api_key"]
        
        # Make the async request using httpx
        timeout = webhook_config.get("timeout_seconds", 30)
        
        async with httpx.AsyncClient(timeout=httpx.Timeout(timeout)) as client:
            if auth_type == "basic_auth" and auth_config.get("basic_username"):
                auth = httpx.BasicAuth(
                    username=auth_config["basic_username"],
                    password=auth_config.get("basic_password", "")
                )
                response = await client.post(webhook_url, json=test_payload, headers=headers, auth=auth)
            else:
                response = await client.post(webhook_url, json=test_payload, headers=headers)
        
        # Check response
        success = 200 <= response.status_code < 300
        
        return {
            "success": success,
            "status_code": response.status_code,
            "response_body": response.text[:500],  # Limit response size
            "message": "Webhook test successful" if success else f"Webhook test failed with status {response.status_code}"
        }
        
    except httpx.TimeoutException:
        return {
            "success": False,
            "message": "Webhook test failed: Request timed out"
        }
    except httpx.ConnectError:
        return {
            "success": False,
            "message": "Webhook test failed: Could not connect to the webhook URL"
        }
    except Exception as e:
        logger.error(f"Error testing webhook for {vertical_type}: {e}")
        return {
            "success": False,
            "message": f"Webhook test failed: {str(e)}"
        }


@router.post("/{vertical_type}/set-sync-offset", dependencies=[Depends(PermissionChecker("edit_automation"))])
async def set_sync_offset(vertical_type: str, request: Request):
    """Set a synchronization offset (in seconds) to align transaction cues with video playback.
    The value is stored in data/verticals/<vertical_type>/config.json under automation_settings.sync_offset_seconds
    """
    try:
        body = await request.json()
        offset = float(body.get("offset_seconds", 0.0))
        if offset < -300 or offset > 300:
            # Safety bounds: +/- 5 minutes
            raise HTTPException(400, "offset_seconds must be between -300 and 300")

        config_path = os.path.join("data", "verticals", vertical_type, "config.json")
        if not os.path.exists(config_path):
            raise HTTPException(404, f"Config file not found for {vertical_type}")

        with open(config_path, 'r') as f:
            config = json.load(f)

        automation = config.get("automation_settings", {})
        automation["sync_offset_seconds"] = offset
        config["automation_settings"] = automation

        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)

        logger.info(f"Set sync_offset_seconds={offset} for vertical {vertical_type}")
        return {"message": "Sync offset updated", "vertical_type": vertical_type, "offset_seconds": offset}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error setting sync offset for {vertical_type}: {e}")
        raise HTTPException(500, f"Failed to set sync offset: {str(e)}")