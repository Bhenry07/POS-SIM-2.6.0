"""
Debug Helper Functions
Conditional debug output functions controlled by debug configuration
"""

from app.utils.debug_config import debug_config
import sys
from typing import Any


def debug_print(*args, **kwargs):
    """
    Conditional print function that only outputs when debug_print is enabled
    
    Usage:
        debug_print("Debug message:", variable)
        debug_print(f"Processing {item}", flush=True)
    
    This replaces standard print() calls throughout the codebase for better control.
    """
    if debug_config.debug_print_enabled:
        print(*args, **kwargs)


def debug_console(*args, **kwargs):
    """
    Output to console only if console debugging is enabled
    
    Usage:
        debug_console("Console debug info:", data)
    """
    if debug_config.debug_console:
        print(*args, **kwargs, file=sys.stderr)


def format_debug_message(prefix: str, message: str, **context) -> str:
    """
    Format a debug message with prefix and optional context
    
    Args:
        prefix: Category or source prefix (e.g., "[RTSP]", "[AI-SYNC]")
        message: The debug message
        **context: Additional context key-value pairs
    
    Returns:
        Formatted debug string
    
    Usage:
        msg = format_debug_message("[RTSP]", "Stream started", terminal_id="T1", port=8554)
        # Output: "[RTSP] Stream started | terminal_id=T1 port=8554"
    """
    if context:
        context_str = " | " + " ".join(f"{k}={v}" for k, v in context.items())
        return f"{prefix} {message}{context_str}"
    return f"{prefix} {message}"


def should_log_category(category: str) -> bool:
    """
    Check if a specific log category should be logged
    
    Args:
        category: Log category name (ai, transaction, video, etc.)
    
    Returns:
        True if the category is enabled
    
    Usage:
        if should_log_category("rtsp"):
            logger.info("RTSP message")
    """
    return debug_config.is_category_enabled(category)


def conditional_log(logger, level: str, category: str, message: str, *args, **kwargs):
    """
    Log a message only if the category is enabled
    
    Args:
        logger: Python logger instance
        level: Log level (info, warning, error, debug)
        category: Log category (ai, transaction, video, etc.)
        message: Log message
        *args, **kwargs: Additional arguments for the logger
    
    Usage:
        conditional_log(logger, "info", "rtsp", "Stream started for %s", terminal_id)
    """
    if debug_config.is_category_enabled(category):
        log_func = getattr(logger, level.lower())
        log_func(message, *args, **kwargs)


# Convenience functions for common log levels
def debug_info(logger, category: str, message: str, *args, **kwargs):
    """Conditional info log"""
    conditional_log(logger, "info", category, message, *args, **kwargs)


def debug_warning(logger, category: str, message: str, *args, **kwargs):
    """Conditional warning log"""
    conditional_log(logger, "warning", category, message, *args, **kwargs)


def debug_error(logger, category: str, message: str, *args, **kwargs):
    """Conditional error log (always logged as 'error' is always enabled)"""
    conditional_log(logger, "error", category, message, *args, **kwargs)
