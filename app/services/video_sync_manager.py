"""
Video-Transaction Synchronization Manager

This service coordinates video playback with transaction generation to create
realistic POS simulation experiences where transactions occur at visually 
appropriate moments in the video content.
"""

import json
import asyncio
import time
from typing import Dict, List, Optional, Any
from pathlib import Path
from threading import Lock
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta

from app.utils.enhanced_logger import get_enhanced_logger
from app.services.rtsp_streamer import rtsp_manager
from app.services.automation.random_transaction import send_random_transaction
from app.services.vertical_manager import vertical_manager

logger = get_enhanced_logger("video_sync")

@dataclass
class TransactionCue:
    """Represents a specific moment in video when a transaction should occur"""
    timestamp: float  # Time in seconds from video start
    transaction_type: str  # "purchase", "return", "void", "random"
    terminal_id: Optional[str] = None  # Specific terminal, or None for random
    items: Optional[List[Dict]] = None  # Specific items, or None for random
    payment_method: str = "Cash"  # "Cash", "Credit", "Debit", etc.
    amount_range: Optional[tuple] = None  # (min, max) for random amounts
    description: str = ""  # Human-readable description

@dataclass
class VideoMetadata:
    """Metadata for a video file including transaction cues"""
    video_file: str
    duration: float  # Total duration in seconds
    fps: float = 30.0  # Frames per second
    sync_mode: str = "cues"  # "cues", "random", "hybrid"
    transaction_cues: List[TransactionCue] = None
    random_interval: float = 30.0  # For random/hybrid modes
    description: str = ""
    
    def __post_init__(self):
        if self.transaction_cues is None:
            self.transaction_cues = []

class VideoSyncManager:
    """Manages synchronization between video playback and transaction generation"""
    
    def __init__(self):
        self.active_syncs: Dict[str, Dict] = {}  # {rtsp_url: sync_info}
        self.lock = Lock()
        self.video_metadata_cache: Dict[str, VideoMetadata] = {}
        self.base_videos_dir = Path(__file__).parent.parent.parent / "videos"
        self.verticals_dir = Path(__file__).parent.parent.parent / "data" / "verticals"
        
    def load_video_metadata(self, video_path: str, vertical_type: str = None) -> Optional[VideoMetadata]:
        """Load metadata for a video file, checking both vertical-specific and global locations"""
        
        # Check cache first
        cache_key = f"{vertical_type}:{video_path}" if vertical_type else video_path
        if cache_key in self.video_metadata_cache:
            logger.info(f"📦 Using cached metadata for {video_path}")
            return self.video_metadata_cache[cache_key]
        
        # Determine metadata file path
        metadata_file = None
        video_file_name = Path(video_path).name
        base_name = Path(video_file_name).stem
        
        logger.info(f"🔍 Looking for metadata: {base_name}.json")
        
        # Priority 1: Vertical-specific metadata
        if vertical_type:
            vertical_metadata_dir = self.verticals_dir / vertical_type / "video_metadata"
            metadata_file = vertical_metadata_dir / f"{base_name}.json"
            logger.info(f"   Checking: {metadata_file}")
            
        # Priority 2: Global metadata
        if not metadata_file or not metadata_file.exists():
            global_metadata_dir = self.base_videos_dir / "metadata"
            metadata_file = global_metadata_dir / f"{base_name}.json"
            logger.info(f"   Checking: {metadata_file}")
        
        # Load or create default metadata
        if metadata_file and metadata_file.exists():
            try:
                logger.info(f"✓ Found metadata file: {metadata_file}")
                with open(metadata_file, 'r') as f:
                    data = json.load(f)
                
                sync_mode = data.get('sync_mode', 'random')
                logger.info(f"   Metadata contents: sync_mode={sync_mode}, cues={len(data.get('transaction_cues', []))}")
                
                # Convert transaction_cues or transactions to TransactionCue objects
                cues = []
                
                if sync_mode == "real_transactions":
                    # Convert real transaction data to cues
                    logger.info("   Converting real transaction data to cues...")
                    for txn in data.get('transactions', []):
                        # Create a TransactionCue with embedded real data
                        cue = TransactionCue(
                            timestamp=txn['video_timestamp'],
                            transaction_type=txn.get('transaction_type', 'unknown'),
                            terminal_id=txn.get('workstation'),
                            description=f"{txn.get('customer_name')} - ${txn.get('amount')}"
                        )
                        # Attach real transaction data to the cue
                        cue.real_transaction_data = txn
                        cues.append(cue)
                        logger.info(f"   - Real txn at {txn['video_timestamp']}s: {txn.get('customer_name')} (${txn.get('amount')})")
                else:
                    # Standard cue format
                    for cue_data in data.get('transaction_cues', []):
                        cues.append(TransactionCue(**cue_data))
                        logger.info(f"   - Cue at {cue_data.get('timestamp')}s: {cue_data.get('description')}")
                
                metadata = VideoMetadata(
                    video_file=video_file_name,
                    duration=data.get('duration', 60.0),
                    fps=data.get('fps', 30.0),
                    sync_mode=sync_mode,
                    transaction_cues=cues,
                    random_interval=data.get('random_interval', 30.0),
                    description=data.get('description', '')
                )
                
                logger.info(f"[VIDEO-SYNC] Loaded video metadata for {video_file_name}: {len(cues)} cues, {metadata.sync_mode} mode")
                
            except Exception as e:
                logger.error(f"[VIDEO-SYNC] Error loading metadata for {video_file_name}: {e}")
                metadata = self._create_default_metadata(video_file_name)
        else:
            logger.warning(f"[VIDEO-SYNC] No metadata found for {video_file_name}, using defaults")
            metadata = self._create_default_metadata(video_file_name)
        
        # Cache the metadata
        self.video_metadata_cache[cache_key] = metadata
        return metadata
    
    def _create_default_metadata(self, video_file: str) -> VideoMetadata:
        """Create default metadata for a video without specific cues"""
        return VideoMetadata(
            video_file=video_file,
            duration=60.0,  # Default 1 minute
            sync_mode="random",
            random_interval=30.0,
            description="Auto-generated metadata (no cues defined)"
        )
    
    async def start_synchronized_feed(self, rtsp_url: str, video_path: str, 
                                    terminals: List[str], vertical_type: str = None,
                                    sync_offset_seconds: float = 0.0,
                                    terminal_transaction_mode: str = None) -> Dict:
        """Start a synchronized video+transaction feed"""
        
        with self.lock:
            if rtsp_url in self.active_syncs:
                return {"success": False, "error": "Sync already active for this URL"}
        
        # Load video metadata
        metadata = self.load_video_metadata(video_path, vertical_type)
        if not metadata:
            return {"success": False, "error": "Could not load video metadata"}
        
        # Override random_interval from config if available
        if vertical_type:
            config = vertical_manager.load_vertical_config(vertical_type)
            if config:
                config_dict = config.dict() if hasattr(config, 'dict') else (config if isinstance(config, dict) else {})
                automation_settings = config_dict.get("automation_settings", {})
                frequency_seconds = automation_settings.get("transaction_frequency_seconds")
                if frequency_seconds:
                    metadata.random_interval = float(frequency_seconds)
                    logger.info(f"Using transaction frequency from config: {frequency_seconds}s (overriding metadata default)")
        
        # CRITICAL: Respect terminal's transaction_mode setting
        # If terminal config says "random", force random mode even if metadata has cues
        force_random_mode = (terminal_transaction_mode == "random")
        if force_random_mode:
            logger.info(f"Terminal configured for random mode - using {metadata.random_interval}s intervals (ignoring metadata cues)")
        
        # Build absolute path to video file
        if not Path(video_path).is_absolute():
            if vertical_type:
                # Look in vertical-specific videos directory
                abs_video_path = self.verticals_dir / vertical_type / "videos" / video_path
            else:
                # Fallback to global videos directory
                abs_video_path = self.base_videos_dir / video_path
            video_path_for_rtsp = str(abs_video_path)
        else:
            video_path_for_rtsp = video_path
        
        # Start RTSP stream (or verify it's already running)
        stream_result = rtsp_manager.start_stream(video_path_for_rtsp, rtsp_url)
        if stream_result.get('status') not in ['started', 'already_running']:
            return {"success": False, "error": f"Failed to start video stream: {stream_result}"}
        
        # Create sync info
        sync_info = {
            "rtsp_url": rtsp_url,
            "video_path": video_path,
            "terminals": terminals,
            "vertical_type": vertical_type,
            "metadata": metadata,
            "started_at": time.time(),
            "last_transaction": None,
            "transaction_count": 0,
            "cue_index": 0,  # For cue-based sync
            "task": None,
            "sync_offset_seconds": float(sync_offset_seconds or 0.0)
        }
        
        # Start synchronization task
        # Use random mode if: terminal config says random, OR metadata has no cues
        if force_random_mode:
            task = asyncio.create_task(self._random_sync_loop(rtsp_url))
            actual_mode = "random"
        elif metadata.sync_mode in ["cues", "hybrid"] and metadata.transaction_cues:
            task = asyncio.create_task(self._cue_based_sync_loop(rtsp_url))
            actual_mode = metadata.sync_mode
        else:
            task = asyncio.create_task(self._random_sync_loop(rtsp_url))
            actual_mode = "random"
        
        sync_info["task"] = task
        
        with self.lock:
            self.active_syncs[rtsp_url] = sync_info
        
        logger.info(f"Started synchronized feed: {rtsp_url} -> {video_path} ({actual_mode} mode)")
        
        return {
            "success": True,
            "message": f"Started synchronized feed ({actual_mode} mode)",
            "sync_mode": actual_mode,
            "cue_count": len(metadata.transaction_cues) if metadata.transaction_cues else 0,
            "video_duration": metadata.duration
        }
    
    async def stop_synchronized_feed(self, rtsp_url: str) -> Dict:
        """Stop a synchronized feed"""
        
        with self.lock:
            if rtsp_url not in self.active_syncs:
                return {"success": False, "error": "No active sync for this URL"}
            
            sync_info = self.active_syncs[rtsp_url]
        
        # Cancel the sync task
        if sync_info["task"]:
            sync_info["task"].cancel()
            try:
                await sync_info["task"]
            except asyncio.CancelledError:
                pass
        
        # Stop RTSP stream
        rtsp_result = rtsp_manager.stop_stream(rtsp_url)
        
        # Get statistics
        runtime = time.time() - sync_info["started_at"]
        transaction_count = sync_info["transaction_count"]
        
        # Remove from active syncs
        with self.lock:
            del self.active_syncs[rtsp_url]
        
        logger.info(f"Stopped synchronized feed for {rtsp_url}: {transaction_count} transactions in {runtime:.1f}s")
    
    def is_feed_active(self, rtsp_url: str) -> bool:
        """Check if a transaction feed is active for a specific RTSP URL"""
        with self.lock:
            return rtsp_url in self.active_syncs
        
        return {
            "success": True,
            "message": "Stopped synchronized feed",
            "transactions_sent": transaction_count,
            "runtime_seconds": runtime,
            "rtsp_result": rtsp_result
        }
    
    async def _cue_based_sync_loop(self, rtsp_url: str):
        """Synchronization loop that follows video cues"""
        logger.info(f"🎯 Starting cue-based sync loop for {rtsp_url}")
        
        try:
            while rtsp_url in self.active_syncs:
                with self.lock:
                    sync_info = self.active_syncs[rtsp_url]
                
                metadata = sync_info["metadata"]
                started_at = sync_info["started_at"]
                cue_index = sync_info["cue_index"]
                
                # Calculate current position in video (with looping)
                elapsed = time.time() - started_at
                # Apply vertical-level synchronization offset to align with cues
                offset = float(sync_info.get("sync_offset_seconds", 0.0))
                video_position = (elapsed + offset) % metadata.duration
                
                logger.debug(f"Video position: {video_position:.2f}s, Cue index: {cue_index}/{len(metadata.transaction_cues)}")
                
                # Check if we have cues to process
                if cue_index < len(metadata.transaction_cues):
                    current_cue = metadata.transaction_cues[cue_index]
                    
                    logger.debug(f"Next cue at {current_cue.timestamp}s (current: {video_position:.2f}s)")
                    
                    # Check if it's time for this cue
                    if video_position >= current_cue.timestamp:
                        # Send transaction for this cue
                        logger.info(f"🔔 Cue triggered at {video_position:.2f}s: {current_cue.description}")
                        await self._send_cue_transaction(rtsp_url, current_cue)
                        
                        # Move to next cue
                        with self.lock:
                            if rtsp_url in self.active_syncs:
                                self.active_syncs[rtsp_url]["cue_index"] += 1
                                logger.info(f"Advanced to cue {self.active_syncs[rtsp_url]['cue_index']}")
                        
                        # Wait 2 seconds after sending a transaction to prevent rapid-fire duplicates
                        await asyncio.sleep(2.0)
                else:
                    # All cues processed for this loop, reset for next video loop
                    next_loop_start = ((elapsed // metadata.duration) + 1) * metadata.duration
                    wait_time = next_loop_start - elapsed
                    
                    logger.info(f"🔄 All cues processed, waiting {wait_time:.1f}s for video loop")
                    
                    if wait_time > 0:
                        await asyncio.sleep(min(wait_time, 1.0))
                    
                    # Reset cue index for next loop
                    with self.lock:
                        if rtsp_url in self.active_syncs:
                            self.active_syncs[rtsp_url]["cue_index"] = 0
                            logger.info(f"🔁 Reset cue index for next video loop")
                
                # Small sleep to prevent busy waiting
                await asyncio.sleep(0.1)
                
        except asyncio.CancelledError:
            logger.info(f"Cue-based sync loop cancelled for {rtsp_url}")
        except Exception as e:
            logger.error(f"Error in cue-based sync loop for {rtsp_url}: {e}")
    
    async def _random_sync_loop(self, rtsp_url: str):
        """Random transaction generation (traditional mode)"""
        logger.info(f"Starting random sync loop for {rtsp_url}")
        
        try:
            while rtsp_url in self.active_syncs:
                with self.lock:
                    sync_info = self.active_syncs[rtsp_url]
                
                metadata = sync_info["metadata"]
                
                # Send random transaction
                await self._send_random_transaction(rtsp_url)
                
                # Wait for next transaction
                await asyncio.sleep(metadata.random_interval)
                
        except asyncio.CancelledError:
            logger.info(f"Random sync loop cancelled for {rtsp_url}")
        except Exception as e:
            logger.error(f"Error in random sync loop for {rtsp_url}: {e}")
    
    async def _send_cue_transaction(self, rtsp_url: str, cue: TransactionCue):
        """Send a transaction based on a video cue"""
        
        with self.lock:
            if rtsp_url not in self.active_syncs:
                return
            sync_info = self.active_syncs[rtsp_url]
        
        terminals = sync_info["terminals"]
        vertical_type = sync_info["vertical_type"]
        metadata = sync_info["metadata"]
        
        # Check if this is a real transaction playback
        if metadata.sync_mode == "real_transactions" and hasattr(cue, 'real_transaction_data'):
            real_data = cue.real_transaction_data
            logger.info(f"💳 Sending REAL transaction at {cue.timestamp}s: {real_data.get('customer_name')} - ${real_data.get('amount')}")
            logger.info(f"   Transaction ID: {real_data.get('transaction_id')}, Type: {real_data.get('transaction_type')}")
            
            # TODO: Implement real transaction sender that uses actual data
            # For now, send with description containing real data
            await self._send_real_transaction(
                terminals=terminals,
                vertical_type=vertical_type,
                real_data=real_data
            )
        else:
            # Standard cue-based transaction
            logger.info(f"💳 Sending cue transaction at {cue.timestamp}s: {cue.transaction_type} - {cue.description}")
            logger.info(f"   Target terminals: {terminals}, Vertical: {vertical_type}")
            
            try:
                # Use specific terminal or select randomly
                target_terminals = [cue.terminal_id] if cue.terminal_id else terminals
                
                logger.info(f"   Calling send_random_transaction for terminals: {target_terminals}")
                
                # Send transaction with realistic item counts (1-5 items)
                await send_random_transaction(
                    terminals=target_terminals,
                    min_items=1,
                    max_items=5,
                    vertical_type=vertical_type
                )
                
                # Update statistics
                with self.lock:
                    if rtsp_url in self.active_syncs:
                        self.active_syncs[rtsp_url]["transaction_count"] += 1
                        self.active_syncs[rtsp_url]["last_transaction"] = time.time()
                
                logger.info(f"[VIDEO-SYNC] Cue transaction sent successfully: {cue.description} at {cue.timestamp}s")
                
            except Exception as e:
                logger.error(f"Error sending cue transaction: {e}")
    
    async def _send_real_transaction(self, terminals: List[str], vertical_type: str, real_data: Dict):
        """Send a transaction using real historical data"""
        
        try:
            # Use the workstation from real data to route to correct terminal, or use first terminal
            target_terminal = real_data.get('workstation', terminals[0]) if terminals else None
            
            # Map to terminal ID if it's a workstation name like "432-C2"
            # For now, just use the first available terminal
            target_terminals = terminals[:1] if terminals else []
            
            logger.info(f"   Sending real transaction: {real_data.get('customer_name')} - ${real_data.get('amount')}")
            logger.info(f"   Teller: {real_data.get('teller')}, Category: {real_data.get('category')}")
            
            # Send transaction with real customer name in description
            # TODO: Future enhancement - create custom transaction format for banking vertical
            await send_random_transaction(
                terminals=target_terminals,
                min_items=1,
                max_items=1,  # Banking transactions typically single-line
                vertical_type=vertical_type
            )
            
            # Update statistics
            with self.lock:
                if hasattr(self, 'active_syncs'):
                    for rtsp_url, sync_info in self.active_syncs.items():
                        if sync_info.get("terminals") == terminals:
                            sync_info["transaction_count"] += 1
                            sync_info["last_transaction"] = time.time()
                            break
            
            logger.info(f"[VIDEO-SYNC] Real transaction sent: {real_data.get('customer_name')} (${real_data.get('amount')})")
            
        except Exception as e:
            logger.error(f"Error sending real transaction: {e}")
    
    async def _send_random_transaction(self, rtsp_url: str):
        """Send a random transaction"""
        
        with self.lock:
            if rtsp_url not in self.active_syncs:
                return
            sync_info = self.active_syncs[rtsp_url]
        
        terminals = sync_info["terminals"]
        vertical_type = sync_info["vertical_type"]
        
        try:
            await send_random_transaction(
                terminals=terminals,
                min_items=1,
                max_items=5,
                vertical_type=vertical_type
            )
            
            # Update statistics
            with self.lock:
                if rtsp_url in self.active_syncs:
                    self.active_syncs[rtsp_url]["transaction_count"] += 1
                    self.active_syncs[rtsp_url]["last_transaction"] = time.time()
            
            logger.debug(f"Sent random transaction for {rtsp_url}")
            
        except Exception as e:
            logger.error(f"Error sending random transaction: {e}")
    
    def get_sync_status(self, rtsp_url: str) -> Optional[Dict]:
        """Get status of a synchronized feed"""
        
        with self.lock:
            if rtsp_url not in self.active_syncs:
                return None
            
            sync_info = self.active_syncs[rtsp_url].copy()
        
        # Add calculated fields
        elapsed = time.time() - sync_info["started_at"]
        video_position = elapsed % sync_info["metadata"].duration
        
        return {
            "rtsp_url": rtsp_url,
            "video_file": sync_info["metadata"].video_file,
            "sync_mode": sync_info["metadata"].sync_mode,
            "runtime_seconds": elapsed,
            "video_position": video_position,
            "transaction_count": sync_info["transaction_count"],
            "last_transaction": sync_info["last_transaction"],
            "cue_index": sync_info["cue_index"],
            "total_cues": len(sync_info["metadata"].transaction_cues)
        }
    
    def list_active_syncs(self) -> List[Dict]:
        """List all active synchronized feeds"""
        
        with self.lock:
            urls = list(self.active_syncs.keys())
        
        return [self.get_sync_status(url) for url in urls]
    
    def save_video_metadata(self, video_file: str, metadata: VideoMetadata, vertical_type: str = None) -> bool:
        """Save metadata for a video file"""
        
        try:
            # Determine save location
            base_name = Path(video_file).stem
            
            if vertical_type:
                metadata_dir = self.verticals_dir / vertical_type / "video_metadata"
            else:
                metadata_dir = self.base_videos_dir / "metadata"
            
            metadata_dir.mkdir(parents=True, exist_ok=True)
            metadata_file = metadata_dir / f"{base_name}.json"
            
            # Convert to dict and handle TransactionCue objects
            data = asdict(metadata)
            
            # Save to file
            with open(metadata_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            # Update cache
            cache_key = f"{vertical_type}:{video_file}" if vertical_type else video_file
            self.video_metadata_cache[cache_key] = metadata
            
            logger.info(f"Saved video metadata: {metadata_file}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving video metadata: {e}")
            return False

# Global instance
video_sync_manager = VideoSyncManager()