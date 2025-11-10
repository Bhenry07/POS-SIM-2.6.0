import logging
import os
from pathlib import Path
from logging.handlers import RotatingFileHandler
from .settings import settings

_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
}

# Define log categories and their directories
LOG_CATEGORIES = {
    "ai": "Logs/AI Logs",
    "transaction": "Logs/Transaction Logs",
    "video": "Logs/Video Logs",
    "analytics": "Logs/Analytics Logs",
    "rtsp": "Logs/RTSP Logs",
    "debug": "Logs/Debug Logs",
    "error": "Logs/Error Logs",
    "system": "Logs/System Logs",
    "api": "Logs/API Logs",
}

def _get_log_category(logger_name: str) -> str:
    """Determine log category based on logger name"""
    name_lower = logger_name.lower()
    
    # AI-related logs
    if any(x in name_lower for x in ["ai", "sync", "detection", "model"]):
        return "ai"
    
    # Transaction logs
    if any(x in name_lower for x in ["transaction", "searchlight", "payment"]):
        return "transaction"
    
    # Video logs
    if any(x in name_lower for x in ["video", "processing", "ffmpeg"]):
        return "video"
    
    # Analytics logs
    if any(x in name_lower for x in ["analytics", "feed", "orchestrator"]):
        return "analytics"
    
    # RTSP logs
    if any(x in name_lower for x in ["rtsp", "stream", "mediamtx"]):
        return "rtsp"
    
    # Debug logs
    if any(x in name_lower for x in ["debug", "stats"]):
        return "debug"
    
    # Error logs
    if any(x in name_lower for x in ["error", "exception"]):
        return "error"
    
    # API logs
    if any(x in name_lower for x in ["api", "router", "endpoint"]):
        return "api"
    
    # Default to system logs
    return "system"

def _ensure_log_directory(category: str) -> Path:
    """Ensure log directory exists and return path"""
    log_dir = Path(LOG_CATEGORIES.get(category, "Logs/System Logs"))
    log_dir.mkdir(parents=True, exist_ok=True)
    return log_dir

class DebugStatsHandler(logging.Handler):
    """
    Custom logging handler that tracks warning and error counts for debug stats
    """
    
    def emit(self, record):
        # Don't track debug_stats logger to avoid circular logging
        if record.name.startswith('debug_stats'):
            return
        
        try:
            if record.levelno >= logging.ERROR:
                from app.services.debug.stats_collector import get_stats_collector
                collector = get_stats_collector()
                collector.increment_error()
            elif record.levelno >= logging.WARNING:
                from app.services.debug.stats_collector import get_stats_collector
                collector = get_stats_collector()
                collector.increment_warning()
        except Exception:
            # Silently ignore errors in stats collection to avoid breaking logging
            pass

def get_logger(name: str, log_to_file: bool = True) -> logging.Logger:
    """
    Get or create a logger with appropriate handlers
    
    Args:
        name: Logger name (used to determine log category)
        log_to_file: Whether to add file handler (default True)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        # Console handler
        console_handler = logging.StreamHandler()
        fmt = "[%(asctime)s] %(levelname)s %(name)s: %(message)s"
        console_handler.setFormatter(logging.Formatter(fmt))
        logger.addHandler(console_handler)
        
        # File handler (rotating, organized by category)
        if log_to_file:
            category = _get_log_category(name)
            log_dir = _ensure_log_directory(category)
            
            # Sanitize logger name for filename
            safe_name = name.replace(".", "_").replace("/", "_").replace("\\", "_")
            log_file = log_dir / f"{safe_name}.log"
            
            # Rotating file handler (10MB per file, keep 5 backups)
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=10 * 1024 * 1024,  # 10MB
                backupCount=5,
                encoding='utf-8'
            )
            file_handler.setFormatter(logging.Formatter(
                "[%(asctime)s] %(levelname)s %(name)s: %(message)s"
            ))
            logger.addHandler(file_handler)
        
        # Debug stats handler (only add once)
        if not any(isinstance(h, DebugStatsHandler) for h in logger.handlers):
            stats_handler = DebugStatsHandler()
            logger.addHandler(stats_handler)
    
    # Use INFO as the default log level
    logger.setLevel(logging.INFO)
    return logger

# Create a main application logger
app_logger = get_logger("pos_sim_ui")
