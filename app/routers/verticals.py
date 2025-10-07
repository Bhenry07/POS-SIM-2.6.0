from fastapi import APIRouter, HTTPException, Request, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from typing import Dict, Any, List
from app.services.vertical_manager import vertical_manager
from app.utils.logger import get_logger
from pathlib import Path

router = APIRouter(prefix="/api/verticals", tags=["verticals"])
logger = get_logger("verticals_api")

# Add template handling for catalog editor
templates = Jinja2Templates(directory="app/templates")

@router.get("/")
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
        raise HTTPException(500, "Failed to retrieve verticals")

@router.get("/{vertical_type}")
async def get_vertical_details(vertical_type: str):
    """Get detailed information for a specific vertical"""
    try:
        config = vertical_manager.load_vertical_config(vertical_type)
        catalog = vertical_manager.load_vertical_catalog(vertical_type)
        
        if not config:
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        return {
            "config": config.dict() if config else None,
            "catalog": catalog.dict() if catalog else None,
            "summary": vertical_manager.get_vertical_summary(vertical_type)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting vertical details: {e}")
        raise HTTPException(500, f"Failed to get details for {vertical_type}")

@router.post("/")
async def create_vertical(payload: Dict[str, Any]):
    """Create a new vertical configuration"""
    try:
        success = vertical_manager.create_new_vertical(payload)
        if not success:
            raise HTTPException(400, "Failed to create vertical")
        
        return {"message": "Vertical created successfully", "vertical_type": payload.get("vertical_type")}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating vertical: {e}")
        raise HTTPException(500, "Failed to create vertical")

@router.put("/{vertical_type}")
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

@router.get("/{vertical_type}/terminals")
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

@router.get("/{vertical_type}/catalog")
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

@router.post("/generate_terminals")
async def generate_terminals(payload: Dict[str, Any]):
    """Generate terminal configurations for a new chain with customizable naming"""
    try:
        chain_name = payload.get("chain_name")
        site_count = int(payload.get("site_count", 1))
        terminals_per_site = int(payload.get("terminals_per_site", 2))
        terminal_naming_per_site = payload.get("terminal_naming_per_site", [])
        
        if not chain_name:
            raise HTTPException(400, "chain_name is required")
        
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

@router.get("/{vertical_type}/rtsp_urls")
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

    
@router.get("/{vertical_type}/videos")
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

@router.post("/{vertical_type}/videos")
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

@router.delete("/{vertical_type}/videos/{filename}")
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

@router.put("/{vertical_type}/catalog")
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