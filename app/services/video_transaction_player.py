# app/services/video_transaction_player.py
"""
Video-Synced Transaction Player
Plays MP4 videos via RTSP while generating and sending synchronized transactions.
"""
import asyncio
import json
import time
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

from .transaction_generator import TransactionGenerator
from .sender import send_tcp, send_udp, _build_payload
from .rtsp_streamer import RTSPStreamManager, rtsp_manager
from ..utils.enhanced_logger import get_enhanced_logger

log = get_enhanced_logger("video_transaction_player")


class VideoTransactionPlayer:
    """Manages synchronized video playback and transaction generation."""
    
    def __init__(self):
        self.active_players: Dict[str, Dict[str, Any]] = {}
        self._lock = asyncio.Lock()
        
    async def start_playback(
        self,
        player_id: str,
        video_path: str,
        vertical_type: str,
        terminal_id: str,
        destination_ip: str,
        destination_port: int,
        protocol: str = "TCP",
        message_format: str = "JSON",
        rtsp_port: int = 8554,
        rtsp_stream_name: str = "live",
        transactions_per_minute: float = 2.0,
        loop: bool = True,
        **transaction_kwargs
    ) -> Dict[str, Any]:
        """
        Start video playback with synchronized transaction generation.
        
        Args:
            player_id: Unique identifier for this player
            video_path: Path to MP4 video file
            vertical_type: Type of business (banking/retail/qsr)
            terminal_id: Terminal identifier for transactions
            destination_ip: IP address to send transactions to
            destination_port: Port to send transactions to
            protocol: TCP or UDP
            message_format: JSON or TEXT
            rtsp_port: RTSP server port
            rtsp_stream_name: RTSP stream name
            transactions_per_minute: Average transaction rate
            loop: Whether to loop video and transactions
            **transaction_kwargs: Additional parameters for transaction generation
        
        Returns:
            Status dictionary
        """
        async with self._lock:
            if player_id in self.active_players:
                return {"success": False, "error": "Player already active"}
            
            video_file = Path(video_path)
            if not video_file.exists():
                return {"success": False, "error": f"Video file not found: {video_path}"}
            
            log.info(f"🎬 Starting playback: {player_id}")
            log.info(f"   Video: {video_path}")
            log.info(f"   Vertical: {vertical_type}")
            log.info(f"   Destination: {destination_ip}:{destination_port}")
            
            # Get video duration (we'll need ffprobe or similar)
            try:
                import subprocess
                result = subprocess.run(
                    [
                        "ffprobe",
                        "-v", "error",
                        "-show_entries", "format=duration",
                        "-of", "default=noprint_wrappers=1:nokey=1",
                        str(video_file)
                    ],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                duration = float(result.stdout.strip())
            except Exception as e:
                log.warning(f"Could not determine video duration: {e}, using 60s default")
                duration = 60.0
            
            log.info(f"   Duration: {duration}s")
            log.info(f"   Transaction Rate: {transactions_per_minute}/min")
            
            # Initialize transaction generator
            generator = TransactionGenerator(vertical_type, terminal_id)
            
            # Generate transactions for video duration
            transactions = generator.generate_transaction_stream(
                duration_seconds=int(duration),
                transactions_per_minute=transactions_per_minute,
                **transaction_kwargs
            )
            
            log.info(f"   Generated {len(transactions)} transactions")
            
            # Initialize RTSP streamer
            streamer = RTSPStreamManager()
            
            # Create player state
            player_state = {
                "video_path": str(video_file),
                "vertical_type": vertical_type,
                "terminal_id": terminal_id,
                "destination_ip": destination_ip,
                "destination_port": destination_port,
                "protocol": protocol.upper(),
                "message_format": message_format.upper(),
                "rtsp_port": rtsp_port,
                "rtsp_stream_name": rtsp_stream_name,
                "rtsp_url": f"rtsp://127.0.0.1:{rtsp_port}/{rtsp_stream_name}",
                "duration": duration,
                "transactions_per_minute": transactions_per_minute,
                "loop": loop,
                "transactions": transactions,
                "generator": generator,
                "streamer": streamer,
                "start_time": None,
                "current_loop": 0,
                "transactions_sent": 0,
                "total_amount": 0.0,
                "status": "STARTING",
                "task": None
            }
            
            self.active_players[player_id] = player_state
            
            # Start playback task
            task = asyncio.create_task(
                self._playback_loop(player_id)
            )
            player_state["task"] = task
            
            return {
                "success": True,
                "player_id": player_id,
                "rtsp_url": player_state["rtsp_url"],
                "duration": duration,
                "transaction_count": len(transactions),
                "status": "STARTING"
            }
    
    async def _playback_loop(self, player_id: str):
        """Main playback loop for video and transactions."""
        player = self.active_players.get(player_id)
        if not player:
            return
        
        try:
            while True:
                player["status"] = "PLAYING"
                player["start_time"] = time.time()
                player["current_loop"] += 1
                
                log.info(f"🎥 Loop {player['current_loop']} starting for {player_id}")
                
                # Start video streaming using RTSPStreamManager
                rtsp_url = player["rtsp_url"]
                result = player["streamer"].start_stream(
                    video=player["video_path"],
                    url=rtsp_url
                )
                
                if result.get("status") not in ["started", "already_running"]:
                    log.error(f"Failed to start stream: {result}")
                    break
                
                # Start transaction sending
                txn_task = asyncio.create_task(
                    self._send_transactions(player_id)
                )
                
                # Wait for transactions to complete (video loops in background)
                await txn_task
                
                log.info(f"✓ Loop {player['current_loop']} completed for {player_id}")
                
                # Check if should loop
                if not player.get("loop", False):
                    log.info(f"🛑 Playback complete (no loop) for {player_id}")
                    break
                
                # Brief pause between loops
                await asyncio.sleep(1)
                
        except asyncio.CancelledError:
            log.info(f"⏹️ Playback cancelled for {player_id}")
        except Exception as e:
            log.error(f"[ERROR] Playback error for {player_id}: {e}", exc_info=True)
            player["status"] = "ERROR"
        finally:
            # Cleanup
            try:
                player["streamer"].stop_stream(player["rtsp_url"])
            except Exception:
                pass
            player["status"] = "STOPPED"
    
    async def _send_transactions(self, player_id: str):
        """Send transactions synchronized with video playback."""
        player = self.active_players.get(player_id)
        if not player:
            return
        
        start_time = player["start_time"]
        transactions = player["transactions"]
        
        log.info(f"💳 Starting transaction stream for {player_id} ({len(transactions)} txns)")
        
        txn_index = 0
        
        while txn_index < len(transactions):
            # Get elapsed time
            elapsed = time.time() - start_time
            
            # Check if it's time to send next transaction
            txn = transactions[txn_index]
            txn_time = txn["relativeTimestamp"]
            
            if elapsed >= txn_time:
                # Update timestamp to current time
                txn["timestamp"] = datetime.now().isoformat()
                txn["internalStartUTC"] = int(time.time() * 1000)
                
                # Send transaction
                success = await self._send_single_transaction(
                    txn,
                    player["destination_ip"],
                    player["destination_port"],
                    player["protocol"],
                    player["message_format"]
                )
                
                if success:
                    player["transactions_sent"] += 1
                    player["total_amount"] += txn.get("amount", 0)
                    
                    log.debug(
                        f"✓ Sent txn {txn_index + 1}/{len(transactions)} "
                        f"(${txn.get('amount', 0):.2f}) at {elapsed:.1f}s"
                    )
                else:
                    log.warning(f"Failed to send transaction {txn_index + 1}")
                
                txn_index += 1
            else:
                # Wait a bit before checking again
                wait_time = min(0.1, txn_time - elapsed)
                await asyncio.sleep(wait_time)
        
        log.info(
            f"✓ Transaction stream complete for {player_id}: "
            f"{player['transactions_sent']} sent, ${player['total_amount']:.2f} total"
        )
    
    async def _send_single_transaction(
        self,
        txn: Dict[str, Any],
        host: str,
        port: int,
        protocol: str,
        message_format: str
    ) -> bool:
        """Send a single transaction."""
        try:
            # Build payload
            sections = _build_payload(txn, message_format, "")
            
            # Combine sections into single payload
            if isinstance(sections, list):
                payload = b"".join(sections)
            else:
                payload = sections
            
            # Send based on protocol
            if protocol == "TCP":
                success, _ = await send_tcp(host, port, payload)
            elif protocol == "UDP":
                success, _ = await send_udp(host, port, payload)
            else:
                log.error(f"Unknown protocol: {protocol}")
                return False
            
            return success
            
        except Exception as e:
            log.error(f"Error sending transaction: {e}", exc_info=True)
            return False
    
    async def stop_playback(self, player_id: str) -> Dict[str, Any]:
        """Stop playback for a player."""
        async with self._lock:
            player = self.active_players.get(player_id)
            if not player:
                return {"success": False, "error": "Player not found"}
            
            log.info(f"🛑 Stopping playback: {player_id}")
            
            # Cancel task
            if player.get("task"):
                player["task"].cancel()
                try:
                    await player["task"]
                except asyncio.CancelledError:
                    pass
            
            # Stop streaming
            try:
                await player["streamer"].stop_stream(player["rtsp_stream_name"])
            except Exception as e:
                log.warning(f"Error stopping stream: {e}")
            
            player["status"] = "STOPPED"
            
            return {
                "success": True,
                "player_id": player_id,
                "loops_completed": player["current_loop"],
                "transactions_sent": player["transactions_sent"],
                "total_amount": player["total_amount"]
            }
    
    async def get_status(self, player_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a player."""
        player = self.active_players.get(player_id)
        if not player:
            return None
        
        elapsed = 0
        if player["start_time"]:
            elapsed = time.time() - player["start_time"]
        
        return {
            "player_id": player_id,
            "status": player["status"],
            "vertical_type": player["vertical_type"],
            "terminal_id": player["terminal_id"],
            "rtsp_url": player["rtsp_url"],
            "current_loop": player["current_loop"],
            "elapsed_time": round(elapsed, 1),
            "duration": player["duration"],
            "transactions_sent": player["transactions_sent"],
            "total_transactions": len(player["transactions"]),
            "total_amount": round(player["total_amount"], 2),
            "loop_enabled": player["loop"]
        }
    
    async def list_players(self) -> List[Dict[str, Any]]:
        """List all active players."""
        players = []
        for player_id in list(self.active_players.keys()):
            status = await self.get_status(player_id)
            if status:
                players.append(status)
        return players


# Global instance
_player_instance = None

def get_player() -> VideoTransactionPlayer:
    """Get global player instance."""
    global _player_instance
    if _player_instance is None:
        _player_instance = VideoTransactionPlayer()
    return _player_instance
