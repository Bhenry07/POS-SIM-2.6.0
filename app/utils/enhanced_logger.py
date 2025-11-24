# app/utils/enhanced_logger.py
"""
Enhanced Logging System with Two-Tier Levels and File Rotation

Features:
- Basic vs Enhanced logging levels
- 500MB file size limits with alphabetic rotation (_A, _B, _C...)
- Standardized naming: ServiceName_YYYY-MM-DD_HHMMSS_X.log
- Per-category enable/disable from config
- Configurable log retention
"""

import logging
import os
from pathlib import Path
from logging.handlers import RotatingFileHandler
from datetime import datetime
from typing import Optional, Dict
from .settings import get_base_dir
from .debug_config import debug_config

# Log levels
BASIC = logging.INFO  # Basic: INFO and above (INFO, WARNING, ERROR, CRITICAL)
ENHANCED = logging.DEBUG  # Enhanced: DEBUG and above (everything)

# File size limits
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB
BACKUP_COUNT = 10  # Keep up to 10 rotation files (_A through _J)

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

# Active loggers cache
_loggers: Dict[str, logging.Logger] = {}


def _get_log_category(logger_name: str) -> str:
    """Determine log category based on logger name"""
    name_lower = logger_name.lower()
    
    # AI-related logs
    if any(x in name_lower for x in ["ai", "sync", "detection", "model"]):
        return "ai"
    
    # Transaction logs
    if any(x in name_lower for x in ["transaction", "searchlight", "payment", "sender"]):
        return "transaction"
    
    # Video logs
    if any(x in name_lower for x in ["video", "processing", "ffmpeg"]):
        return "video"
    
    # Analytics logs
    if any(x in name_lower for x in ["analytics", "feed", "orchestrator", "enhanced_analysis"]):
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


def _get_log_filename(name: str, category: str) -> str:
    """
    Generate standardized log filename with hourly timestamp
    Format: ServiceName_YYYY-MM-DD_HH.log (base name)
    With rotation: ServiceName_YYYY-MM-DD_HH_A.log, ServiceName_YYYY-MM-DD_HH_B.log, etc.
    
    Args:
        name: Logger name
        category: Log category
        
    Returns:
        Standardized filename
    """
    # Sanitize logger name for filename
    safe_name = name.replace(".", "_").replace("/", "_").replace("\\", "_")
    
    # Get current timestamp (hour precision)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H")
    
    # Generate base filename (without rotation suffix)
    filename = f"{safe_name}_{timestamp}.log"
    
    return filename


class AlphabeticRotatingFileHandler(RotatingFileHandler):
    """
    Custom rotating file handler that uses alphabetic suffixes (_A, _B, _C...)
    Creates new files hourly or when exceeding 500MB.
    Format: ServiceName_YYYY-MM-DD_HH.log or ServiceName_YYYY-MM-DD_HH_A.log
    """
    
    def __init__(self, filename, mode='a', maxBytes=0, backupCount=0, encoding=None, delay=False):
        """Initialize with alphabetic rotation"""
        # Store base filename without extension
        self.baseFilename_no_ext = os.path.splitext(filename)[0]
        self.extension = os.path.splitext(filename)[1]
        self.current_hour = datetime.now().hour
        self.current_date_hour = datetime.now().strftime("%Y-%m-%d_%H")
        super().__init__(filename, mode, maxBytes, backupCount, encoding, delay)
    
    def rotation_filename(self, default_name):
        """
        Generate rotation filename with alphabetic suffix
        Overrides parent method to use _A, _B, _C instead of .1, .2, .3
        """
        # Don't use the default_name, generate our own
        # Find the next available letter
        for i in range(self.backupCount):
            letter = chr(65 + i)  # A=65, B=66, C=67, etc.
            rotated_name = f"{self.baseFilename_no_ext}_{letter}{self.extension}"
            if not os.path.exists(rotated_name):
                return rotated_name
        
        # If all letters are used, overwrite _A
        return f"{self.baseFilename_no_ext}_A{self.extension}"
    
    def doRollover(self):
        """
        Perform a rollover with alphabetic naming
        """
        if self.stream:
            self.stream.close()
            self.stream = None
        
        # Find existing rotation files
        existing_rotations = []
        for i in range(self.backupCount):
            letter = chr(65 + i)
            rotated_name = f"{self.baseFilename_no_ext}_{letter}{self.extension}"
            if os.path.exists(rotated_name):
                existing_rotations.append((i, rotated_name))
        
        # If we have max backups, remove the oldest (highest letter)
        if len(existing_rotations) >= self.backupCount:
            # Remove the last one
            existing_rotations.sort(reverse=True)
            oldest = existing_rotations[0][1]
            if os.path.exists(oldest):
                os.remove(oldest)
        
        # Shift existing files up one letter
        # Sort in reverse so we don't overwrite
        existing_rotations.sort(reverse=True)
        for idx, old_file in existing_rotations:
            if idx + 1 < self.backupCount:
                new_letter = chr(65 + idx + 1)
                new_file = f"{self.baseFilename_no_ext}_{new_letter}{self.extension}"
                if os.path.exists(old_file):
                    os.rename(old_file, new_file)
        
        # Move current file to _A
        if os.path.exists(self.baseFilename):
            rotation_file = f"{self.baseFilename_no_ext}_A{self.extension}"
            if os.path.exists(rotation_file):
                os.remove(rotation_file)
            os.rename(self.baseFilename, rotation_file)
        
        # Open new log file
        if not self.delay:
            self.stream = self._open()
    
    def shouldRollover(self, record):
        """
        Determine if rollover should occur.
        Rollover happens when:
        1. File size exceeds maxBytes (500MB)
        2. Hour has changed (new hourly file needed)
        """
        # Check if hour has changed
        current_date_hour = datetime.now().strftime("%Y-%m-%d_%H")
        if current_date_hour != self.current_date_hour:
            # Hour changed - need new file
            return True
        
        # Check file size
        if self.stream is None:
            self.stream = self._open()
        if self.maxBytes > 0:
            self.stream.seek(0, 2)
            if self.stream.tell() >= self.maxBytes:
                return True
        return False
    
    def emit(self, record):
        """
        Emit a record, checking for hourly rollover.
        """
        try:
            # Check if we need to create a new hourly file
            current_date_hour = datetime.now().strftime("%Y-%m-%d_%H")
            if current_date_hour != self.current_date_hour:
                # Update to new hour
                self.current_date_hour = current_date_hour
                
                # Close current stream
                if self.stream:
                    self.stream.close()
                    self.stream = None
                
                # Update baseFilename to new hour
                # Extract service name from baseFilename_no_ext
                parts = self.baseFilename_no_ext.split("_")
                # Remove old timestamp (last 3 parts: YYYY-MM-DD, HH, and possibly rotation letter)
                if len(parts) >= 3:
                    # Check if last part is a rotation letter (single char A-J)
                    if len(parts[-1]) == 1 and parts[-1].isalpha():
                        service_name = "_".join(parts[:-3])
                    else:
                        service_name = "_".join(parts[:-2])
                else:
                    service_name = parts[0]
                
                # Build new filename for current hour
                self.baseFilename_no_ext = f"{service_name}_{current_date_hour}"
                self.baseFilename = f"{self.baseFilename_no_ext}{self.extension}"
                
                # Open new file
                self.stream = self._open()
            
            # Call parent emit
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


def get_enhanced_logger(
    name: str,
    log_level: str = "basic",
    log_to_file: bool = None
) -> logging.Logger:
    """
    Get or create an enhanced logger with two-tier levels and rotation
    
    Args:
        name: Logger name (used to determine log category)
        log_level: "basic" or "enhanced" (default: "basic")
        log_to_file: Whether to add file handler (None = use debug_config, True/False = override)
    
    Returns:
        Configured logger instance
    """
    # Return cached logger if exists
    cache_key = f"{name}_{log_level}"
    if cache_key in _loggers:
        return _loggers[cache_key]
    
    logger = logging.getLogger(cache_key)
    
    # Prevent propagation to avoid duplicate logs
    logger.propagate = False
    
    # Determine category for this logger
    category = _get_log_category(name)
    
    # Check if this category is enabled
    if not debug_config.is_category_enabled(category):
        # Category disabled - set to WARNING to suppress most logs
        logger.setLevel(logging.WARNING)
        _loggers[cache_key] = logger
        return logger
    
    # Clear existing handlers
    logger.handlers = []
    
    # Set log level based on tier
    if log_level.lower() == "enhanced":
        logger.setLevel(ENHANCED)  # DEBUG and above
    else:
        logger.setLevel(BASIC)  # INFO and above
    
    # Console handler (only if console debug enabled)
    if debug_config.debug_console:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logger.level)
        fmt = "[%(asctime)s] %(levelname)s %(name)s: %(message)s"
        console_handler.setFormatter(logging.Formatter(fmt))
        logger.addHandler(console_handler)
    
    # File handler (rotating, organized by category)
    should_log_to_file = debug_config.file_logging if log_to_file is None else log_to_file
    
    if should_log_to_file:
        log_dir = _ensure_log_directory(category)
        filename = _get_log_filename(name, category)
        log_file = log_dir / filename
        
        # Rotating file handler with alphabetic suffixes
        file_handler = AlphabeticRotatingFileHandler(
            str(log_file),
            maxBytes=MAX_FILE_SIZE,  # 500MB
            backupCount=BACKUP_COUNT,  # Keep up to 10 rotation files
            encoding='utf-8'
        )
        file_handler.setLevel(logger.level)
        file_handler.setFormatter(logging.Formatter(
            "[%(asctime)s] %(levelname)s %(name)s: %(message)s"
        ))
        logger.addHandler(file_handler)
    
    # Debug stats handler
    if not any(isinstance(h, DebugStatsHandler) for h in logger.handlers):
        stats_handler = DebugStatsHandler()
        stats_handler.setLevel(logging.WARNING)  # Only track warnings and errors
        logger.addHandler(stats_handler)
    
    # Cache the logger
    _loggers[cache_key] = logger
    
    return logger


def set_global_log_level(level: str):
    """
    Set log level for all existing loggers
    
    Args:
        level: "basic" or "enhanced"
    """
    target_level = ENHANCED if level.lower() == "enhanced" else BASIC
    
    for logger in _loggers.values():
        logger.setLevel(target_level)
        for handler in logger.handlers:
            if not isinstance(handler, DebugStatsHandler):
                handler.setLevel(target_level)


def get_log_stats() -> Dict:
    """
    Get statistics about log files
    
    Returns:
        Dictionary with log file counts and sizes per category
    """
    stats = {}
    
    for category, directory in LOG_CATEGORIES.items():
        log_dir = Path(directory)
        if not log_dir.exists():
            stats[category] = {"count": 0, "size_mb": 0}
            continue
        
        log_files = list(log_dir.glob("*.log"))
        total_size = sum(f.stat().st_size for f in log_files)
        
        stats[category] = {
            "count": len(log_files),
            "size_mb": round(total_size / (1024 * 1024), 2)
        }
    
    return stats


def cleanup_old_logs(retention_days: int = 30):
    """
    Clean up log files older than retention period
    
    Args:
        retention_days: Number of days to retain logs (default: 30)
    """
    from datetime import datetime, timedelta
    
    cutoff_time = datetime.now() - timedelta(days=retention_days)
    deleted_count = 0
    deleted_size = 0
    
    for category, directory in LOG_CATEGORIES.items():
        log_dir = Path(directory)
        if not log_dir.exists():
            continue
        
        for log_file in log_dir.glob("*.log"):
            # Check file modification time
            file_time = datetime.fromtimestamp(log_file.stat().st_mtime)
            
            if file_time < cutoff_time:
                file_size = log_file.stat().st_size
                log_file.unlink()
                deleted_count += 1
                deleted_size += file_size
    
    return {
        "deleted_count": deleted_count,
        "deleted_size_mb": round(deleted_size / (1024 * 1024), 2)
    }
