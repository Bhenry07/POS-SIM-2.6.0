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
from app.services.video_sync_manager import video_sync_manager
from app.services.analytics.enhanced_video_analysis_integration import enhanced_video_analysis
from urllib.parse import urlparse, urlunparse
import socket

logger = logging.getLogger(__name__)

class VerticalFeedManager:
    def __init__(self):
        self.active_feeds: Dict[str, Dict] = {}  # vertical_type -> feed_info
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.lock = threading.Lock()
        
    async def start_vertical_feed(self, vertical_type: str, config: dict, sync_mode: str = "auto") -> dict:
        """Start continuous video and transaction feeds for a vertical
        
        Args:
            vertical_type: The vertical type (banking, qsr, retail)
            config: Vertical configuration dictionary
            sync_mode: "auto", "synchronized", "random" - controls video-transaction synchronization
        """
        try:
            with self.lock:
                if vertical_type in self.active_feeds:
                    return {"success": False, "error": f"Feed for {vertical_type} already running"}
            
            # Extract configuration
            automation_settings = config.get("automation_settings", {})
            transaction_control = config.get("transaction_control", {})
            sites = config.get("sites", [])
            
            if not sites:
                return {"success": False, "error": "No sites configured for vertical"}
            
            # Collect terminals
            terminals = []
            for site in sites:
                for terminal in site.get("terminals", []):
                    terminals.append(terminal["terminal_id"])
            
            # Check transaction mode from transaction_control settings
            transaction_mode = transaction_control.get("transaction_mode", "random")
            
            logger.info(f"Starting vertical feed for {vertical_type} with transaction_mode: {transaction_mode}")
            
            # If AI Sync mode is selected, try synchronized feed
            if transaction_mode == "ai_sync":
                logger.info(f"AI Sync mode selected - attempting synchronized feed")
                sync_result = await self._try_synchronized_feed(vertical_type, config, terminals)
                if sync_result["success"]:
                    logger.info(f"✓ AI Sync mode active for {vertical_type}")
                    return sync_result
                else:
                    logger.warning(f"AI Sync mode failed: {sync_result.get('error')}")
                    return sync_result
            
            # Random mode - use traditional random transaction mode
            logger.info(f"Random transaction mode active for {vertical_type}")
            return await self._start_random_feed(vertical_type, config, terminals)
            
        except Exception as e:
            logger.error(f"Error starting vertical feed for {vertical_type}: {e}")
            return {"success": False, "error": str(e)}
    
    async def _try_synchronized_feed(self, vertical_type: str, config: dict, terminals: List[str]) -> dict:
        """Try to start a synchronized video-transaction feed
        
        Only starts transaction feeds for terminals that have active RTSP streams.
        """
        try:
            automation_settings = config.get("automation_settings", {})
            sites = config.get("sites", [])
            
            # Get currently active RTSP streams to know which terminals are streaming
            active_rtsp_streams = rtsp_manager.list_streams()
            active_rtsp_urls = {stream['url'] for stream in active_rtsp_streams}
            
            logger.info(f"Active RTSP streams: {active_rtsp_urls}")
            
            # Determine the primary video file for sync
            video_file = automation_settings.get("video_file")
            if not video_file or video_file == "":
                return {"success": False, "error": "No video file configured for AI Sync mode. Please configure a video file in the vertical automation settings or use Random transaction mode instead."}
            
            # Check if video metadata exists
            video_metadata = video_sync_manager.load_video_metadata(video_file, vertical_type)
            if not video_metadata or video_metadata.sync_mode == "random":
                # Try to generate enhanced metadata if video exists but has no cues
                logger.info(f"Video metadata missing or random mode - attempting enhanced analysis")
                try:
                    # Use enhanced analysis to generate transaction cues
                    success = await enhanced_video_analysis.analyze_and_save_enhanced_metadata(
                        video_path=video_file,
                        vertical_type=vertical_type,
                        max_duration=300  # Limit to 5 minutes for live feed analysis
                    )
                    
                    if success:
                        # Reload metadata after enhanced analysis
                        video_metadata = video_sync_manager.load_video_metadata(video_file, vertical_type)
                        logger.info(f"✓ Enhanced analysis completed - {len(video_metadata.transaction_cues) if video_metadata else 0} cues generated")
                    else:
                        logger.warning("Enhanced analysis failed - falling back to random mode")
                        return {"success": False, "error": "Enhanced analysis failed, no cues available"}
                        
                except Exception as e:
                    logger.error(f"Enhanced analysis error: {e}")
                    return {"success": False, "error": f"Enhanced analysis failed: {str(e)}"}
            
            # Final check - if still no metadata, fail
            if not video_metadata or video_metadata.sync_mode == "random":
                return {"success": False, "error": "Video does not support synchronization (no cues available)"}
            
            # Start synchronized streams ONLY for terminals with active RTSP streams
            sync_results = []
            successful_syncs = 0
            skipped_terminals = []
            
            for site in sites:
                for terminal in site.get("terminals", []):
                    rtsp_url = terminal.get("rtsp_url")
                    terminal_id = terminal.get("terminal_id")
                    
                    if not rtsp_url:
                        continue
                    
                    # ONLY start transaction feed if RTSP stream is already running
                    if rtsp_url not in active_rtsp_urls:
                        logger.info(f"Skipping {terminal_id} - RTSP stream not running for {rtsp_url}")
                        skipped_terminals.append({
                            "terminal_id": terminal_id,
                            "rtsp_url": rtsp_url,
                            "reason": "RTSP stream not running"
                        })
                        sync_results.append({
                            "success": False,
                            "terminal_id": terminal_id,
                            "error": "RTSP stream not running - start the video stream first"
                        })
                        continue
                    
                    logger.info(f"Starting transaction feed for {terminal_id} (RTSP active: {rtsp_url})")
                    
                    # Determine video for this terminal - use fallback if terminal's video is null/empty
                    term_video = terminal.get("video_file")
                    if not term_video or term_video == "":
                        term_video = video_file  # Use vertical's default video
                    
                    # Determine sync offset (vertical-level)
                    sync_offset = float(automation_settings.get("sync_offset_seconds", 0.0))
                    
                    # Start synchronized feed for this terminal
                    sync_result = await video_sync_manager.start_synchronized_feed(
                        rtsp_url=rtsp_url,
                        video_path=term_video,
                        terminals=[terminal["terminal_id"]],  # Each stream handles its own terminal
                        vertical_type=vertical_type,
                        sync_offset_seconds=sync_offset,
                        terminal_transaction_mode=terminal.get("transaction_mode")  # Respect terminal config
                    )
                    
                    sync_result["terminal_id"] = terminal_id
                    sync_results.append(sync_result)
                    if sync_result.get("success"):
                        successful_syncs += 1
                        logger.info(f"✓ Started synchronized feed: {terminal_id} -> {rtsp_url} -> {term_video}")
            
            if successful_syncs == 0:
                if skipped_terminals:
                    terminal_list = ", ".join([t["terminal_id"] for t in skipped_terminals])
                    return {
                        "success": False, 
                        "error": f"No RTSP streams running. Please start RTSP video streams first for terminals: {terminal_list}",
                        "skipped_terminals": skipped_terminals
                    }
                return {"success": False, "error": "Failed to start any synchronized streams"}
            
            # Store feed info for status tracking
            feed_info = {
                "vertical_type": vertical_type,
                "terminals": terminals,
                "sync_mode": "synchronized",
                "started_at": datetime.now(),
                "sync_results": sync_results,
                "successful_syncs": successful_syncs,
                "skipped_terminals": skipped_terminals
            }
            
            with self.lock:
                self.active_feeds[vertical_type] = feed_info
            
            logger.info(f"Started synchronized feed for {vertical_type}: {successful_syncs} streams")
            
            return {
                "success": True,
                "message": f"Started synchronized feed for {vertical_type}",
                "sync_mode": "synchronized",
                "streams_started": successful_syncs,
                "total_terminals": len(terminals),
                "video_metadata": {
                    "sync_mode": video_metadata.sync_mode,
                    "cue_count": len(video_metadata.transaction_cues),
                    "duration": video_metadata.duration
                }
            }
            
        except Exception as e:
            logger.error(f"Error starting synchronized feed: {e}")
            return {"success": False, "error": f"Synchronized feed failed: {str(e)}"}
    
    async def _start_random_feed(self, vertical_type: str, config: dict, terminals: List[str]) -> dict:
        """Start traditional random transaction feed (original behavior)"""
        try:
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
            # Get frequency from config, default to 300s (5 minutes) if not specified
            # Your config has 600s (10 minutes) = 6 transactions/hour per terminal
            frequency_seconds = automation_settings.get("transaction_frequency_seconds", 300)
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
            
            # Check if this is a synchronized feed
            if feed_info.get("sync_mode") == "synchronized":
                return await self._stop_synchronized_feed(vertical_type, feed_info)
            else:
                return await self._stop_random_feed(vertical_type, feed_info)
                
        except Exception as e:
            logger.error(f"Error stopping vertical feed for {vertical_type}: {e}")
            return {"success": False, "error": str(e)}
    
    async def _stop_synchronized_feed(self, vertical_type: str, feed_info: dict) -> dict:
        """Stop synchronized feeds"""
        try:
            stopped_streams = 0
            total_transactions = 0
            
            # Stop all synchronized streams using the video sync manager
            if "sync_results" in feed_info:
                for sync_result in feed_info["sync_results"]:
                    if sync_result.get("success"):
                        # Extract RTSP URL - this needs to be stored in sync_results
                        # For now, get from active syncs
                        active_syncs = video_sync_manager.list_active_syncs()
                        for sync_status in active_syncs:
                            if sync_status and vertical_type in str(sync_status):
                                stop_result = await video_sync_manager.stop_synchronized_feed(sync_status["rtsp_url"])
                                if stop_result.get("success"):
                                    stopped_streams += 1
                                    total_transactions += stop_result.get("transactions_sent", 0)
            
            # Remove from active feeds
            with self.lock:
                del self.active_feeds[vertical_type]
            
            runtime = datetime.now() - feed_info["started_at"]
            
            logger.info(f"Stopped synchronized feed for {vertical_type}: {total_transactions} transactions, runtime: {runtime}")
            
            return {
                "success": True,
                "message": f"Stopped synchronized feed for {vertical_type}",
                "sync_mode": "synchronized",
                "streams_stopped": stopped_streams,
                "transactions_sent": total_transactions,
                "runtime_seconds": int(runtime.total_seconds())
            }
            
        except Exception as e:
            logger.error(f"Error stopping synchronized feed: {e}")
            return {"success": False, "error": str(e)}
    
    async def _stop_random_feed(self, vertical_type: str, feed_info: dict) -> dict:
        """Stop traditional random feed"""
        try:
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
            if "rtsp_streams" in feed_info:
                for stream in feed_info["rtsp_streams"]:
                    result = rtsp_manager.stop_stream(stream["url"])
                    if result.get("status") == "stopped":
                        stopped_streams += 1
                    logger.info(f"Stopped stream {stream['url']}: {result}")
            
            # Remove from active feeds
            with self.lock:
                del self.active_feeds[vertical_type]
            
            transaction_count = feed_info.get("transaction_count", 0)
            runtime = datetime.now() - feed_info["started_at"]
            
            logger.info(f"Stopped random feed for {vertical_type}: {transaction_count} transactions sent, runtime: {runtime}")
            
            return {
                "success": True,
                "message": f"Stopped feed for {vertical_type}",
                "sync_mode": "random",
                "streams_stopped": stopped_streams,
                "transactions_sent": transaction_count,
                "runtime_seconds": int(runtime.total_seconds())
            }
            
        except Exception as e:
            logger.error(f"Error stopping random feed: {e}")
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
                    
                    # Update transaction count and reset failure counter
                    with self.lock:
                        if vertical_type in self.active_feeds:
                            self.active_feeds[vertical_type]["transaction_count"] += 1
                            self.active_feeds[vertical_type]["consecutive_failures"] = 0
                    
                    # Log milestone transactions to confirm system is working
                    txn_count = feed_info["transaction_count"]
                    if txn_count % 100 == 0:
                        logger.info(f"Milestone: {vertical_type} has sent {txn_count} transactions successfully")
                    else:
                        logger.debug(f"Sent transaction {txn_count} for {vertical_type}")
                    
                except Exception as e:
                    logger.error(f"Error sending transaction for {vertical_type}: {e}", exc_info=True)
                    # If transactions repeatedly fail, log critical error
                    with self.lock:
                        if vertical_type in self.active_feeds:
                            fail_count = self.active_feeds[vertical_type].get("consecutive_failures", 0) + 1
                            self.active_feeds[vertical_type]["consecutive_failures"] = fail_count
                            if fail_count >= 5:
                                logger.critical(
                                    f"CRITICAL: {vertical_type} has failed {fail_count} consecutive transactions! "
                                    f"Transaction generation may have stopped silently."
                                )
                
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