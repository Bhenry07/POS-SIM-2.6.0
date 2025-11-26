"""
VM Protection Service - Monitors transaction load and prevents VM overload
"""

import time
import asyncio
import logging
from typing import Dict, List
from datetime import datetime, timedelta
import json
from pathlib import Path

logger = logging.getLogger(__name__)

class VMProtectionMonitor:
    def __init__(self):
        self.transaction_history: List[Dict] = []
        self.last_transaction_times: Dict[str, float] = {}
        self.alerts_sent: List[Dict] = []
        self.throttle_count: Dict[str, int] = {}  # Track throttle events per vertical
        self.max_transactions_per_minute = 600  # Increased safe limit (10 TPS)
        self.min_interval_seconds = 0.1  # Minimum 100ms between transactions (10 TPS max)
        
    def record_transaction(self, vertical_type: str, destination: str):
        """Record a transaction being sent"""
        now = time.time()
        
        # Record transaction
        transaction_record = {
            "timestamp": now,
            "vertical_type": vertical_type,
            "destination": destination,
            "datetime": datetime.now().isoformat()
        }
        
        # Keep only last 5 minutes of history
        cutoff = now - 300
        self.transaction_history = [
            t for t in self.transaction_history if t["timestamp"] > cutoff
        ]
        self.transaction_history.append(transaction_record)
        
        # Update last transaction time for this vertical
        self.last_transaction_times[vertical_type] = now
        
        # Check for overload
        self._check_overload_protection()
        
        logger.info(f"Transaction recorded: {vertical_type} -> {destination}")
        
    def _check_overload_protection(self):
        """Check if we're overwhelming the VM and log warnings"""
        now = time.time()
        
        # Count transactions in last minute
        recent_transactions = [
            t for t in self.transaction_history 
            if t["timestamp"] > now - 60
        ]
        
        if len(recent_transactions) > self.max_transactions_per_minute:
            alert = {
                "timestamp": now,
                "type": "overload_warning",
                "transaction_count": len(recent_transactions),
                "message": f"HIGH TRANSACTION VOLUME: {len(recent_transactions)} transactions in last minute (limit: {self.max_transactions_per_minute})"
            }
            
            logger.warning(alert["message"])
            self.alerts_sent.append(alert)
            
            # Log detailed breakdown
            vertical_counts = {}
            for txn in recent_transactions:
                vtype = txn["vertical_type"]
                vertical_counts[vtype] = vertical_counts.get(vtype, 0) + 1
            
            logger.warning(f"Transaction breakdown: {vertical_counts}")
    
    def should_throttle_vertical(self, vertical_type: str) -> bool:
        """Check if a vertical should be throttled to protect the VM"""
        if vertical_type not in self.last_transaction_times:
            return False
            
        time_since_last = time.time() - self.last_transaction_times[vertical_type]
        
        if time_since_last < self.min_interval_seconds:
            # Track throttle events
            self.throttle_count[vertical_type] = self.throttle_count.get(vertical_type, 0) + 1
            
            # Log only every 10th throttle to avoid log spam
            if self.throttle_count[vertical_type] % 10 == 1:
                logger.warning(
                    f"THROTTLING {vertical_type}: {time_since_last*1000:.1f}ms since last transaction "
                    f"(min: {self.min_interval_seconds*1000:.0f}ms) - throttled {self.throttle_count[vertical_type]} times"
                )
            return True
            
        return False
    
    def get_status_report(self) -> Dict:
        """Get current protection status"""
        now = time.time()
        
        # Recent activity
        recent_transactions = [
            t for t in self.transaction_history 
            if t["timestamp"] > now - 300  # Last 5 minutes
        ]
        
        # Recent alerts
        recent_alerts = [
            a for a in self.alerts_sent
            if a["timestamp"] > now - 3600  # Last hour
        ]
        
        return {
            "total_transactions_5min": len(recent_transactions),
            "transactions_per_minute": len([t for t in recent_transactions if t["timestamp"] > now - 60]),
            "alerts_last_hour": len(recent_alerts),
            "last_transaction_times": {
                vtype: datetime.fromtimestamp(ts).strftime("%H:%M:%S")
                for vtype, ts in self.last_transaction_times.items()
            },
            "protection_active": len(recent_transactions) > self.max_transactions_per_minute,
            "recommended_action": self._get_recommendation()
        }
    
    def _get_recommendation(self) -> str:
        """Get recommendation for protecting the VM"""
        now = time.time()
        recent_count = len([
            t for t in self.transaction_history 
            if t["timestamp"] > now - 60
        ])
        
        if recent_count > self.max_transactions_per_minute:
            return "REDUCE FREQUENCY - VM may be overloaded"
        elif recent_count > 1:
            return "MONITOR CLOSELY - Approaching safe limits"
        else:
            return "NORMAL OPERATION - VM load is safe"

# Global instance
vm_protection = VMProtectionMonitor()