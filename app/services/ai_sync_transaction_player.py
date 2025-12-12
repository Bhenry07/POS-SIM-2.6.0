"""
AI-Sync Transaction Player
Plays back AI-generated transactions synchronized with video playback
"""

import asyncio
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import time

from app.utils.enhanced_logger import get_enhanced_logger
from app.services.sender import send_tcp, send_tcp_sections
from app.services.formatters import format_transaction_v2

log = get_enhanced_logger("ai_sync_transaction_player")


class AISyncTransactionPlayer:
    """
    Plays back AI-generated transactions synchronized with video timestamps.
    Loads transaction metadata from JSON files and sends transactions at the
    correct time relative to video playback.
    """
    
    def __init__(self, metadata_path: str):
        """
        Initialize the AI-Sync transaction player.
        
        Args:
            metadata_path: Path to the JSON metadata file
        """
        self.metadata_path = Path(metadata_path)
        self.metadata: Dict[str, Any] = {}
        self.transactions: List[Dict[str, Any]] = []
        self.video_duration: float = 0.0
        self.fps: float = 0.0
        self.vertical_type: str = ""
        self.terminal_id: str = ""
        self.metadata_loaded: bool = False
        
        # Playback state
        self.is_playing = False
        self.playback_task: Optional[asyncio.Task] = None
        self.current_transaction_index = 0
        self.playback_start_time: float = 0.0
        self.video_loop_count = 0
    
    async def initialize(self):
        """Async initialization - must be called after __init__"""
        if not self.metadata_loaded:
            await self._load_metadata()
            self.metadata_loaded = True
    
    async def _load_metadata(self):
        """Load and parse JSON metadata file (async to avoid blocking)"""
        try:
            if not self.metadata_path.exists():
                raise FileNotFoundError(f"Metadata file not found: {self.metadata_path}")
            
            # Run blocking file I/O in thread pool
            def read_metadata():
                with open(self.metadata_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            
            import asyncio
            self.metadata = await asyncio.to_thread(read_metadata)
            
            # Extract key information
            video_info = self.metadata.get("video_file", {})
            self.video_duration = video_info.get("duration", 0.0)
            self.fps = video_info.get("fps", 30.0)
            self.vertical_type = video_info.get("vertical_type", "unknown")
            self.terminal_id = video_info.get("terminal_id", "TERMINAL01")
            
            # Load transactions and sort by timestamp
            self.transactions = sorted(
                self.metadata.get("transactions", []),
                key=lambda t: t.get("timestamp", 0.0)
            )
            
            log.info(f"Loaded metadata: {len(self.transactions)} transactions, "
                    f"duration: {self.video_duration}s, vertical: {self.vertical_type}")
            
        except Exception as e:
            log.error(f"Failed to load metadata from {self.metadata_path}: {e}")
            raise
    
    def get_metadata_summary(self) -> Dict[str, Any]:
        """Get summary information about the loaded metadata"""
        return {
            "metadata_path": str(self.metadata_path),
            "vertical_type": self.vertical_type,
            "terminal_id": self.terminal_id,
            "video_duration": self.video_duration,
            "fps": self.fps,
            "total_transactions": len(self.transactions),
            "video_file": self.metadata.get("video_file", {}),
            "zones": self.metadata.get("zones", []),
            "statistics": self.metadata.get("statistics", {})
        }
    
    async def start_playback(
        self,
        target_host: str,
        target_port: int,
        protocol: str = "tcp",
        loop_video: bool = True
    ):
        """
        Start playing back transactions.
        
        Args:
            target_host: Target host to send transactions to
            target_port: Target port
            protocol: Protocol to use (tcp/udp)
            loop_video: Whether to loop transactions when video loops
        """
        if self.is_playing:
            log.warning("Playback already in progress")
            return
        
        self.is_playing = True
        self.playback_start_time = time.time()
        self.current_transaction_index = 0
        self.video_loop_count = 0
        
        log.info(f"Starting AI-Sync playback: {len(self.transactions)} transactions "
                f"to {target_host}:{target_port}")
        
        # Start playback task
        self.playback_task = asyncio.create_task(
            self._playback_loop(target_host, target_port, protocol, loop_video)
        )
    
    async def stop_playback(self):
        """Stop transaction playback"""
        self.is_playing = False
        if self.playback_task and not self.playback_task.done():
            self.playback_task.cancel()
            try:
                await self.playback_task
            except asyncio.CancelledError:
                pass
        
        log.info("AI-Sync playback stopped")
    
    async def _playback_loop(
        self,
        target_host: str,
        target_port: int,
        protocol: str,
        loop_video: bool
    ):
        """Main playback loop that sends transactions at correct timestamps"""
        try:
            while self.is_playing:
                # Calculate current video timestamp
                elapsed_time = time.time() - self.playback_start_time
                current_video_time = elapsed_time % self.video_duration if loop_video else elapsed_time
                
                # Check if video has looped
                current_loop = int(elapsed_time / self.video_duration) if self.video_duration > 0 else 0
                if current_loop > self.video_loop_count:
                    self.video_loop_count = current_loop
                    self.current_transaction_index = 0
                    log.info(f"Video loop #{self.video_loop_count}")
                
                # Check if there are transactions to send at this timestamp
                transactions_to_send = []
                while self.current_transaction_index < len(self.transactions):
                    txn = self.transactions[self.current_transaction_index]
                    txn_timestamp = txn.get("timestamp", 0.0)
                    
                    # Account for slight timing variations (within 0.5 seconds)
                    if txn_timestamp <= current_video_time + 0.5:
                        transactions_to_send.append(txn)
                        self.current_transaction_index += 1
                    else:
                        break
                
                # Send any transactions that are due
                for txn in transactions_to_send:
                    await self._send_transaction(txn, target_host, target_port, protocol)
                
                # If no more transactions and not looping, stop
                if not loop_video and self.current_transaction_index >= len(self.transactions):
                    log.info("All transactions sent, stopping playback")
                    self.is_playing = False
                    break
                
                # Sleep for a short interval before checking again
                await asyncio.sleep(0.1)
                
        except asyncio.CancelledError:
            log.info("Playback cancelled")
            raise
        except Exception as e:
            log.error(f"Error in playback loop: {e}", exc_info=True)
            self.is_playing = False
    
    async def _send_transaction(
        self,
        transaction: Dict[str, Any],
        target_host: str,
        target_port: int,
        protocol: str
    ):
        """
        Send a single transaction.
        
        Args:
            transaction: Transaction data from metadata
            target_host: Target host
            target_port: Target port  
            protocol: Protocol (tcp/udp)
        """
        try:
            # Build transaction in Searchlight format
            searchlight_txn = self._build_searchlight_transaction(transaction)
            
            # Format the transaction
            formatted_txn = format_transaction_v2(searchlight_txn)
            
            # Send the transaction
            if protocol.lower() == "tcp":
                success = await send_tcp(
                    txn=formatted_txn,
                    host=target_host,
                    port=target_port
                )
            else:
                # UDP sending would go here
                log.warning(f"UDP protocol not implemented yet")
                success = False
            
            if success:
                log.info(f"[AI-SYNC] Sent transaction {transaction.get('transaction_id')} "
                        f"at timestamp {transaction.get('timestamp')}s")
            else:
                log.warning(f"[AI-SYNC] Failed to send transaction {transaction.get('transaction_id')}")
                
        except Exception as e:
            log.error(f"Error sending transaction: {e}", exc_info=True)
    
    def _build_searchlight_transaction(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build a transaction in Searchlight format from metadata.
        
        Args:
            transaction: Transaction data from JSON metadata
            
        Returns:
            Transaction dict in Searchlight format
        """
        from datetime import datetime, timezone
        from decimal import Decimal
        
        # Check if transaction already has searchlight format
        if transaction.get("searchlight_format"):
            # Already formatted, parse it
            return self._parse_searchlight_format(transaction["searchlight_format"])
        
        # Build from transaction data
        transaction_data = transaction.get("transaction_data", {})
        zone_name = transaction.get("zone_name", "ZONE_01")
        timestamp_seconds = transaction.get("timestamp", 0.0)
        
        # Generate transaction based on vertical type and zone
        txn = {
            "terminal_id": self.terminal_id,
            "transaction_id": transaction.get("transaction_id", f"TXN_{int(time.time())}"),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "items": []
        }
        
        # Get transaction type from zone or metadata
        zone_type = transaction.get("zone_type", transaction_data.get("zone_type", ""))
        
        if self.vertical_type == "banking":
            txn["items"] = self._generate_banking_items(zone_type, transaction_data)
        elif self.vertical_type == "retail":
            txn["items"] = self._generate_retail_items(transaction_data)
        elif self.vertical_type == "qsr":
            txn["items"] = self._generate_qsr_items(transaction_data)
        else:
            # Default generic transaction
            amount = transaction_data.get("amount", transaction.get("metadata", {}).get("amount", 100.0))
            txn["items"] = [
                {"name": f"Transaction at {zone_name}", "qty": 1, "price": float(amount)}
            ]
        
        # Calculate totals
        subtotal = sum(item["qty"] * item["price"] for item in txn["items"])
        tax = round(subtotal * 0.13, 2)  # 13% tax
        total = round(subtotal + tax, 2)
        
        txn["subtotal"] = subtotal
        txn["tax"] = tax
        txn["total"] = total
        txn["payment_method"] = transaction_data.get("payment_method", "CARD")
        
        return txn
    
    def _generate_banking_items(self, zone_type: str, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate banking transaction items"""
        import random
        
        if "atm" in zone_type.lower():
            # ATM transaction
            transaction_types = ["withdrawal", "deposit", "balance_inquiry", "transfer"]
            txn_type = data.get("transaction_type", random.choice(transaction_types))
            
            if txn_type == "withdrawal":
                amount = data.get("amount", random.choice([20, 40, 60, 80, 100, 200]))
                return [{"name": "Cash Withdrawal", "qty": 1, "price": float(amount)}]
            elif txn_type == "deposit":
                amount = data.get("amount", random.uniform(50, 1000))
                return [{"name": "Cash Deposit", "qty": 1, "price": float(amount)}]
            elif txn_type == "balance_inquiry":
                return [{"name": "Balance Inquiry", "qty": 1, "price": 0.0}]
            elif txn_type == "transfer":
                amount = data.get("amount", random.uniform(100, 5000))
                return [{"name": "Transfer", "qty": 1, "price": float(amount)}]
        else:
            # Teller transaction
            amount = data.get("amount", random.uniform(100, 5000))
            return [{"name": "Teller Transaction", "qty": 1, "price": float(amount)}]
        
        return [{"name": "Banking Service", "qty": 1, "price": 0.0}]
    
    def _generate_retail_items(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate retail transaction items"""
        import random
        
        # Common retail items
        retail_items = [
            {"name": "MILK GALLON", "price": 3.99},
            {"name": "BREAD WHEAT", "price": 2.49},
            {"name": "EGGS DOZEN", "price": 4.29},
            {"name": "BANANAS LB", "price": 0.59},
            {"name": "APPLES LB", "price": 1.99},
            {"name": "ORANGE JUICE", "price": 5.99},
            {"name": "CEREAL BOX", "price": 4.79},
        ]
        
        # Generate 1-5 items
        num_items = random.randint(1, 5)
        items = []
        for _ in range(num_items):
            item = random.choice(retail_items)
            items.append({
                "name": item["name"],
                "qty": random.randint(1, 3),
                "price": item["price"]
            })
        
        return items
    
    def _generate_qsr_items(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate QSR transaction items"""
        import random
        
        # Common QSR items
        qsr_items = [
            {"name": "HAMBURGER", "price": 5.99},
            {"name": "CHEESEBURGER", "price": 6.49},
            {"name": "FRIES MEDIUM", "price": 2.49},
            {"name": "SODA LARGE", "price": 1.99},
            {"name": "CHICKEN SANDWICH", "price": 6.99},
            {"name": "SHAKE VANILLA", "price": 3.99},
        ]
        
        # Generate combo meal (2-4 items)
        num_items = random.randint(2, 4)
        items = []
        for _ in range(num_items):
            item = random.choice(qsr_items)
            items.append({
                "name": item["name"],
                "qty": 1,
                "price": item["price"]
            })
        
        return items
    
    def _parse_searchlight_format(self, searchlight_text: str) -> Dict[str, Any]:
        """Parse a transaction that's already in Searchlight TXT format"""
        # This is a placeholder - would need actual parsing logic
        # For now, return a default transaction
        return {
            "terminal_id": self.terminal_id,
            "transaction_id": f"TXN_{int(time.time())}",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "items": [{"name": "Transaction", "qty": 1, "price": 100.0}],
            "subtotal": 100.0,
            "tax": 13.0,
            "total": 113.0,
            "payment_method": "CARD"
        }


# Global singleton manager
class AISyncPlayerManager:
    """Manages multiple AI-Sync players for different terminals"""
    
    def __init__(self):
        self.players: Dict[str, AISyncTransactionPlayer] = {}
    
    async def create_player(self, terminal_id: str, metadata_path: str) -> AISyncTransactionPlayer:
        """Create or get a player for a terminal (async)"""
        player = AISyncTransactionPlayer(metadata_path)
        await player.initialize()  # Load metadata asynchronously
        self.players[terminal_id] = player
        log.info(f"Created AI-Sync player for terminal {terminal_id}")
        return player
    
    def get_player(self, terminal_id: str) -> Optional[AISyncTransactionPlayer]:
        """Get player for a terminal"""
        return self.players.get(terminal_id)
    
    def remove_player(self, terminal_id: str):
        """Remove player for a terminal"""
        if terminal_id in self.players:
            del self.players[terminal_id]
            log.info(f"Removed AI-Sync player for terminal {terminal_id}")
    
    async def stop_all_players(self):
        """Stop all active players"""
        for player in self.players.values():
            await player.stop_playback()


# Global instance
ai_sync_player_manager = AISyncPlayerManager()
