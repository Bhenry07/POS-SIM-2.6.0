"""
Vertical Feed Manager - Handles continuous video streaming and transaction automation
for active verticals. This is separate from the scheduled automation system.
"""

import asyncio
import threading
import time
from typing import Dict, List, Optional
from datetime import datetime
import logging
from app.services.rtsp_streamer import rtsp_manager
from app.services.automation.random_transaction import send_random_transaction
from urllib.parse import urlparse, urlunparse
import socket

logger = logging.getLogger(__name__)

class VerticalFeedManager:
    def __init__(self):
        self.active_feeds: Dict[str, Dict] = {}  # vertical_type -> feed_info
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.lock = threading.Lock()
    
    async def start_vertical_feed(self, vertical_type: str, config: dict) -> dict:
        """Start continuous video and transaction feeds for a vertical"""
        try:
            with self.lock:
                if vertical_type in self.active_feeds:
                    return {"success": False, "error": f"Feed for {vertical_type} already running"}
            
            # Extract configuration
            automation_settings = config.get("automation_settings", {})
            sites = config.get("sites", [])
            
            if not sites:
                return {"success": False, "error": "No sites configured for vertical"}
            
            # Determine video to use for streams
            video_file = automation_settings.get("video_file")
            fallback_video = automation_settings.get("fallback_video")
            chosen_video_global = None
            try:
                available_videos_global = rtsp_manager.list_videos()
            except Exception:
                available_videos_global = []

            # Global preference order: configured video_file -> fallback_video -> first available in base videos/
            for candidate in [video_file, fallback_video]:
                if candidate and candidate in available_videos_global:
                    chosen_video_global = candidate
                    break
            if not chosen_video_global and available_videos_global:
                chosen_video_global = available_videos_global[0]

            # Collect all terminals and RTSP URLs
            terminals = []
            rtsp_streams = []
            
            def _is_port_open(host: str, port: int, timeout: float = 0.5) -> bool:
                try:
                    with socket.create_connection((host, port), timeout=timeout):
                        return True
                except Exception:
                    return False

            # Prefer configured port; if not listening, fallback to 8554 if available
            from pathlib import Path
            base_dir = Path(__file__).parent.parent.parent / "data" / "verticals"
            vertical_videos_dir = base_dir / vertical_type / "videos"
            per_vertical_videos = []
            try:
                if vertical_videos_dir.exists():
                    per_vertical_videos = [p.name for p in vertical_videos_dir.iterdir() if p.is_file()]
            except Exception:
                per_vertical_videos = []

            for site in sites:
                for terminal in site.get("terminals", []):
                    terminals.append(terminal["terminal_id"])
                    raw_url = terminal.get("rtsp_url")
                    # Choose per-terminal video if set and exists under vertical videos dir
                    chosen_video = None
                    term_video = terminal.get("video_file")
                    if term_video and term_video in per_vertical_videos:
                        # Use absolute path for per-vertical videos
                        chosen_video = str(vertical_videos_dir / term_video)
                    else:
                        # Fallback to global selection (files in base videos dir)
                        if chosen_video_global:
                            chosen_video = chosen_video_global
                    if not chosen_video:
                        return {"success": False, "error": f"No video available for terminal {terminal['terminal_id']}"}
                    adjusted_url = raw_url
                    try:
                        parsed = urlparse(raw_url)
                        host = parsed.hostname or "127.0.0.1"
                        port = parsed.port or 8554
                        if not _is_port_open(host, port):
                            # Try fallback to 8554
                            if _is_port_open(host, 8554):
                                parsed_list = list(parsed)
                                # netloc may include username/password; rebuild safely
                                new_netloc = f"{host}:8554"
                                if parsed.username and parsed.password:
                                    new_netloc = f"{parsed.username}:{parsed.password}@{new_netloc}"
                                elif parsed.username:
                                    new_netloc = f"{parsed.username}@{new_netloc}"
                                parsed_list[1] = new_netloc
                                adjusted_url = urlunparse(parsed_list)
                                logger.info(f"RTSP port {port} not open for {raw_url}; falling back to 8554 -> {adjusted_url}")
                            else:
                                logger.warning(f"RTSP ports {port} and 8554 not open on {host}; stream may fail: {raw_url}")
                    except Exception as e:
                        logger.warning(f"Failed to parse/adjust RTSP url {raw_url}: {e}")

                    rtsp_streams.append({
                        "url": adjusted_url,
                        "video": chosen_video
                    })
            
            # Start RTSP streams
            logger.info(f"Starting {len(rtsp_streams)} RTSP streams for {vertical_type}")
            stream_results = []
            for stream in rtsp_streams:
                result = rtsp_manager.start_stream(stream["video"], stream["url"])
                stream_results.append(result)
                logger.info(f"Stream {stream['url']}: {result}")
            
            # Calculate transaction frequency (convert to seconds)
            frequency_seconds = automation_settings.get("transaction_frequency_seconds", 30)
            min_items = automation_settings.get("min_items_per_transaction", 1)
            max_items = automation_settings.get("max_items_per_transaction", 5)
            
            # Store feed info
            feed_info = {
                "vertical_type": vertical_type,
                "terminals": terminals,
                "rtsp_streams": rtsp_streams,
                "frequency_seconds": frequency_seconds,
                "min_items": min_items,
                "max_items": max_items,
                "started_at": datetime.now(),
                "transaction_count": 0,
                "stream_results": stream_results
            }
            
            self.active_feeds[vertical_type] = feed_info
            
            # Start continuous transaction task
            task = asyncio.create_task(
                self._continuous_transaction_loop(vertical_type)
            )
            self.running_tasks[vertical_type] = task
            
            logger.info(f"Started continuous feed for {vertical_type}: {len(terminals)} terminals, {frequency_seconds}s intervals")
            
            return {
                "success": True,
                "message": f"Started continuous feed for {vertical_type}",
                "streams_started": len([r for r in stream_results if r.get("status") == "started"]),
                "terminals": len(terminals),
                "frequency_seconds": frequency_seconds
            }
            
        except Exception as e:
            logger.error(f"Error starting vertical feed for {vertical_type}: {e}")
            return {"success": False, "error": str(e)}
    
    async def stop_vertical_feed(self, vertical_type: str) -> dict:
        """Stop continuous feeds for a vertical"""
        try:
            with self.lock:
                if vertical_type not in self.active_feeds:
                    return {"success": False, "error": f"No active feed for {vertical_type}"}
                
                feed_info = self.active_feeds[vertical_type]
            
            # Stop transaction task
            if vertical_type in self.running_tasks:
                task = self.running_tasks[vertical_type]
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
                del self.running_tasks[vertical_type]
            
            # Stop RTSP streams
            stopped_streams = 0
            for stream in feed_info["rtsp_streams"]:
                result = rtsp_manager.stop_stream(stream["url"])
                if result.get("status") == "stopped":
                    stopped_streams += 1
                logger.info(f"Stopped stream {stream['url']}: {result}")
            
            # Remove from active feeds
            with self.lock:
                del self.active_feeds[vertical_type]
            
            transaction_count = feed_info["transaction_count"]
            runtime = datetime.now() - feed_info["started_at"]
            
            logger.info(f"Stopped feed for {vertical_type}: {transaction_count} transactions sent, runtime: {runtime}")
            
            return {
                "success": True,
                "message": f"Stopped feed for {vertical_type}",
                "streams_stopped": stopped_streams,
                "transactions_sent": transaction_count,
                "runtime_seconds": int(runtime.total_seconds())
            }
            
        except Exception as e:
            logger.error(f"Error stopping vertical feed for {vertical_type}: {e}")
            return {"success": False, "error": str(e)}
    
    async def _continuous_transaction_loop(self, vertical_type: str):
        """Continuous loop that sends transactions at the specified frequency"""
        logger.info(f"Starting continuous transaction loop for {vertical_type}")
        
        try:
            while True:
                with self.lock:
                    if vertical_type not in self.active_feeds:
                        break
                    feed_info = self.active_feeds[vertical_type]
                
                # Send a transaction
                try:
                    await send_random_transaction(
                        terminals=feed_info["terminals"],
                        min_items=feed_info["min_items"],
                        max_items=feed_info["max_items"],
                        vertical_type=vertical_type
                    )
                    
                    # Update transaction count
                    with self.lock:
                        if vertical_type in self.active_feeds:
                            self.active_feeds[vertical_type]["transaction_count"] += 1
                    
                    logger.debug(f"Sent transaction {feed_info['transaction_count']} for {vertical_type}")
                    
                except Exception as e:
                    logger.error(f"Error sending transaction for {vertical_type}: {e}")
                
                # Wait for next transaction
                await asyncio.sleep(feed_info["frequency_seconds"])
                
        except asyncio.CancelledError:
            logger.info(f"Transaction loop cancelled for {vertical_type}")
        except Exception as e:
            logger.error(f"Unexpected error in transaction loop for {vertical_type}: {e}")
    
    def get_feed_status(self, vertical_type: str) -> Optional[dict]:
        """Get status of a vertical feed"""
        with self.lock:
            if vertical_type not in self.active_feeds:
                return None
            
            feed_info = self.active_feeds[vertical_type].copy()
            feed_info["runtime_seconds"] = int(
                (datetime.now() - feed_info["started_at"]).total_seconds()
            )
            return feed_info
    
    def get_all_active_feeds(self) -> Dict[str, dict]:
        """Get status of all active feeds"""
        with self.lock:
            result = {}
            for vertical_type, feed_info in self.active_feeds.items():
                result[vertical_type] = self.get_feed_status(vertical_type)
            return result
    
    async def shutdown(self):
        """Stop all feeds and clean up"""
        logger.info("Shutting down vertical feed manager")
        
        # Stop all active feeds
        active_verticals = list(self.active_feeds.keys())
        for vertical_type in active_verticals:
            await self.stop_vertical_feed(vertical_type)

# Global instance
vertical_feed_manager = VerticalFeedManager()