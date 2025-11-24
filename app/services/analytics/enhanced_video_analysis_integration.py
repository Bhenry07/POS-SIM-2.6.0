"""
Enhanced Video Analysis Integration
Integrates the new enhanced transaction detector with the existing video sync system
"""

from typing import List, Dict, Optional
from pathlib import Path
import asyncio
import logging
from datetime import datetime

from app.services.analytics.enhanced_transaction_detector import (
    EnhancedTransactionDetector, 
    TransactionZone,
    create_default_zones
)
from app.services.video_sync_manager import VideoMetadata, TransactionCue, video_sync_manager
from app.utils.enhanced_logger import get_enhanced_logger

log = get_enhanced_logger("enhanced_video_analysis")

class EnhancedVideoAnalysisIntegration:
    """
    Integration layer between enhanced transaction detection and existing video sync system
    """
    
    def __init__(self):
        self.detector = EnhancedTransactionDetector()
        
    def analyze_video_with_enhanced_detection(
        self, 
        video_path: str, 
        vertical_type: str,
        custom_zones: Optional[List[Dict]] = None,
        max_duration: Optional[float] = None
    ) -> VideoMetadata:
        """
        Analyze video using enhanced detection and return VideoMetadata compatible with existing system
        
        Args:
            video_path: Path to video file
            vertical_type: "banking", "qsr", or "retail"
            custom_zones: Optional custom zone definitions
            max_duration: Optional limit on analysis duration
            
        Returns:
            VideoMetadata object compatible with existing video sync system
        """
        
        log.info(f"Starting enhanced analysis of {video_path} for {vertical_type}")
        
        # Validate video exists
        if not Path(video_path).exists():
            raise FileNotFoundError(f"Video not found: {video_path}")
        
        # Create transaction zones
        if custom_zones:
            zones = self._convert_custom_zones(custom_zones)
        else:
            zones = create_default_zones(vertical_type)
        
        log.info(f"Using {len(zones)} detection zones: {[z.name for z in zones]}")
        
        # Process video for transaction events
        transaction_events = self.detector.process_video_for_transactions(
            video_path=video_path,
            zones=zones,
            max_duration=max_duration
        )
        
        log.info(f"Detected {len(transaction_events)} transaction events")
        
        # Convert transaction events to TransactionCue objects
        transaction_cues = self._convert_events_to_cues(transaction_events)
        
        # Get video properties
        import cv2
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps if fps > 0 else 0
        cap.release()
        
        if max_duration:
            duration = min(duration, max_duration)
        
        # Create VideoMetadata
        video_file = Path(video_path).name
        sync_mode = "cues" if len(transaction_cues) > 0 else "random"
        
        metadata = VideoMetadata(
            video_file=video_file,
            duration=duration,
            fps=fps,
            sync_mode=sync_mode,
            transaction_cues=transaction_cues,
            random_interval=30.0,
            description=f"Enhanced AI analysis: {len(transaction_cues)} transactions detected"
        )
        
        log.info(f"Created metadata with {len(transaction_cues)} cues, sync_mode: {sync_mode}")
        
        return metadata
    
    def _convert_custom_zones(self, custom_zones: List[Dict]) -> List[TransactionZone]:
        """Convert custom zone definitions to TransactionZone objects"""
        zones = []
        
        for zone_dict in custom_zones:
            zone = TransactionZone(
                zone_id=zone_dict.get("zone_id", f"zone_{len(zones)}"),
                name=zone_dict.get("name", f"Zone {len(zones)}"),
                bbox=tuple(zone_dict.get("bbox", [0.0, 0.0, 1.0, 1.0])),
                zone_type=zone_dict.get("zone_type", "generic"),
                vertical_type=zone_dict.get("vertical_type", "banking"),
                min_interaction_time=zone_dict.get("min_interaction_time", 10.0),
                max_interaction_time=zone_dict.get("max_interaction_time", 120.0),
                confidence_threshold=zone_dict.get("confidence_threshold", 0.7)
            )
            zones.append(zone)
        
        return zones
    
    def _convert_events_to_cues(self, transaction_events: List[Dict]) -> List[TransactionCue]:
        """Convert detected transaction events to TransactionCue objects"""
        cues = []
        
        for event in transaction_events:
            # Map transaction types to your existing system
            transaction_type = self._map_transaction_type(event)
            payment_method = event.get("payment_method", "Credit")
            
            # Create descriptive name
            description = self._create_cue_description(event)
            
            cue = TransactionCue(
                timestamp=event["timestamp"],
                transaction_type=transaction_type,
                payment_method=payment_method,
                description=description
            )
            
            cues.append(cue)
        
        # Sort by timestamp
        cues.sort(key=lambda x: x.timestamp)
        
        return cues
    
    def _map_transaction_type(self, event: Dict) -> str:
        """Map enhanced detection transaction types to existing system types"""
        detected_type = event.get("transaction_type", "standard_transaction")
        
        # Map complex types to simpler ones for existing system
        type_mapping = {
            # Banking
            "balance_inquiry": "inquiry",
            "withdrawal": "withdrawal",
            "complex_transaction": "purchase",
            "simple_transaction": "purchase",
            
            # QSR
            "quick_order": "purchase",
            "standard_order": "purchase", 
            "complex_order": "purchase",
            
            # Retail
            "single_item": "purchase",
            "standard_purchase": "purchase",
            "large_purchase": "purchase",
            
            # Default
            "standard_transaction": "purchase"
        }
        
        return type_mapping.get(detected_type, "purchase")
    
    def _create_cue_description(self, event: Dict) -> str:
        """Create descriptive name for transaction cue"""
        zone_name = event.get("zone_name", "Unknown Zone")
        transaction_type = event.get("transaction_type", "transaction")
        dwell_time = event.get("dwell_time", 0)
        confidence = event.get("confidence", 0)
        
        return f"{zone_name}: {transaction_type} ({dwell_time:.1f}s, {confidence:.0%} confidence)"
    
    async def analyze_and_save_enhanced_metadata(
        self, 
        video_path: str, 
        vertical_type: str,
        custom_zones: Optional[List[Dict]] = None,
        max_duration: Optional[float] = None
    ) -> bool:
        """
        Analyze video with enhanced detection and save metadata using existing system
        
        Args:
            video_path: Path to video file
            vertical_type: "banking", "qsr", or "retail"
            custom_zones: Optional custom zone definitions
            max_duration: Optional limit on analysis duration
            
        Returns:
            True if successful, False otherwise
        """
        
        try:
            # Perform enhanced analysis
            metadata = self.analyze_video_with_enhanced_detection(
                video_path=video_path,
                vertical_type=vertical_type,
                custom_zones=custom_zones,
                max_duration=max_duration
            )
            
            # Save using existing video sync manager
            success = video_sync_manager.save_video_metadata(
                Path(video_path).name,
                metadata,
                vertical_type
            )
            
            if success:
                log.info(f"Enhanced metadata saved for {video_path}")
                return True
            else:
                log.error(f"Failed to save enhanced metadata for {video_path}")
                return False
                
        except Exception as e:
            log.error(f"Error in enhanced analysis for {video_path}: {e}", exc_info=True)
            return False
    
    def batch_analyze_videos(
        self, 
        video_directory: str, 
        vertical_type: str,
        max_duration: Optional[float] = None
    ) -> Dict[str, bool]:
        """
        Batch analyze all videos in a directory
        
        Args:
            video_directory: Directory containing video files
            vertical_type: "banking", "qsr", or "retail"
            max_duration: Optional limit on analysis duration per video
            
        Returns:
            Dictionary mapping video files to success status
        """
        
        log.info(f"Starting batch analysis of {video_directory} for {vertical_type}")
        
        video_dir = Path(video_directory)
        if not video_dir.exists():
            log.error(f"Video directory not found: {video_directory}")
            return {}
        
        # Find video files
        video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv'}
        video_files = [f for f in video_dir.iterdir() 
                      if f.is_file() and f.suffix.lower() in video_extensions]
        
        log.info(f"Found {len(video_files)} video files to analyze")
        
        results = {}
        
        for i, video_file in enumerate(video_files, 1):
            log.info(f"Analyzing video {i}/{len(video_files)}: {video_file.name}")
            
            try:
                success = asyncio.run(self.analyze_and_save_enhanced_metadata(
                    video_path=str(video_file),
                    vertical_type=vertical_type,
                    max_duration=max_duration
                ))
                
                results[video_file.name] = success
                
                if success:
                    log.info(f"✓ Successfully analyzed {video_file.name}")
                else:
                    log.error(f"✗ Failed to analyze {video_file.name}")
                    
            except Exception as e:
                log.error(f"✗ Error analyzing {video_file.name}: {e}")
                results[video_file.name] = False
        
        successful = sum(results.values())
        log.info(f"Batch analysis complete: {successful}/{len(video_files)} successful")
        
        return results

# Global instance
enhanced_video_analysis = EnhancedVideoAnalysisIntegration()