"""
Analytics Feed Orchestrator - Bridge between AI Analytics and Multi-Vertical Streaming
Manages analytics-driven video feeds with AI-generated transaction data
"""

import asyncio
import json
from typing import Dict, List, Optional, Any
from pathlib import Path
from datetime import datetime
import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analytics import VideoFile, TransactionEvent, DetectionZone
from app.services.rtsp_streamer import rtsp_manager
from app.services.sender import send_tcp, send_tcp_sections
from app.services.video_sync_manager import video_sync_manager
from app.utils.enhanced_logger import get_enhanced_logger
from app.utils.settings import settings, get_base_dir

log = get_enhanced_logger("analytics_feed_orchestrator")


class AnalyticsFeedOrchestrator:
    """
    Bridge system that connects AI-generated analytics to the Multi-Vertical streaming infrastructure.
    Manages analytics-driven feeds separately from random transaction feeds.
    """
    
    def __init__(self):
        self.active_feeds: Dict[str, Dict] = {}  # feed_id -> feed_info
        self.feed_tasks: Dict[str, asyncio.Task] = {}
        self.metadata_cache: Dict[str, Dict] = {}  # video_id -> metadata
        
    async def load_video_metadata(self, db: AsyncSession, video_file_id: int) -> Optional[Dict]:
        """
        Load JSON metadata for a processed video
        
        Args:
            db: Database session
            video_file_id: Video file ID
            
        Returns:
            Metadata dictionary or None
        """
        try:
            # Check cache first
            cache_key = str(video_file_id)
            if cache_key in self.metadata_cache:
                log.debug(f"Using cached metadata for video {video_file_id}")
                return self.metadata_cache[cache_key]
            
            # Get video file
            stmt = select(VideoFile).where(VideoFile.id == video_file_id)
            result = await db.execute(stmt)
            video_file = result.scalar_one_or_none()
            
            if not video_file:
                log.error(f"Video file {video_file_id} not found")
                return None
            
            # Check if metadata file path is stored in database
            if video_file.metadata_file_path:
                metadata_path = Path(video_file.metadata_file_path)
                if metadata_path.exists():
                    with open(metadata_path, 'r') as f:
                        metadata = json.load(f)
                    
                    # Cache the metadata
                    self.metadata_cache[cache_key] = metadata
                    
                    log.info(f"Loaded metadata for video {video_file_id} from database path: {metadata_path.name}")
                    log.info(f"Metadata contains {len(metadata.get('transactions', []))} transactions")
                    
                    return metadata
                else:
                    log.warning(f"Metadata file not found at stored path: {metadata_path}")
            
            # Fallback: Look for metadata file by pattern
            metadata_dir = get_base_dir() / "data" / "analytics_output" / "metadata"
            if metadata_dir.exists():
                metadata_files = list(metadata_dir.glob(f"{video_file.vertical_type}_*_metadata.json"))
                
                if metadata_files:
                    # Load most recent metadata file (sorted by modification time)
                    metadata_file = sorted(metadata_files, key=lambda p: p.stat().st_mtime, reverse=True)[0]
                    
                    with open(metadata_file, 'r') as f:
                        metadata = json.load(f)
                    
                    # Cache the metadata
                    self.metadata_cache[cache_key] = metadata
                    
                    log.info(f"Loaded metadata for video {video_file_id} from {metadata_file.name}")
                    log.info(f"Metadata contains {len(metadata.get('transactions', []))} transactions")
                    
                    return metadata
            
            log.warning(f"No metadata files found for video {video_file_id}")
            return None
            
        except Exception as e:
            log.error(f"Error loading metadata for video {video_file_id}: {e}", exc_info=True)
            return None
    
    async def create_analytics_feed(
        self,
        db: AsyncSession,
        feed_name: str,
        video_file_id: int,
        vertical_type: str,
        terminal_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create a new analytics feed configuration
        
        Args:
            db: Database session
            feed_name: Name for the feed
            video_file_id: Video file ID
            vertical_type: Vertical type (banking, retail, qsr)
            terminal_config: Terminal configuration with RTSP and transaction endpoints
            
        Returns:
            Feed creation result
        """
        try:
            # Load metadata to validate
            metadata = await self.load_video_metadata(db, video_file_id)
            
            if not metadata:
                return {
                    "success": False,
                    "error": "No metadata found for video. Process video with AI first."
                }
            
            if not metadata.get("transactions"):
                return {
                    "success": False,
                    "error": "No transactions found in metadata. Video may not have detectable events."
                }
            
            # Generate feed ID
            feed_id = f"analytics_{vertical_type}_{video_file_id}_{int(datetime.now().timestamp())}"
            
            # Create feed configuration
            feed_config = {
                "feed_id": feed_id,
                "feed_name": feed_name,
                "video_file_id": video_file_id,
                "vertical_type": vertical_type,
                "terminal_config": terminal_config,
                "metadata": metadata,
                "status": "configured",
                "created_at": datetime.now().isoformat()
            }
            
            # Save feed configuration to disk
            config_dir = get_base_dir() / "data" / "analytics_feeds"
            config_dir.mkdir(parents=True, exist_ok=True)
            
            config_file = config_dir / f"{feed_id}.json"
            with open(config_file, 'w') as f:
                json.dump(feed_config, f, indent=2)
            
            log.info(f"Created analytics feed {feed_id}: {feed_name}")
            log.info(f"Feed has {len(metadata['transactions'])} transactions")
            
            return {
                "success": True,
                "feed_id": feed_id,
                "feed_config": feed_config,
                "transaction_count": len(metadata["transactions"])
            }
            
        except Exception as e:
            log.error(f"Error creating analytics feed: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    async def start_analytics_feed(
        self,
        feed_id: str,
        loop_video: bool = True
    ) -> Dict[str, Any]:
        """
        Start streaming an analytics feed
        
        Args:
            feed_id: Feed ID
            loop_video: Loop video playback
            
        Returns:
            Start result
        """
        try:
            if feed_id in self.active_feeds:
                return {
                    "success": False,
                    "error": f"Feed {feed_id} is already running"
                }
            
            # Load feed configuration
            config_dir = get_base_dir() / "data" / "analytics_feeds"
            config_file = config_dir / f"{feed_id}.json"
            
            if not config_file.exists():
                return {
                    "success": False,
                    "error": f"Feed configuration not found: {feed_id}"
                }
            
            with open(config_file, 'r') as f:
                feed_config = json.load(f)
            
            metadata = feed_config["metadata"]
            video_info = metadata["video_file"]
            transactions = metadata["transactions"]
            terminal_config = feed_config["terminal_config"]
            
            # Start RTSP streaming
            video_path = video_info["file_path"]
            rtsp_url = terminal_config.get("rtsp_url")
            
            if rtsp_url:
                rtsp_result = rtsp_manager.start_stream(
                    stream_name=feed_id,
                    video_path=video_path,
                    loop=loop_video
                )
                
                if not rtsp_result["success"]:
                    return {
                        "success": False,
                        "error": f"Failed to start RTSP stream: {rtsp_result.get('error')}"
                    }
            
            # Start transaction delivery task
            task = asyncio.create_task(
                self._deliver_transactions_loop(
                    feed_id=feed_id,
                    transactions=transactions,
                    terminal_config=terminal_config,
                    video_duration=video_info["duration"],
                    loop=loop_video
                )
            )
            
            # Track feed
            self.active_feeds[feed_id] = {
                "feed_config": feed_config,
                "started_at": datetime.now().isoformat(),
                "status": "streaming",
                "rtsp_url": rtsp_url,
                "transactions_sent": 0
            }
            self.feed_tasks[feed_id] = task
            
            log.info(f"Started analytics feed {feed_id}")
            log.info(f"RTSP: {rtsp_url}")
            log.info(f"Transactions: {len(transactions)}")
            
            return {
                "success": True,
                "feed_id": feed_id,
                "rtsp_url": rtsp_url,
                "transaction_count": len(transactions),
                "status": "streaming"
            }
            
        except Exception as e:
            log.error(f"Error starting analytics feed {feed_id}: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    async def stop_analytics_feed(self, feed_id: str) -> Dict[str, Any]:
        """
        Stop a running analytics feed
        
        Args:
            feed_id: Feed ID
            
        Returns:
            Stop result
        """
        try:
            if feed_id not in self.active_feeds:
                return {
                    "success": False,
                    "error": f"Feed {feed_id} is not running"
                }
            
            # Stop RTSP stream
            rtsp_manager.stop_stream(feed_id)
            
            # Cancel transaction delivery task
            if feed_id in self.feed_tasks:
                task = self.feed_tasks[feed_id]
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
                del self.feed_tasks[feed_id]
            
            # Remove from active feeds
            feed_info = self.active_feeds.pop(feed_id)
            
            log.info(f"Stopped analytics feed {feed_id}")
            log.info(f"Transactions sent: {feed_info['transactions_sent']}")
            
            return {
                "success": True,
                "feed_id": feed_id,
                "transactions_sent": feed_info["transactions_sent"]
            }
            
        except Exception as e:
            log.error(f"Error stopping analytics feed {feed_id}: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _deliver_transactions_loop(
        self,
        feed_id: str,
        transactions: List[Dict],
        terminal_config: Dict,
        video_duration: float,
        loop: bool = True
    ):
        """
        Background task to deliver transactions synchronized with video playback
        
        Args:
            feed_id: Feed ID
            transactions: List of transaction events
            terminal_config: Terminal configuration
            video_duration: Video duration in seconds
            loop: Loop delivery
        """
        try:
            host = terminal_config.get("transaction_host", "localhost")
            port = terminal_config.get("transaction_port", 8080)
            protocol = terminal_config.get("transaction_protocol", "tcp")
            
            log.info(f"Starting transaction delivery for feed {feed_id}")
            log.info(f"Target: {protocol.upper()}://{host}:{port}")
            
            iteration = 0
            while True:
                iteration += 1
                log.info(f"Feed {feed_id}: Starting delivery iteration {iteration}")
                
                start_time = asyncio.get_event_loop().time()
                
                for transaction in sorted(transactions, key=lambda t: t["timestamp"]):
                    # Wait until the transaction timestamp
                    current_time = asyncio.get_event_loop().time() - start_time
                    transaction_time = transaction["timestamp"]
                    
                    wait_time = transaction_time - current_time
                    if wait_time > 0:
                        await asyncio.sleep(wait_time)
                    
                    # Send transaction
                    await self._send_transaction(
                        feed_id=feed_id,
                        transaction=transaction,
                        host=host,
                        port=port,
                        protocol=protocol
                    )
                
                # If not looping, stop after one iteration
                if not loop:
                    log.info(f"Feed {feed_id}: Completed single iteration")
                    break
                
                # Wait for remaining video duration before looping
                elapsed = asyncio.get_event_loop().time() - start_time
                remaining = video_duration - elapsed
                if remaining > 0:
                    await asyncio.sleep(remaining)
                
        except asyncio.CancelledError:
            log.info(f"Transaction delivery cancelled for feed {feed_id}")
            raise
        except Exception as e:
            log.error(f"Error in transaction delivery loop for feed {feed_id}: {e}", exc_info=True)
    
    async def _send_transaction(
        self,
        feed_id: str,
        transaction: Dict,
        host: str,
        port: int,
        protocol: str
    ):
        """Send a single transaction"""
        try:
            # Use the pre-formatted Searchlight text from metadata
            transaction_text = transaction.get("searchlight_format", "")
            
            if not transaction_text:
                log.warning(f"No Searchlight format found for transaction {transaction.get('transaction_id')}")
                return
            
            payload = transaction_text.encode('utf-8')
            
            if protocol.lower() == "tcp":
                success, bytes_sent = await send_tcp(host, port, payload)
            else:
                log.warning(f"Unsupported protocol: {protocol}")
                return
            
            if success:
                # Update feed statistics
                if feed_id in self.active_feeds:
                    self.active_feeds[feed_id]["transactions_sent"] += 1
                
                log.debug(f"Sent transaction {transaction.get('transaction_id')}: {bytes_sent} bytes")
            else:
                log.warning(f"Failed to send transaction {transaction.get('transaction_id')}")
                
        except Exception as e:
            log.error(f"Error sending transaction: {e}", exc_info=True)
    
    async def get_feed_status(self, feed_id: str) -> Dict[str, Any]:
        """Get status of a feed"""
        if feed_id not in self.active_feeds:
            return {
                "success": False,
                "error": "Feed not found or not running"
            }
        
        return {
            "success": True,
            "feed_id": feed_id,
            "status": self.active_feeds[feed_id]
        }
    
    async def list_analytics_feeds(self) -> Dict[str, Any]:
        """List all configured analytics feeds"""
        try:
            config_dir = get_base_dir() / "data" / "analytics_feeds"
            if not config_dir.exists():
                return {
                    "success": True,
                    "feeds": []
                }
            
            feeds = []
            for config_file in config_dir.glob("analytics_*.json"):
                with open(config_file, 'r') as f:
                    feed_config = json.load(f)
                
                feed_id = feed_config["feed_id"]
                is_active = feed_id in self.active_feeds
                
                feed_info = {
                    "feed_id": feed_id,
                    "feed_name": feed_config["feed_name"],
                    "vertical_type": feed_config["vertical_type"],
                    "video_file_id": feed_config["video_file_id"],
                    "transaction_count": len(feed_config["metadata"]["transactions"]),
                    "is_active": is_active,
                    "created_at": feed_config["created_at"]
                }
                
                if is_active:
                    feed_info.update({
                        "transactions_sent": self.active_feeds[feed_id]["transactions_sent"],
                        "started_at": self.active_feeds[feed_id]["started_at"]
                    })
                
                feeds.append(feed_info)
            
            return {
                "success": True,
                "feeds": feeds,
                "active_count": len(self.active_feeds)
            }
            
        except Exception as e:
            log.error(f"Error listing analytics feeds: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }


# Global instance
analytics_feed_orchestrator = AnalyticsFeedOrchestrator()
