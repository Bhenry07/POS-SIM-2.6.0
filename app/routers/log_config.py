# app/routers/log_config.py
"""
Log Configuration API Endpoints
Allows runtime configuration of logging system
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Optional

router = APIRouter(prefix="/api/log-config", tags=["logging"])


class LogLevelUpdate(BaseModel):
    level: str  # "basic" or "enhanced"


class CategoryToggle(BaseModel):
    category: str
    enabled: bool


class LogRetentionConfig(BaseModel):
    retention_days: int


@router.get("/stats")
async def get_log_stats() -> Dict:
    """Get statistics about log files"""
    try:
        from app.utils.enhanced_logger import get_log_stats
        return get_log_stats()
    except Exception as e:
        raise HTTPException(500, f"Failed to get log stats: {e}")


@router.get("/statistics")
async def get_log_statistics() -> Dict:
    """Get detailed log statistics for dashboard - counts log entries per category"""
    try:
        from pathlib import Path
        
        logs_dir = Path("Logs")
        categories = {}
        
        # Count files in each log category directory
        log_categories = [
            "AI Logs", "Analytics Logs", "API Logs", "Debug Logs",
            "Error Logs", "RTSP Logs", "System Logs", "Transaction Logs", "Video Logs"
        ]
        
        for category in log_categories:
            category_path = logs_dir / category
            if category_path.exists() and category_path.is_dir():
                # Count log files (not directories)
                log_files = [f for f in category_path.iterdir() if f.is_file() and f.suffix == '.log']
                categories[category] = {
                    "count": len(log_files),
                    "path": str(category_path)
                }
            else:
                categories[category] = {
                    "count": 0,
                    "path": str(category_path)
                }
        
        return {
            "success": True,
            "categories": categories,
            "total_categories": len(categories)
        }
    except Exception as e:
        raise HTTPException(500, f"Failed to get log statistics: {e}")


@router.post("/level")
async def set_log_level(update: LogLevelUpdate):
    """Set global log level (basic or enhanced)"""
    try:
        if update.level.lower() not in ["basic", "enhanced"]:
            raise HTTPException(400, "Level must be 'basic' or 'enhanced'")
        
        from app.utils.enhanced_logger import set_global_log_level
        set_global_log_level(update.level)
        
        # Save to debug config
        from app.utils.debug_config import debug_config
        debug_config.update_settings({"log_level": update.level.lower()})
        
        return {"ok": True, "level": update.level.lower()}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Failed to set log level: {e}")


@router.post("/category/toggle")
async def toggle_category(toggle: CategoryToggle):
    """Enable or disable a log category"""
    try:
        from app.utils.debug_config import debug_config
        from app.utils.enhanced_logger import LOG_CATEGORIES
        
        if toggle.category not in LOG_CATEGORIES:
            raise HTTPException(400, f"Invalid category: {toggle.category}")
        
        # Update debug config
        category_key = f"log_category_{toggle.category}"
        debug_config.update_settings({category_key: toggle.enabled})
        
        return {
            "ok": True,
            "category": toggle.category,
            "enabled": toggle.enabled
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Failed to toggle category: {e}")


@router.get("/categories")
async def get_categories() -> Dict:
    """Get all log categories and their status"""
    try:
        from app.utils.enhanced_logger import LOG_CATEGORIES
        from app.utils.debug_config import debug_config
        
        categories = {}
        for category, directory in LOG_CATEGORIES.items():
            categories[category] = {
                "directory": directory,
                "enabled": debug_config.is_category_enabled(category)
            }
        
        return categories
    except Exception as e:
        raise HTTPException(500, f"Failed to get categories: {e}")


@router.post("/cleanup")
async def cleanup_old_logs(config: Optional[LogRetentionConfig] = None):
    """Clean up log files older than retention period"""
    try:
        from app.utils.enhanced_logger import cleanup_old_logs
        
        retention_days = config.retention_days if config else 30
        
        if retention_days < 1:
            raise HTTPException(400, "Retention days must be at least 1")
        
        result = cleanup_old_logs(retention_days)
        
        return {
            "ok": True,
            "deleted_count": result["deleted_count"],
            "deleted_size_mb": result["deleted_size_mb"],
            "retention_days": retention_days
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Failed to cleanup logs: {e}")


@router.get("/config")
async def get_log_config() -> Dict:
    """Get current log configuration"""
    try:
        from app.utils.debug_config import debug_config
        from app.utils.enhanced_logger import LOG_CATEGORIES, MAX_FILE_SIZE, BACKUP_COUNT
        
        # Get category statuses
        categories = {}
        for category in LOG_CATEGORIES.keys():
            categories[category] = debug_config.is_category_enabled(category)
        
        return {
            "log_level": getattr(debug_config, "log_level", "basic"),
            "file_logging": debug_config.file_logging,
            "console_logging": debug_config.debug_console,
            "categories": categories,
            "max_file_size_mb": MAX_FILE_SIZE / (1024 * 1024),
            "backup_count": BACKUP_COUNT,
            "rotation_suffix": "alphabetic (_A, _B, _C...)"
        }
    except Exception as e:
        raise HTTPException(500, f"Failed to get log config: {e}")
