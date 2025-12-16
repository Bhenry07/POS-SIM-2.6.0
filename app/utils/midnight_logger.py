"""
Midnight Diagnostic Logger
Logs detailed information around midnight to diagnose freezing issues
"""
import logging
from datetime import datetime
from pathlib import Path

# Create dedicated midnight logger
midnight_logger = logging.getLogger('midnight_diagnostics')
midnight_logger.setLevel(logging.DEBUG)

# Create log directory if it doesn't exist
log_dir = Path(__file__).parent.parent.parent / 'logs'
log_dir.mkdir(exist_ok=True)

# Create file handler for midnight diagnostics
midnight_log_file = log_dir / 'midnight_diagnostics.log'
file_handler = logging.FileHandler(midnight_log_file, encoding='utf-8')
file_handler.setLevel(logging.DEBUG)

# Create formatter with timestamp
formatter = logging.Formatter(
    '%(asctime)s.%(msecs)03d [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
file_handler.setFormatter(formatter)

# Add handler to logger
midnight_logger.addHandler(file_handler)

def log_midnight_event(event_type: str, message: str, **kwargs):
    """
    Log midnight-related events with context
    
    Args:
        event_type: Type of event (e.g., 'DATE_CHANGE', 'HEARTBEAT', 'TRANSACTION')
        message: Event message
        **kwargs: Additional context to log
    """
    current_time = datetime.now()
    hour = current_time.hour
    minute = current_time.minute
    
    # Only log if we're near midnight (23:45 to 00:15)
    if not ((hour == 23 and minute >= 45) or (hour == 0 and minute <= 15)):
        return
    
    context_str = " | ".join([f"{k}={v}" for k, v in kwargs.items()]) if kwargs else ""
    log_msg = f"[{event_type}] {message}"
    if context_str:
        log_msg += f" | {context_str}"
    
    midnight_logger.warning(log_msg)

def log_system_state(component: str):
    """Log current system state for a component"""
    import threading
    import asyncio
    
    try:
        thread_count = threading.active_count()
        thread_names = [t.name for t in threading.enumerate()]
        
        context = {
            'component': component,
            'threads': thread_count,
            'thread_names': str(thread_names[:5]),  # First 5 threads
        }
        
        # Try to get event loop info
        try:
            loop = asyncio.get_event_loop()
            context['loop_running'] = loop.is_running()
        except:
            context['loop_running'] = 'unknown'
        
        log_midnight_event('SYSTEM_STATE', f'System state check for {component}', **context)
    except Exception as e:
        midnight_logger.error(f"Failed to log system state: {e}")
