import logging
import os
import atexit
import threading
from pathlib import Path
from logging.handlers import RotatingFileHandler
from .settings import settings
from .debug_config import debug_config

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

class ThreadSafeRotatingFileHandler(RotatingFileHandler):
    """
    Thread-safe rotating file handler with explicit rotation locking.
    Prevents deadlock during concurrent rotation attempts.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._rotation_lock = threading.Lock()
    
    def emit(self, record):
        """
        Emit a record with thread-safe rotation.
        """
        try:
            if self.shouldRollover(record):
                with self._rotation_lock:
                    # Double-check after acquiring lock
                    if self.shouldRollover(record):
                        self.doRollover()
            super().emit(record)
        except Exception:
            self.handleError(record)

class DebugStatsHandler(logging.Handler):
    """
    Custom logging handler that tracks warning and error counts for debug stats
    """
    
    def emit(self, record):
        # Don't track debug_stats logger to avoid circular logging
        if record.name.startswith('debug_stats'):
            return
        
        try:
            # Get message and source information
            message = record.getMessage()
            source = record.name
            
            if record.levelno >= logging.ERROR:
                from app.services.debug.stats_collector import get_stats_collector
                collector = get_stats_collector()
                collector.increment_error(message=message, source=source)
            elif record.levelno >= logging.WARNING:
                from app.services.debug.stats_collector import get_stats_collector
                collector = get_stats_collector()
                collector.increment_warning(message=message, source=source)
        except Exception:
            # Silently ignore errors in stats collection to avoid breaking logging
            pass

# Global file handlers cache (direct handlers, no queue)
_file_handlers = {}  # (category, logger_name) -> ThreadSafeRotatingFileHandler
_handlers_lock = threading.Lock()

def _shutdown_handlers():
    """Close all file handlers on exit"""
    with _handlers_lock:
        for handler in _file_handlers.values():
            try:
                handler.close()
            except Exception:
                pass
        _file_handlers.clear()

# Register cleanup on exit
atexit.register(_shutdown_handlers)

def get_logger(name: str, log_to_file: bool = None) -> logging.Logger:
    """
    Get or create a logger with appropriate handlers
    
    Args:
        name: Logger name (used to determine log category)
        log_to_file: Whether to add file handler (None = use debug_config, True/False = override)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Determine category for this logger
    category = _get_log_category(name)
    
    # Check if this category is enabled
    if not debug_config.is_category_enabled(category):
        # Category disabled - set to WARNING to suppress most logs
        logger.setLevel(logging.WARNING)
        return logger
    
    if not logger.handlers:
        # Console handler (only if console debug enabled)
        if debug_config.debug_console:
            console_handler = logging.StreamHandler()
            fmt = "[%(asctime)s] %(levelname)s %(name)s: %(message)s"
            console_handler.setFormatter(logging.Formatter(fmt))
            logger.addHandler(console_handler)
        
        # File handler (rotating, organized by category)
        # Use debug_config if log_to_file is None, otherwise use explicit value
        should_log_to_file = debug_config.file_logging if log_to_file is None else log_to_file
        
        if should_log_to_file:
            category = _get_log_category(name)
            log_dir = _ensure_log_directory(category)
            
            # Sanitize logger name for filename
            safe_name = name.replace(".", "_").replace("/", "_").replace("\\", "_")
            log_file = log_dir / f"{safe_name}.log"
            
            # Create or reuse thread-safe file handler
            handler_key = (category, name)
            with _handlers_lock:
                if handler_key not in _file_handlers:
                    # Create thread-safe rotating file handler (direct, no queue)
                    file_handler = ThreadSafeRotatingFileHandler(
                        log_file,
                        maxBytes=10 * 1024 * 1024,  # 10MB
                        backupCount=5,
                        encoding='utf-8',
                        delay=True  # Delay file opening until first emit
                    )
                    file_handler.setFormatter(logging.Formatter(
                        "[%(asctime)s] %(levelname)s %(name)s: %(message)s"
                    ))
                    _file_handlers[handler_key] = file_handler
                else:
                    file_handler = _file_handlers[handler_key]
            
            # Add file handler directly to logger (thread-safe via rotation lock)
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
