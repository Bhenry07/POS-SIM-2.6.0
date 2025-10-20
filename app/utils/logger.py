import logging
from .settings import settings

_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
}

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

def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        # Console handler
        handler = logging.StreamHandler()
        fmt = "[%(asctime)s] %(levelname)s %(name)s: %(message)s"
        handler.setFormatter(logging.Formatter(fmt))
        logger.addHandler(handler)
        
        # Debug stats handler (only add once)
        if not any(isinstance(h, DebugStatsHandler) for h in logger.handlers):
            stats_handler = DebugStatsHandler()
            logger.addHandler(stats_handler)
    
    # Use INFO as the default log level
    logger.setLevel(logging.INFO)
    return logger
