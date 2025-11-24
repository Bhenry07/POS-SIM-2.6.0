"""
Transaction Detector - Generate transaction data from AI detections
Detects when persons interact with ATMs/tellers/POS and generates realistic transactions
"""

from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import time

from app.models.analytics import (
    Detection as DBDetection,
    TransactionEvent,
    DetectionZone,
    VideoFile,
    EventType
)
from app.services.transaction_generator import TransactionGenerator
from app.services.formatters import to_text_sections
from app.utils.enhanced_logger import get_enhanced_logger

log = get_enhanced_logger("transaction_detector")


class PersonTrack:
    """Track a person's movement through zones"""
    def __init__(self, track_id: int, first_seen: float):
        self.track_id = track_id
        self.first_seen = first_seen
        self.last_seen = first_seen
        self.zones_entered: Dict[int, float] = {}  # zone_id -> enter_timestamp
        self.zones_exited: Dict[int, float] = {}   # zone_id -> exit_timestamp
        self.transactions_generated: List[int] = []  # event_ids
    
    def update(self, timestamp: float):
        """Update last seen time"""
        self.last_seen = timestamp
    
    def enter_zone(self, zone_id: int, timestamp: float):
        """Record zone entry"""
        if zone_id not in self.zones_entered:
            self.zones_entered[zone_id] = timestamp
            log.debug(f"Track {self.track_id} entered zone {zone_id} at {timestamp:.2f}s")
    
    def exit_zone(self, zone_id: int, timestamp: float):
        """Record zone exit"""
        if zone_id in self.zones_entered and zone_id not in self.zones_exited:
            self.zones_exited[zone_id] = timestamp
            log.debug(f"Track {self.track_id} exited zone {zone_id} at {timestamp:.2f}s")
    
    def get_dwell_time(self, zone_id: int, current_time: float) -> float:
        """Get time spent in zone"""
        if zone_id not in self.zones_entered:
            return 0.0
        enter_time = self.zones_entered[zone_id]
        exit_time = self.zones_exited.get(zone_id, current_time)
        return exit_time - enter_time


class TransactionDetector:
    """
    Detects transaction events from person detections and zone interactions
    Generates realistic transaction data for detected events
    """
    
    def __init__(self):
        """Initialize transaction detector"""
        self.tracks: Dict[int, PersonTrack] = {}  # track_id -> PersonTrack
        self.track_timeout = 5.0  # seconds before considering track lost
    
    def process_detections(
        self,
        db: Session,
        video_file_id: int,
        detections: List[Dict[str, Any]],
        zones: List[DetectionZone],
        video_info: Dict[str, Any]
    ) -> List[TransactionEvent]:
        """
        Process all detections and generate transaction events
        
        Args:
            db: Database session
            video_file_id: ID of video file
            detections: List of detection dictionaries from detection_engine
            zones: List of detection zones
            video_info: Video metadata (fps, resolution, etc.)
            
        Returns:
            List of generated TransactionEvent objects
        """
        log.info(f"Processing {len(detections)} detections across {len(zones)} zones")
        
        # Get video file
        video_file = db.query(VideoFile).filter(VideoFile.id == video_file_id).first()
        if not video_file:
            raise ValueError(f"Video file {video_file_id} not found")
        
        # Get video properties
        frame_width, frame_height = video_info.get("resolution", (1920, 1080))
        
        # Sort detections by timestamp
        sorted_detections = sorted(detections, key=lambda d: d["timestamp"])
        
        # Filter person detections only
        person_detections = [d for d in sorted_detections if d["class_name"] == "person"]
        
        log.info(f"Found {len(person_detections)} person detections")
        
        # Track persons and detect zone interactions
        events = []
        self.tracks = {}
        
        for detection in person_detections:
            timestamp = detection["timestamp"]
            track_id = detection.get("track_id")
            bbox = detection["bbox"]
            
            if track_id is None:
                continue  # Skip untracked detections
            
            # Update or create track
            if track_id not in self.tracks:
                self.tracks[track_id] = PersonTrack(track_id, timestamp)
            
            track = self.tracks[track_id]
            track.update(timestamp)
            
            # Check which zones this person is in
            for zone in zones:
                if not zone.is_active:
                    continue
                
                # Check if person's bbox overlaps with zone
                in_zone = self._is_bbox_in_zone(bbox, zone, frame_width, frame_height)
                
                if in_zone:
                    # Person is in zone
                    if zone.id not in track.zones_entered:
                        track.enter_zone(zone.id, timestamp)
                    
                    # Check if dwell time threshold met
                    dwell_time = track.get_dwell_time(zone.id, timestamp)
                    
                    if dwell_time >= zone.min_dwell_time:
                        # Check if we already generated transaction for this zone visit
                        if zone.id not in track.zones_exited:
                            # Generate transaction
                            if zone.trigger_on_person_enter:
                                event = self._generate_transaction_event(
                                    db=db,
                                    video_file=video_file,
                                    zone=zone,
                                    track=track,
                                    timestamp=timestamp,
                                    dwell_time=dwell_time
                                )
                                if event:
                                    events.append(event)
                                    track.transactions_generated.append(event.id)
                                    # Mark as exited to prevent duplicate transactions
                                    track.exit_zone(zone.id, timestamp)
                
                else:
                    # Person left zone
                    if zone.id in track.zones_entered and zone.id not in track.zones_exited:
                        track.exit_zone(zone.id, timestamp)
                        
                        # Generate exit transaction if configured
                        if zone.trigger_on_person_exit:
                            dwell_time = track.get_dwell_time(zone.id, timestamp)
                            if dwell_time >= zone.min_dwell_time:
                                event = self._generate_transaction_event(
                                    db=db,
                                    video_file=video_file,
                                    zone=zone,
                                    track=track,
                                    timestamp=timestamp,
                                    dwell_time=dwell_time,
                                    event_type=EventType.PERSON_DEPARTED
                                )
                                if event:
                                    events.append(event)
                                    track.transactions_generated.append(event.id)
        
        log.info(f"Generated {len(events)} transaction events from {len(self.tracks)} person tracks")
        
        return events
    
    def _is_bbox_in_zone(
        self,
        bbox: Tuple[float, float, float, float],
        zone: DetectionZone,
        frame_width: int,
        frame_height: int,
        iou_threshold: float = 0.3
    ) -> bool:
        """Check if bounding box overlaps with zone"""
        # Normalize bbox
        x1, y1, x2, y2 = bbox
        norm_bbox = (
            x1 / frame_width,
            y1 / frame_height,
            x2 / frame_width,
            y2 / frame_height
        )
        
        # Calculate IoU
        iou = self._calculate_iou(
            (zone.x1, zone.y1, zone.x2, zone.y2),
            norm_bbox
        )
        
        return iou >= iou_threshold
    
    def _calculate_iou(
        self,
        box1: Tuple[float, float, float, float],
        box2: Tuple[float, float, float, float]
    ) -> float:
        """Calculate Intersection over Union"""
        x1_1, y1_1, x2_1, y2_1 = box1
        x1_2, y1_2, x2_2, y2_2 = box2
        
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)
        
        if x2_i < x1_i or y2_i < y1_i:
            return 0.0
        
        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    
    def _generate_transaction_event(
        self,
        db: Session,
        video_file: VideoFile,
        zone: DetectionZone,
        track: PersonTrack,
        timestamp: float,
        dwell_time: float,
        event_type: EventType = None
    ) -> Optional[TransactionEvent]:
        """Generate a transaction event"""
        try:
            # Determine event type from zone type if not specified
            if event_type is None:
                zone_type = zone.zone_type
                if zone_type == "atm":
                    event_type = EventType.ATM_TRANSACTION
                elif zone_type == "teller_station":
                    event_type = EventType.TELLER_TRANSACTION
                elif zone_type == "pos_terminal":
                    event_type = EventType.POS_TRANSACTION
                else:
                    event_type = EventType.ATM_TRANSACTION  # default
            
            # Determine vertical type
            vertical_type = video_file.vertical_type or "banking"
            
            # Initialize transaction generator
            terminal_id = video_file.terminal_id or "TERMINAL01"
            tx_generator = TransactionGenerator(vertical_type, terminal_id)
            
            # Get zone-specific transaction config
            zone_config = zone.transaction_config or {}
            
            # Generate transaction based on vertical and zone type
            if vertical_type == "banking":
                sub_type = "atm" if zone.zone_type == "atm" else "teller"
                transaction = tx_generator.generate_banking_transaction(
                    sub_type=sub_type,
                    **zone_config
                )
            elif vertical_type == "retail":
                min_items = zone_config.get("min_items", 1)
                max_items = zone_config.get("max_items", 10)
                transaction = tx_generator.generate_retail_transaction(
                    min_items=min_items,
                    max_items=max_items
                )
            elif vertical_type == "qsr":
                min_items = zone_config.get("min_items", 1)
                max_items = zone_config.get("max_items", 6)
                transaction = tx_generator.generate_qsr_transaction(
                    min_items=min_items,
                    max_items=max_items
                )
            else:
                log.warning(f"Unknown vertical type: {vertical_type}")
                return None
            
            # Adjust transaction timestamp to match video timestamp
            # Calculate actual datetime from video start + offset
            video_start = video_file.created_at
            transaction_time = video_start + timedelta(seconds=timestamp)
            transaction["timestamp"] = transaction_time.isoformat()
            
            # Add video-specific metadata
            transaction["videoTimestamp"] = timestamp
            transaction["videoFrameTime"] = timestamp
            transaction["zoneId"] = zone.id
            transaction["zoneName"] = zone.zone_name
            transaction["personTrackId"] = track.track_id
            transaction["dwellTime"] = dwell_time
            
            # Format transaction as text (Searchlight format)
            text_sections = to_text_sections(transaction)
            transaction_text = "".join(text_sections)
            
            # Create transaction event
            event = TransactionEvent(
                video_file_id=video_file.id,
                zone_id=zone.id,
                event_timestamp=timestamp,
                event_type=event_type.value,
                person_track_id=track.track_id,
                dwell_time=dwell_time,
                transaction_id=transaction.get("transactionId"),
                transaction_data=transaction,
                transaction_text=transaction_text,
                confidence=0.85  # Base confidence, can be adjusted
            )
            
            db.add(event)
            db.commit()
            db.refresh(event)
            
            log.info(f"Generated {event_type.value} at {timestamp:.2f}s (zone: {zone.zone_name}, track: {track.track_id}, dwell: {dwell_time:.1f}s)")
            
            return event
            
        except Exception as e:
            log.error(f"Error generating transaction event: {e}", exc_info=True)
            return None
    
    def export_transactions_to_text(
        self,
        db: Session,
        video_file_id: int,
        output_dir: str
    ) -> str:
        """
        Export all transactions for a video to .txt file (Searchlight format)
        
        Args:
            db: Database session
            video_file_id: ID of video file
            output_dir: Output directory path
            
        Returns:
            Path to created file
        """
        from pathlib import Path
        
        # Get video file
        video_file = db.query(VideoFile).filter(VideoFile.id == video_file_id).first()
        if not video_file:
            raise ValueError(f"Video file {video_file_id} not found")
        
        # Get all transaction events
        events = db.query(TransactionEvent).filter(
            TransactionEvent.video_file_id == video_file_id
        ).order_by(TransactionEvent.event_timestamp).all()
        
        if not events:
            log.warning(f"No transaction events found for video {video_file_id}")
            return None
        
        # Create output directory
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create filename with timestamp
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{video_file.terminal_id or 'TERMINAL'}_{timestamp_str}_A.txt"
        output_path = output_dir / filename
        
        # Write transactions to file
        with open(output_path, 'w') as f:
            for event in events:
                if event.transaction_text:
                    f.write(event.transaction_text)
                    f.write("\n")  # Separator between transactions
        
        # Update export status
        for event in events:
            event.is_exported = True
            event.exported_at = datetime.utcnow()
            event.export_path = str(output_path)
        
        db.commit()
        
        log.info(f"Exported {len(events)} transactions to {output_path}")
        
        return str(output_path)


# Global singleton instance
transaction_detector = TransactionDetector()
