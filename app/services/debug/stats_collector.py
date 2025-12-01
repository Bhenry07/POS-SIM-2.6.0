"""
Debug Statistics Collector Service
Tracks system uptime, requests, warnings, and errors for the Debug Console
"""

import time
import threading
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from collections import defaultdict
from pathlib import Path
import json
import psutil
from app.utils.logger import get_logger

logger = get_logger("debug_stats")

class DebugStatsCollector:
    """
    Singleton service that collects and maintains debug statistics
    """
    _instance: Optional['DebugStatsCollector'] = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized'):
            return
        
        self._initialized = True
        self.start_time = time.time()
        self.app_start_time = datetime.now()
        
        # Daily counters (reset at midnight)
        self._daily_requests = 0
        self._daily_warnings = 0 
        self._daily_errors = 0
        self._last_reset_date = datetime.now().date()
        
        # Cumulative counters
        self._total_requests = 0
        self._total_warnings = 0
        self._total_errors = 0
        
        # Recent warnings/errors storage (keep last 100 of each)
        self._recent_warnings = []
        self._recent_errors = []
        self._max_recent_items = 100
        
        # Thread safety
        self._stats_lock = threading.Lock()
        
        # Persistence file path
        self.stats_file = Path("data/debug_stats.json")
        self.stats_file.parent.mkdir(exist_ok=True)
        
        # Load persisted stats
        self._load_stats()
        
        logger.info("Debug stats collector initialized")
    
    def _load_stats(self):
        """Load persisted statistics from disk"""
        try:
            # Always start fresh on server restart - only load cumulative totals for historical reference
            if self.stats_file.exists():
                with open(self.stats_file, 'r') as f:
                    data = json.load(f)
                
                # Keep cumulative totals from previous sessions for historical tracking
                self._total_requests = data.get('total_requests', 0)
                self._total_warnings = data.get('total_warnings', 0)
                self._total_errors = data.get('total_errors', 0)
                
                logger.info(f"Server started fresh - Total historical: {self._total_requests} transactions")
            
            # Always reset current session counters to 0 on server restart
            self._daily_requests = 0
            self._daily_warnings = 0
            self._daily_errors = 0
            self._last_reset_date = datetime.now().date()
            
            logger.info("Debug stats initialized: 0 transactions this session")
            
        except Exception as e:
            logger.error(f"Failed to load debug stats: {e}")
            # On error, start completely fresh
            self._daily_requests = 0
            self._daily_warnings = 0
            self._daily_errors = 0
            self._total_requests = 0
            self._total_warnings = 0
            self._total_errors = 0
    
    def _save_stats(self):
        """Persist statistics to disk"""
        try:
            data = {
                'last_reset_date': str(self._last_reset_date),
                'daily_requests': self._daily_requests,
                'daily_warnings': self._daily_warnings,
                'daily_errors': self._daily_errors,
                'total_requests': self._total_requests,
                'total_warnings': self._total_warnings,
                'total_errors': self._total_errors,
                'app_start_time': self.app_start_time.isoformat(),
                'last_updated': datetime.now().isoformat()
            }
            
            with open(self.stats_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save debug stats: {e}")
    
    def _check_daily_reset(self):
        """Check if we need to reset daily counters for a new day"""
        current_date = datetime.now().date()
        if current_date != self._last_reset_date:
            with self._stats_lock:
                self._daily_requests = 0
                self._daily_warnings = 0
                self._daily_errors = 0
                self._last_reset_date = current_date
                logger.info("Reset daily debug stats for new day")
                self._save_stats()
    
    def increment_request(self):
        """Increment request counter (kept for compatibility, but not used for transaction counting)"""
        # This method is kept for backward compatibility but we don't increment transaction count here
        pass
    
    def increment_transaction(self):
        """Increment POS transaction counter"""
        with self._stats_lock:
            self._check_daily_reset()
            self._daily_requests += 1  # We reuse the requests field for transactions
            self._total_requests += 1
            
            # Save stats every 10 transactions to avoid too much I/O
            if self._daily_requests % 10 == 0:
                self._save_stats()
    
    def increment_warning(self, message: str = None, source: str = None):
        """Increment warning counter and store recent warning"""
        with self._stats_lock:
            self._check_daily_reset()
            self._daily_warnings += 1
            self._total_warnings += 1
            
            # Store recent warning
            warning_entry = {
                "timestamp": datetime.now().isoformat(),
                "message": message or "Warning occurred",
                "source": source or "system"
            }
            self._recent_warnings.append(warning_entry)
            
            # Keep only the most recent items
            if len(self._recent_warnings) > self._max_recent_items:
                self._recent_warnings = self._recent_warnings[-self._max_recent_items:]
            
            self._save_stats()  # Save immediately for warnings/errors
    
    def increment_error(self, message: str = None, source: str = None):
        """Increment error counter and store recent error"""
        with self._stats_lock:
            self._check_daily_reset()
            self._daily_errors += 1
            self._total_errors += 1
            
            # Store recent error
            error_entry = {
                "timestamp": datetime.now().isoformat(),
                "message": message or "Error occurred",
                "source": source or "system"
            }
            self._recent_errors.append(error_entry)
            
            # Keep only the most recent items
            if len(self._recent_errors) > self._max_recent_items:
                self._recent_errors = self._recent_errors[-self._max_recent_items:]
            
            self._save_stats()  # Save immediately for warnings/errors
    
    def get_uptime_seconds(self) -> float:
        """Get uptime in seconds since app start"""
        return time.time() - self.start_time
    
    def get_uptime_formatted(self) -> str:
        """Get formatted uptime string"""
        uptime_seconds = self.get_uptime_seconds()
        
        if uptime_seconds < 60:
            return f"{int(uptime_seconds)}s"
        elif uptime_seconds < 3600:
            minutes = int(uptime_seconds // 60)
            return f"{minutes}m"
        elif uptime_seconds < 86400:
            hours = int(uptime_seconds // 3600)
            minutes = int((uptime_seconds % 3600) // 60)
            return f"{hours}h {minutes}m" if minutes > 0 else f"{hours}h"
        else:
            days = int(uptime_seconds // 86400)
            hours = int((uptime_seconds % 86400) // 3600)
            return f"{days}d {hours}h" if hours > 0 else f"{days}d"
    
    def get_stats(self) -> Dict[str, Any]:
        """Get current debug statistics"""
        with self._stats_lock:
            self._check_daily_reset()
            
            uptime_seconds = self.get_uptime_seconds()
            
            # Calculate some derived metrics
            avg_transactions_per_hour = 0
            if uptime_seconds > 0:
                avg_transactions_per_hour = (self._daily_requests / uptime_seconds) * 3600
            
            # Determine status labels
            uptime_label = "Stable" if uptime_seconds > 3600 else "Starting"
            if self._daily_errors > 0:
                uptime_label = "Issues"
            
            transactions_label = "POS transactions sent"
            if self._daily_requests > 100:
                transactions_label = "High transaction volume"
            elif self._daily_requests > 50:
                transactions_label = "Moderate transaction volume"
            
            warnings_label = "All clear"
            if self._daily_warnings > 10:
                warnings_label = "Active issues"
            elif self._daily_warnings > 0:
                warnings_label = "Minor issues"
            
            errors_label = "All clear"
            if self._daily_errors > 5:
                errors_label = "Critical issues"
            elif self._daily_errors > 0:
                errors_label = "Some errors"
            
            return {
                "uptime": {
                    "value": self.get_uptime_formatted(),
                    "seconds": int(uptime_seconds),
                    "label": uptime_label,
                    "since": self.app_start_time.strftime("%Y-%m-%d %H:%M:%S")
                },
                "requests": {
                    "value": self._daily_requests,
                    "label": transactions_label,
                    "total": self._total_requests,
                    "avg_per_hour": round(avg_transactions_per_hour, 1)
                },
                "warnings": {
                    "value": self._daily_warnings,
                    "label": warnings_label,
                    "total": self._total_warnings
                },
                "errors": {
                    "value": self._daily_errors,
                    "label": errors_label,
                    "total": self._total_errors
                },
                "system": {
                    "last_updated": datetime.now().isoformat(),
                    "memory_usage_mb": round(psutil.Process().memory_info().rss / 1024 / 1024, 1)
                }
            }
    
    def get_recent_warnings(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent warnings (newest first)"""
        with self._stats_lock:
            return list(reversed(self._recent_warnings[-limit:]))
    
    def get_recent_errors(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent errors (newest first)"""
        with self._stats_lock:
            return list(reversed(self._recent_errors[-limit:]))

# Global instance
_stats_collector = None

def get_stats_collector() -> DebugStatsCollector:
    """Get the global stats collector instance"""
    global _stats_collector
    if _stats_collector is None:
        _stats_collector = DebugStatsCollector()
    return _stats_collector