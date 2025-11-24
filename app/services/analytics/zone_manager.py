"""
Zone Manager - Define and manage detection zones (ATMs, teller stations, POS)
"""

from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy.orm import Session
from pathlib import Path
import json

from app.models.analytics import DetectionZone, DetectionType, VideoFile
from app.utils.enhanced_logger import get_enhanced_logger
from app.utils.database import get_db

log = get_enhanced_logger("zone_manager")


class ZoneManager:
    """
    Manages detection zones in videos
    Zones define where ATMs, teller stations, or POS terminals are located
    """
    
    def __init__(self):
        """Initialize zone manager"""
        pass
    
    def create_zone(
        self,
        db: Session,
        video_file_id: int,
        zone_name: str,
        zone_type: DetectionType,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        min_dwell_time: float = 3.0,
        trigger_on_person_enter: bool = True,
        trigger_on_person_exit: bool = False,
        transaction_config: Optional[Dict[str, Any]] = None
    ) -> DetectionZone:
        """
        Create a new detection zone
        
        Args:
            db: Database session
            video_file_id: ID of video file
            zone_name: Name of zone (e.g., "ATM_01", "TELLER_MAIN")
            zone_type: Type of zone (ATM, TELLER_STATION, POS_TERMINAL)
            x1, y1, x2, y2: Normalized bounding box coordinates (0-1)
            min_dwell_time: Minimum time person must be in zone to trigger transaction (seconds)
            trigger_on_person_enter: Generate transaction when person enters zone
            trigger_on_person_exit: Generate transaction when person exits zone
            transaction_config: Custom transaction generation config
            
        Returns:
            Created DetectionZone
        """
        # Validate coordinates
        if not (0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1):
            raise ValueError("Invalid zone coordinates. Must be normalized 0-1 with x1<x2 and y1<y2")
        
        # Check if video exists
        video = db.query(VideoFile).filter(VideoFile.id == video_file_id).first()
        if not video:
            raise ValueError(f"Video file {video_file_id} not found")
        
        # Create zone
        zone = DetectionZone(
            video_file_id=video_file_id,
            zone_name=zone_name,
            zone_type=zone_type.value,
            x1=x1,
            y1=y1,
            x2=x2,
            y2=y2,
            min_dwell_time=min_dwell_time,
            trigger_on_person_enter=trigger_on_person_enter,
            trigger_on_person_exit=trigger_on_person_exit,
            transaction_config=transaction_config or {}
        )
        
        db.add(zone)
        db.commit()
        db.refresh(zone)
        
        log.info(f"Created zone '{zone_name}' for video {video_file_id}: {zone_type.value} at ({x1:.3f},{y1:.3f})-({x2:.3f},{y2:.3f})")
        
        return zone
    
    def get_zones_for_video(self, db: Session, video_file_id: int) -> List[DetectionZone]:
        """Get all zones for a video"""
        return db.query(DetectionZone).filter(
            DetectionZone.video_file_id == video_file_id,
            DetectionZone.is_active == True
        ).all()
    
    def get_zone(self, db: Session, zone_id: int) -> Optional[DetectionZone]:
        """Get zone by ID"""
        return db.query(DetectionZone).filter(DetectionZone.id == zone_id).first()
    
    def update_zone(
        self,
        db: Session,
        zone_id: int,
        **updates
    ) -> DetectionZone:
        """Update zone properties"""
        zone = self.get_zone(db, zone_id)
        if not zone:
            raise ValueError(f"Zone {zone_id} not found")
        
        for key, value in updates.items():
            if hasattr(zone, key):
                setattr(zone, key, value)
        
        db.commit()
        db.refresh(zone)
        
        log.info(f"Updated zone {zone_id}: {updates}")
        
        return zone
    
    def delete_zone(self, db: Session, zone_id: int):
        """Delete a zone"""
        zone = self.get_zone(db, zone_id)
        if not zone:
            raise ValueError(f"Zone {zone_id} not found")
        
        db.delete(zone)
        db.commit()
        
        log.info(f"Deleted zone {zone_id}")
    
    def is_point_in_zone(
        self,
        zone: DetectionZone,
        x: float,
        y: float,
        frame_width: int,
        frame_height: int
    ) -> bool:
        """
        Check if a point is inside a zone
        
        Args:
            zone: DetectionZone
            x, y: Point coordinates (pixel coordinates)
            frame_width, frame_height: Video frame dimensions
            
        Returns:
            True if point is in zone
        """
        # Convert pixel coordinates to normalized
        norm_x = x / frame_width
        norm_y = y / frame_height
        
        return (zone.x1 <= norm_x <= zone.x2 and zone.y1 <= norm_y <= zone.y2)
    
    def is_bbox_in_zone(
        self,
        zone: DetectionZone,
        bbox: Tuple[float, float, float, float],
        frame_width: int,
        frame_height: int,
        iou_threshold: float = 0.3
    ) -> bool:
        """
        Check if a bounding box overlaps with a zone
        
        Args:
            zone: DetectionZone
            bbox: Bounding box (x1, y1, x2, y2) in pixel coordinates
            frame_width, frame_height: Video frame dimensions
            iou_threshold: Minimum IoU to consider overlap (0-1)
            
        Returns:
            True if bbox overlaps zone
        """
        # Normalize bbox coordinates
        x1, y1, x2, y2 = bbox
        norm_bbox = (
            x1 / frame_width,
            y1 / frame_height,
            x2 / frame_width,
            y2 / frame_height
        )
        
        # Calculate IoU (Intersection over Union)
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
        """Calculate Intersection over Union between two boxes"""
        x1_1, y1_1, x2_1, y2_1 = box1
        x1_2, y1_2, x2_2, y2_2 = box2
        
        # Calculate intersection
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)
        
        if x2_i < x1_i or y2_i < y1_i:
            return 0.0
        
        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        
        # Calculate union
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection
        
        if union == 0:
            return 0.0
        
        return intersection / union
    
    def export_zones(self, db: Session, video_file_id: int, output_path: str):
        """Export zones to JSON file"""
        zones = self.get_zones_for_video(db, video_file_id)
        
        zones_data = []
        for zone in zones:
            zones_data.append({
                "id": zone.id,
                "name": zone.zone_name,
                "type": zone.zone_type,
                "coordinates": {
                    "x1": zone.x1,
                    "y1": zone.y1,
                    "x2": zone.x2,
                    "y2": zone.y2
                },
                "settings": {
                    "min_dwell_time": zone.min_dwell_time,
                    "trigger_on_person_enter": zone.trigger_on_person_enter,
                    "trigger_on_person_exit": zone.trigger_on_person_exit
                },
                "transaction_config": zone.transaction_config
            })
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(zones_data, f, indent=2)
        
        log.info(f"Exported {len(zones)} zones to {output_path}")
    
    def import_zones(self, db: Session, video_file_id: int, input_path: str) -> List[DetectionZone]:
        """Import zones from JSON file"""
        input_path = Path(input_path)
        if not input_path.exists():
            raise FileNotFoundError(f"Zone file not found: {input_path}")
        
        with open(input_path, 'r') as f:
            zones_data = json.load(f)
        
        created_zones = []
        for zone_data in zones_data:
            coords = zone_data["coordinates"]
            settings = zone_data.get("settings", {})
            
            zone = self.create_zone(
                db=db,
                video_file_id=video_file_id,
                zone_name=zone_data["name"],
                zone_type=DetectionType(zone_data["type"]),
                x1=coords["x1"],
                y1=coords["y1"],
                x2=coords["x2"],
                y2=coords["y2"],
                min_dwell_time=settings.get("min_dwell_time", 3.0),
                trigger_on_person_enter=settings.get("trigger_on_person_enter", True),
                trigger_on_person_exit=settings.get("trigger_on_person_exit", False),
                transaction_config=zone_data.get("transaction_config")
            )
            created_zones.append(zone)
        
        log.info(f"Imported {len(created_zones)} zones from {input_path}")
        
        return created_zones
    
    def create_default_banking_zones(
        self,
        db: Session,
        video_file_id: int,
        num_atms: int = 2,
        num_tellers: int = 2
    ) -> List[DetectionZone]:
        """
        Create default zones for a banking video
        Distributes ATMs and tellers evenly across the frame
        """
        zones = []
        
        # Create ATM zones in top row
        for i in range(num_atms):
            x1 = i / num_atms
            x2 = (i + 1) / num_atms
            zone = self.create_zone(
                db=db,
                video_file_id=video_file_id,
                zone_name=f"ATM_{i+1:02d}",
                zone_type=DetectionType.ATM,
                x1=x1,
                y1=0.0,
                x2=x2,
                y2=0.5,
                min_dwell_time=5.0
            )
            zones.append(zone)
        
        # Create teller zones in bottom row
        for i in range(num_tellers):
            x1 = i / num_tellers
            x2 = (i + 1) / num_tellers
            zone = self.create_zone(
                db=db,
                video_file_id=video_file_id,
                zone_name=f"TELLER_{i+1:02d}",
                zone_type=DetectionType.TELLER_STATION,
                x1=x1,
                y1=0.5,
                x2=x2,
                y2=1.0,
                min_dwell_time=10.0
            )
            zones.append(zone)
        
        log.info(f"Created {len(zones)} default banking zones for video {video_file_id}")
        
        return zones


# Global singleton instance
zone_manager = ZoneManager()
