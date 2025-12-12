"""
AI Sync Transaction Manager
Manages AI-synced transaction playback for multi-vertical system
"""

import asyncio
import json
from pathlib import Path
from typing import Dict, Optional, Any, List
from datetime import datetime

from app.utils.enhanced_logger import get_enhanced_logger
from app.services.ai_sync_transaction_player import AISyncTransactionPlayer

log = get_enhanced_logger("ai_sync_manager")


class AISyncManager:
    """
    Manages AI-synced transaction playback for terminals.
    Each terminal can have its own AI sync player running independently.
    """
    
    def __init__(self):
        # Terminal ID -> AISyncTransactionPlayer instance
        self.active_players: Dict[str, AISyncTransactionPlayer] = {}
        # Terminal ID -> asyncio.Task
        self.playback_tasks: Dict[str, asyncio.Task] = {}
        # Terminal ID -> status info
        self.terminal_status: Dict[str, Dict[str, Any]] = {}
        
    def is_terminal_active(self, terminal_id: str) -> bool:
        """Check if a terminal has an active AI sync player"""
        return terminal_id in self.active_players and self.playback_tasks.get(terminal_id) is not None
    
    def get_terminal_status(self, terminal_id: str) -> Dict[str, Any]:
        """Get status information for a terminal"""
        if terminal_id not in self.terminal_status:
            return {
                "terminal_id": terminal_id,
                "status": "stopped",
                "mode": "ai_sync",
                "is_active": False
            }
        return self.terminal_status[terminal_id]
    
    def get_all_statuses(self) -> List[Dict[str, Any]]:
        """Get status information for all active terminals"""
        return list(self.terminal_status.values())
    
    async def start_terminal(
        self,
        terminal_id: str,
        metadata_path: str,
        target_host: str,
        target_port: int,
        protocol: str = "tcp",
        loop_video: bool = True
    ) -> Dict[str, Any]:
        """
        Start AI sync playback for a terminal
        
        Args:
            terminal_id: Unique terminal identifier
            metadata_path: Path to JSON metadata file with AI-generated transactions
            target_host: Destination host for transactions
            target_port: Destination port for transactions
            protocol: Protocol to use (tcp/udp/http)
            loop_video: Whether to loop the video continuously
            
        Returns:
            Status dict with success/error information
        """
        try:
            # Stop existing player if running
            if self.is_terminal_active(terminal_id):
                log.info(f"Terminal {terminal_id} already active, stopping first...")
                await self.stop_terminal(terminal_id)
            
            # Validate metadata file exists
            metadata_file = Path(metadata_path)
            if not metadata_file.exists():
                raise FileNotFoundError(f"Metadata file not found: {metadata_path}")
            
            # Create new AI sync player
            log.info(f"Creating AI sync player for terminal {terminal_id}")
            log.info(f"  Metadata: {metadata_path}")
            log.info(f"  Target: {protocol}://{target_host}:{target_port}")
            
            player = AISyncTransactionPlayer(metadata_path)
            await player.initialize()  # Load metadata asynchronously
            self.active_players[terminal_id] = player
            
            # Get metadata summary for status
            summary = player.get_metadata_summary()
            
            # Update status
            self.terminal_status[terminal_id] = {
                "terminal_id": terminal_id,
                "status": "starting",
                "mode": "ai_sync",
                "is_active": True,
                "metadata_path": metadata_path,
                "target": f"{protocol}://{target_host}:{target_port}",
                "video_duration": summary.get("video_duration", 0),
                "total_transactions": summary.get("total_transactions", 0),
                "vertical_type": summary.get("vertical_type", "unknown"),
                "loop_enabled": loop_video,
                "started_at": datetime.now().isoformat()
            }
            
            # Start playback in background
            task = asyncio.create_task(
                player.start_playback(
                    target_host=target_host,
                    target_port=target_port,
                    protocol=protocol,
                    loop_video=loop_video
                )
            )
            self.playback_tasks[terminal_id] = task
            
            # Update status to running
            self.terminal_status[terminal_id]["status"] = "running"
            
            log.info(f"[AI-SYNC] Started for terminal {terminal_id}")
            log.info(f"   {summary.get('total_transactions', 0)} transactions over {summary.get('video_duration', 0)}s")
            
            return {
                "success": True,
                "terminal_id": terminal_id,
                "message": f"AI sync playback started for {terminal_id}",
                "metadata_summary": summary
            }
            
        except Exception as e:
            log.error(f"Failed to start AI sync for terminal {terminal_id}: {e}")
            
            # Update status to error
            self.terminal_status[terminal_id] = {
                "terminal_id": terminal_id,
                "status": "error",
                "mode": "ai_sync",
                "is_active": False,
                "error": str(e)
            }
            
            return {
                "success": False,
                "terminal_id": terminal_id,
                "error": str(e)
            }
    
    async def stop_terminal(self, terminal_id: str) -> Dict[str, Any]:
        """
        Stop AI sync playback for a terminal
        
        Args:
            terminal_id: Terminal identifier
            
        Returns:
            Status dict with success/error information
        """
        try:
            if terminal_id not in self.active_players:
                return {
                    "success": True,
                    "terminal_id": terminal_id,
                    "message": f"Terminal {terminal_id} was not active"
                }
            
            log.info(f"Stopping AI sync for terminal {terminal_id}")
            
            # Stop playback task
            if terminal_id in self.playback_tasks:
                task = self.playback_tasks[terminal_id]
                if not task.done():
                    task.cancel()
                    try:
                        await task
                    except asyncio.CancelledError:
                        pass
                del self.playback_tasks[terminal_id]
            
            # Stop player
            player = self.active_players[terminal_id]
            await player.stop_playback()
            
            # Clean up
            del self.active_players[terminal_id]
            
            # Update status
            if terminal_id in self.terminal_status:
                self.terminal_status[terminal_id].update({
                    "status": "stopped",
                    "is_active": False,
                    "stopped_at": datetime.now().isoformat()
                })
            
            log.info(f"[AI-SYNC] Stopped for terminal {terminal_id}")
            
            return {
                "success": True,
                "terminal_id": terminal_id,
                "message": f"AI sync playback stopped for {terminal_id}"
            }
            
        except Exception as e:
            log.error(f"Failed to stop AI sync for terminal {terminal_id}: {e}")
            return {
                "success": False,
                "terminal_id": terminal_id,
                "error": str(e)
            }
    
    async def stop_all_terminals(self) -> Dict[str, Any]:
        """Stop all active AI sync players"""
        results = []
        terminal_ids = list(self.active_players.keys())
        
        for terminal_id in terminal_ids:
            result = await self.stop_terminal(terminal_id)
            results.append(result)
        
        success_count = sum(1 for r in results if r.get("success"))
        
        return {
            "success": True,
            "message": f"Stopped {success_count}/{len(terminal_ids)} terminals",
            "results": results
        }
    
    def get_terminal_metadata_summary(self, terminal_id: str) -> Optional[Dict[str, Any]]:
        """Get metadata summary for a terminal if active"""
        if terminal_id in self.active_players:
            return self.active_players[terminal_id].get_metadata_summary()
        return None


# Global singleton instance
ai_sync_manager = AISyncManager()
