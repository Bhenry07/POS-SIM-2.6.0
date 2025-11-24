"""
File System Watchdog Service
Monitors critical directories for file changes and logs all activity.
"""

import asyncio
import time
from pathlib import Path
from typing import Dict, Set, Optional, List
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent

from app.utils.enhanced_logger import get_enhanced_logger
from app.utils.settings import get_base_dir

log = get_enhanced_logger("file_watchdog")


class FileWatchdogHandler(FileSystemEventHandler):
    """Handles file system events and logs them."""
    
    def __init__(self, watch_path: str, name: str):
        super().__init__()
        self.watch_path = watch_path
        self.name = name
        self.event_count = 0
        self.last_log_time = time.time()
        self.batch_events: List[str] = []
        
    def _log_event(self, event: FileSystemEvent, event_type: str):
        """Log a file system event."""
        self.event_count += 1
        
        # Get relative path for cleaner logs
        try:
            rel_path = Path(event.src_path).relative_to(get_base_dir())
            path_str = str(rel_path)
        except ValueError:
            path_str = event.src_path
            
        # Create event description
        event_desc = f"{event_type}: {path_str}"
        if hasattr(event, 'dest_path') and event.dest_path:
            try:
                dest_rel = Path(event.dest_path).relative_to(get_base_dir())
                event_desc += f" → {dest_rel}"
            except ValueError:
                event_desc += f" → {event.dest_path}"
        
        # Batch events to avoid log spam
        self.batch_events.append(event_desc)
        current_time = time.time()
        
        # Log batch every 5 seconds or when 10 events accumulated
        if (current_time - self.last_log_time > 5.0) or (len(self.batch_events) >= 10):
            if len(self.batch_events) == 1:
                log.info(f"[{self.name}] {self.batch_events[0]}")
            else:
                log.info(f"[{self.name}] {len(self.batch_events)} events:")
                for event in self.batch_events[:10]:  # Limit to 10 in log
                    log.info(f"  • {event}")
                if len(self.batch_events) > 10:
                    log.info(f"  ... and {len(self.batch_events) - 10} more")
            
            self.batch_events.clear()
            self.last_log_time = current_time
    
    def on_created(self, event):
        if not event.is_directory:
            self._log_event(event, "CREATED")
    
    def on_deleted(self, event):
        if not event.is_directory:
            self._log_event(event, "DELETED")
    
    def on_modified(self, event):
        if not event.is_directory:
            self._log_event(event, "MODIFIED")
    
    def on_moved(self, event):
        if not event.is_directory:
            self._log_event(event, "MOVED")


class FileWatchdog:
    """
    Monitors critical directories for file system changes.
    Logs all file operations for debugging and audit purposes.
    """
    
    def __init__(self):
        self.observers: Dict[str, Observer] = {}
        self.handlers: Dict[str, FileWatchdogHandler] = {}
        self.running = False
        
        # Define directories to watch
        base_dir = Path(get_base_dir())
        self.watch_dirs = {
            "outbox": base_dir / "data" / "outbox",
            "outgoing": base_dir / "data" / "outgoing",
            "video_staging_raw": base_dir / "data" / "video_staging" / "raw",
            "video_staging_analyzed": base_dir / "data" / "video_staging" / "analyzed",
            "video_staging_archived": base_dir / "data" / "video_staging" / "archived",
            "analytics_output": base_dir / "data" / "analytics_output",
            "automation": base_dir / "data" / "automation",
        }
        
    def start(self):
        """Start monitoring all configured directories."""
        if self.running:
            log.warning("File watchdog already running")
            return
        
        log.info("Starting file system watchdog...")
        
        # Create directories if they don't exist
        for name, path in self.watch_dirs.items():
            path.mkdir(parents=True, exist_ok=True)
        
        # Set up observers for each directory
        for name, path in self.watch_dirs.items():
            if path.exists():
                try:
                    handler = FileWatchdogHandler(str(path), name)
                    observer = Observer()
                    observer.schedule(handler, str(path), recursive=False)
                    observer.start()
                    
                    self.observers[name] = observer
                    self.handlers[name] = handler
                    
                    log.info(f"✓ Watching: {name} ({path.relative_to(get_base_dir())})")
                except Exception as e:
                    log.error(f"Failed to watch {name}: {e}", exc_info=True)
            else:
                log.warning(f"Directory not found: {name} ({path})")
        
        self.running = True
        log.info(f"File watchdog started - monitoring {len(self.observers)} directories")
    
    def stop(self):
        """Stop monitoring all directories."""
        if not self.running:
            return
        
        log.info("Stopping file system watchdog...")
        
        for name, observer in self.observers.items():
            try:
                observer.stop()
                observer.join(timeout=5.0)
                log.info(f"✓ Stopped watching: {name}")
            except Exception as e:
                log.error(f"Error stopping observer {name}: {e}")
        
        self.observers.clear()
        self.handlers.clear()
        self.running = False
        log.info("File watchdog stopped")
    
    def get_statistics(self) -> Dict[str, int]:
        """Get event counts for each watched directory."""
        stats = {}
        for name, handler in self.handlers.items():
            stats[name] = handler.event_count
        return stats
    
    def get_status(self) -> Dict[str, any]:
        """Get current watchdog status."""
        return {
            "running": self.running,
            "directories_watched": len(self.observers),
            "statistics": self.get_statistics(),
            "watch_dirs": {name: str(path) for name, path in self.watch_dirs.items()}
        }


# Global singleton instance
_watchdog_instance: Optional[FileWatchdog] = None


def get_file_watchdog() -> FileWatchdog:
    """Get or create the global file watchdog instance."""
    global _watchdog_instance
    if _watchdog_instance is None:
        _watchdog_instance = FileWatchdog()
    return _watchdog_instance


async def start_file_watchdog():
    """Start the file watchdog service."""
    watchdog = get_file_watchdog()
    watchdog.start()


async def stop_file_watchdog():
    """Stop the file watchdog service."""
    watchdog = get_file_watchdog()
    watchdog.stop()
