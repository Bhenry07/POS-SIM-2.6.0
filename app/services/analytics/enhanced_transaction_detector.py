"""
Enhanced Transaction Detector - Improved AI detection for transaction events
Uses YOLOv8 person detection + behavioral pattern analysis + zone interactions
"""

from typing import List, Dict, Any, Optional, Tuple
import cv2
import numpy as np
from pathlib import Path
import logging
from dataclasses import dataclass
from collections import defaultdict, deque
from datetime import datetime, timedelta

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    # Use ASCII-safe message to avoid Windows console encoding issues
    print("WARNING: Ultralytics YOLO not available - enhanced detection disabled")

from app.utils.enhanced_logger import get_enhanced_logger

log = get_enhanced_logger("enhanced_transaction_detector")

@dataclass
class PersonDetection:
    """Enhanced person detection with tracking"""
    person_id: int
    bbox: Tuple[float, float, float, float]  # x1, y1, x2, y2
    confidence: float
    timestamp: float
    frame_number: int
    center_point: Tuple[float, float]
    
@dataclass
class TransactionZone:
    """Enhanced zone definition with behavior patterns"""
    zone_id: str
    name: str
    bbox: Tuple[float, float, float, float]  # normalized coordinates
    zone_type: str  # "atm", "pos", "teller", "counter", "queue"
    vertical_type: str  # "banking", "qsr", "retail"
    min_interaction_time: float = 10.0  # seconds
    max_interaction_time: float = 120.0  # seconds
    confidence_threshold: float = 0.7
    
@dataclass 
class PersonTrajectory:
    """Track person movement and behavior over time"""
    person_id: int
    detections: List[PersonDetection]
    zones_visited: Dict[str, List[float]]  # zone_id -> [enter_time, exit_time, ...]
    interaction_times: Dict[str, float]  # zone_id -> total_interaction_seconds
    transaction_events: List[Dict]
    first_seen: float
    last_seen: float
    
    def add_detection(self, detection: PersonDetection):
        """Add new detection to trajectory"""
        self.detections.append(detection)
        self.last_seen = detection.timestamp
        
    def get_dwell_time_in_zone(self, zone_id: str, current_time: float = None) -> float:
        """Calculate total time spent in a specific zone"""
        if zone_id not in self.zones_visited:
            return 0.0
            
        times = self.zones_visited[zone_id]
        total_dwell = 0.0
        
        # Process enter/exit pairs
        for i in range(0, len(times), 2):
            enter_time = times[i]
            exit_time = times[i + 1] if i + 1 < len(times) else (current_time or self.last_seen)
            total_dwell += exit_time - enter_time
            
        return total_dwell

class EnhancedTransactionDetector:
    """
    Enhanced transaction detector using:
    1. YOLOv8 for accurate person detection
    2. Person tracking across frames
    3. Zone-based interaction analysis
    4. Behavioral pattern recognition
    5. Vertical-specific transaction classification
    """
    
    def __init__(self, model_path: str = "yolov8n.pt"):
        """Initialize enhanced detector"""
        self.model_path = model_path
        self.model = None
        self.person_trajectories: Dict[int, PersonTrajectory] = {}
        self.next_person_id = 1
        self.tracking_distance_threshold = 100.0  # pixels
        self.trajectory_timeout = 5.0  # seconds before considering person "lost"
        
        # Load YOLO model if available
        if YOLO_AVAILABLE:
            # Try direct loading with weights_only=False first (faster and more reliable for YOLO)
            try:
                import torch
                # Use context manager for safer fallback
                with torch.serialization.safe_globals([]):
                    # Load with weights_only=False for YOLO models (trusted source)
                    original_load = torch.load
                    def yolo_safe_load(*args, **kwargs):
                        kwargs['weights_only'] = False
                        return original_load(*args, **kwargs)
                    torch.load = yolo_safe_load
                    
                    self.model = YOLO(model_path)
                    
                    # Restore original torch.load
                    torch.load = original_load
                    
                log.info(f"✅ Successfully loaded YOLO model (weights_only=False): {model_path}")
                
            except Exception as e:
                log.error(f"❌ Failed to load YOLO model with weights_only=False: {e}")
                # Try with safe globals as backup
                try:
                    import torch
                    if hasattr(torch.serialization, 'add_safe_globals'):
                        # Add comprehensive safe globals for YOLO model loading
                        safe_globals = [
                            torch.nn.modules.container.Sequential,
                            torch.nn.modules.conv.Conv2d,
                            torch.nn.modules.batchnorm.BatchNorm2d,
                            torch.nn.modules.activation.ReLU,
                            torch.nn.modules.activation.SiLU,
                            torch.nn.modules.pooling.MaxPool2d,
                            torch.nn.modules.pooling.AdaptiveAvgPool2d,
                            torch.nn.modules.linear.Linear,
                            torch.nn.modules.dropout.Dropout,
                            torch.nn.modules.upsampling.Upsample,
                            torch.nn.parameter.Parameter,
                        ]
                        
                        # Add YOLO-specific classes if available
                        try:
                            from ultralytics.nn.tasks import DetectionModel
                            from ultralytics.nn.modules import Detect, C2f, SPPF, Conv, Bottleneck
                            safe_globals.extend([DetectionModel, Detect, C2f, SPPF, Conv, Bottleneck])
                        except ImportError:
                            pass
                        
                        # Add all safe globals
                        torch.serialization.add_safe_globals(safe_globals)
                        log.info("Added PyTorch safe globals for YOLO model loading")
                    
                    self.model = YOLO(model_path)
                    log.info(f"✅ Successfully loaded YOLO model with safe globals: {model_path}")
                    
                except Exception as e2:
                    log.error(f"❌ Safe globals YOLO loading also failed: {e2}")
                    log.warning("🔄 Will continue with motion-based fallback detection")
                    self.model = None
        else:
            log.warning("YOLO not available - using fallback detection")
    
    def detect_persons_in_frame(self, frame: np.ndarray, timestamp: float, frame_number: int) -> List[PersonDetection]:
        """Detect persons in a single frame using YOLO"""
        if not self.model:
            return self._fallback_motion_detection(frame, timestamp, frame_number)
        
        try:
            # Run YOLO inference
            results = self.model(frame, verbose=False)
            
            person_detections = []
            
            for result in results:
                boxes = result.boxes
                if boxes is None:
                    continue
                    
                for i, box in enumerate(boxes):
                    # Filter for person class (class 0 in COCO)
                    if int(box.cls[0]) == 0:  # person class
                        confidence = float(box.conf[0])
                        
                        # Filter by confidence
                        if confidence < 0.5:
                            continue
                            
                        # Get bounding box coordinates
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        
                        # Calculate center point
                        center_x = (x1 + x2) / 2
                        center_y = (y1 + y2) / 2
                        
                        detection = PersonDetection(
                            person_id=0,  # Will be assigned during tracking
                            bbox=(float(x1), float(y1), float(x2), float(y2)),
                            confidence=confidence,
                            timestamp=timestamp,
                            frame_number=frame_number,
                            center_point=(center_x, center_y)
                        )
                        
                        person_detections.append(detection)
            
            return person_detections
            
        except Exception as e:
            log.error(f"YOLO detection failed: {e}")
            return self._fallback_motion_detection(frame, timestamp, frame_number)
    
    def _fallback_motion_detection(self, frame: np.ndarray, timestamp: float, frame_number: int) -> List[PersonDetection]:
        """Fallback to motion detection if YOLO fails"""
        # Simplified motion detection as fallback
        # This could be enhanced with background subtraction, etc.
        detections = []
        
        # Simple motion detection placeholder
        # In practice, you'd implement background subtraction here
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # For now, return empty list - motion detection alone isn't reliable enough
        # The focus should be on getting YOLO working properly
        return detections
    
    def update_person_tracking(self, detections: List[PersonDetection]) -> List[PersonDetection]:
        """Update person tracking across frames"""
        current_time = detections[0].timestamp if detections else 0.0
        
        # Clean up old trajectories
        self._cleanup_old_trajectories(current_time)
        
        # Assign person IDs based on proximity to existing tracks
        tracked_detections = []
        used_person_ids = set()
        
        for detection in detections:
            best_match_id = None
            best_distance = float('inf')
            
            # Find closest existing person trajectory
            for person_id, trajectory in self.person_trajectories.items():
                if person_id in used_person_ids:
                    continue
                    
                if not trajectory.detections:
                    continue
                    
                # Calculate distance to last known position
                last_detection = trajectory.detections[-1]
                distance = self._calculate_distance(
                    detection.center_point,
                    last_detection.center_point
                )
                
                # Check time gap
                time_gap = current_time - last_detection.timestamp
                if time_gap > self.trajectory_timeout:
                    continue
                
                if distance < self.tracking_distance_threshold and distance < best_distance:
                    best_distance = distance
                    best_match_id = person_id
            
            # Assign person ID
            if best_match_id is not None:
                detection.person_id = best_match_id
                used_person_ids.add(best_match_id)
                self.person_trajectories[best_match_id].add_detection(detection)
            else:
                # Create new trajectory
                detection.person_id = self.next_person_id
                trajectory = PersonTrajectory(
                    person_id=self.next_person_id,
                    detections=[detection],
                    zones_visited={},
                    interaction_times={},
                    transaction_events=[],
                    first_seen=current_time,
                    last_seen=current_time
                )
                self.person_trajectories[self.next_person_id] = trajectory
                self.next_person_id += 1
            
            tracked_detections.append(detection)
        
        return tracked_detections
    
    def analyze_zone_interactions(self, detections: List[PersonDetection], zones: List[TransactionZone]) -> List[Dict]:
        """Analyze person-zone interactions for transaction detection"""
        transaction_events = []
        
        for detection in detections:
            person_id = detection.person_id
            trajectory = self.person_trajectories.get(person_id)
            
            if not trajectory:
                continue
            
            # Normalize detection bbox to 0-1 range
            frame_height, frame_width = 1080, 1920  # Default, should be passed in
            norm_bbox = (
                detection.bbox[0] / frame_width,
                detection.bbox[1] / frame_height,
                detection.bbox[2] / frame_width,
                detection.bbox[3] / frame_height
            )
            
            # Check intersection with each zone
            for zone in zones:
                is_in_zone = self._bbox_intersects_zone(norm_bbox, zone.bbox)
                zone_id = zone.zone_id
                
                # Track zone entry/exit
                was_in_zone = zone_id in trajectory.zones_visited and len(trajectory.zones_visited[zone_id]) % 2 == 1
                
                if is_in_zone and not was_in_zone:
                    # Person entered zone
                    if zone_id not in trajectory.zones_visited:
                        trajectory.zones_visited[zone_id] = []
                    trajectory.zones_visited[zone_id].append(detection.timestamp)
                    log.debug(f"Person {person_id} entered zone {zone_id} at {detection.timestamp:.2f}s")
                
                elif not is_in_zone and was_in_zone:
                    # Person exited zone
                    trajectory.zones_visited[zone_id].append(detection.timestamp)
                    
                    # Calculate interaction time
                    dwell_time = trajectory.get_dwell_time_in_zone(zone_id, detection.timestamp)
                    
                    # Check if this constitutes a transaction
                    if zone.min_interaction_time <= dwell_time <= zone.max_interaction_time:
                        transaction_event = self._create_transaction_event(
                            person_id=person_id,
                            zone=zone,
                            dwell_time=dwell_time,
                            timestamp=detection.timestamp
                        )
                        transaction_events.append(transaction_event)
                        trajectory.transaction_events.append(transaction_event)
                        
                        log.info(f"Transaction detected: Person {person_id} in {zone.name} for {dwell_time:.1f}s")
        
        return transaction_events
    
    def _create_transaction_event(self, person_id: int, zone: TransactionZone, 
                                dwell_time: float, timestamp: float) -> Dict:
        """Create transaction event based on zone interaction"""
        
        # Determine transaction type based on zone and dwell time
        transaction_type = self._classify_transaction_type(zone, dwell_time)
        payment_method = self._suggest_payment_method(zone.vertical_type, dwell_time)
        
        # Calculate confidence based on dwell time and zone characteristics
        confidence = self._calculate_transaction_confidence(zone, dwell_time)
        
        return {
            "timestamp": timestamp,
            "person_id": person_id,
            "zone_id": zone.zone_id,
            "zone_name": zone.name,
            "zone_type": zone.zone_type,
            "vertical_type": zone.vertical_type,
            "transaction_type": transaction_type,
            "payment_method": payment_method,
            "dwell_time": dwell_time,
            "confidence": confidence,
            "event_type": "transaction_detected"
        }
    
    def _classify_transaction_type(self, zone: TransactionZone, dwell_time: float) -> str:
        """Classify transaction type based on zone and interaction duration"""
        
        if zone.vertical_type == "banking":
            if zone.zone_type == "atm":
                if dwell_time < 30:
                    return "balance_inquiry"
                elif dwell_time < 60:
                    return "withdrawal"
                else:
                    return "complex_transaction"
            elif zone.zone_type == "teller":
                if dwell_time < 45:
                    return "simple_transaction"
                else:
                    return "complex_transaction"
        
        elif zone.vertical_type == "qsr":
            if dwell_time < 20:
                return "quick_order"
            elif dwell_time < 45:
                return "standard_order"
            else:
                return "complex_order"
        
        elif zone.vertical_type == "retail":
            if dwell_time < 15:
                return "single_item"
            elif dwell_time < 45:
                return "standard_purchase"
            else:
                return "large_purchase"
        
        return "standard_transaction"
    
    def _suggest_payment_method(self, vertical_type: str, dwell_time: float) -> str:
        """Suggest payment method based on vertical and interaction time"""
        
        # Longer interactions often indicate card/complex payments
        if dwell_time > 60:
            return "Credit"
        elif dwell_time > 30:
            return "Debit"
        else:
            return "Cash"
    
    def _calculate_transaction_confidence(self, zone: TransactionZone, dwell_time: float) -> float:
        """Calculate confidence score for transaction detection"""
        
        # Base confidence from zone threshold
        base_confidence = zone.confidence_threshold
        
        # Adjust based on dwell time (optimal range gives higher confidence)
        optimal_min = zone.min_interaction_time * 1.5
        optimal_max = zone.max_interaction_time * 0.8
        
        if optimal_min <= dwell_time <= optimal_max:
            time_factor = 1.0  # Perfect timing
        elif dwell_time < optimal_min:
            time_factor = dwell_time / optimal_min  # Too quick
        else:
            time_factor = optimal_max / dwell_time  # Too long
        
        # Combine factors
        confidence = base_confidence * time_factor
        return min(max(confidence, 0.1), 1.0)  # Clamp between 0.1 and 1.0
    
    def _calculate_distance(self, point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
        """Calculate Euclidean distance between two points"""
        return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
    
    def _bbox_intersects_zone(self, bbox: Tuple[float, float, float, float], 
                            zone_bbox: Tuple[float, float, float, float]) -> bool:
        """Check if bounding box intersects with zone"""
        x1, y1, x2, y2 = bbox
        zx1, zy1, zx2, zy2 = zone_bbox
        
        # Check for intersection
        return not (x2 < zx1 or x1 > zx2 or y2 < zy1 or y1 > zy2)
    
    def _cleanup_old_trajectories(self, current_time: float):
        """Remove old trajectories that haven't been updated"""
        to_remove = []
        
        for person_id, trajectory in self.person_trajectories.items():
            if current_time - trajectory.last_seen > self.trajectory_timeout:
                to_remove.append(person_id)
        
        for person_id in to_remove:
            log.debug(f"Removing old trajectory for person {person_id}")
            del self.person_trajectories[person_id]
    
    def _finalize_ongoing_interactions(self, zones: List[TransactionZone], video_duration: float) -> List[Dict]:
        """Finalize any ongoing zone interactions at end of video"""
        final_transactions = []
        
        for person_id, trajectory in self.person_trajectories.items():
            for zone in zones:
                zone_id = zone.zone_id
                
                # Check if person is currently in a zone (odd number of timestamps = entered but not exited)
                if (zone_id in trajectory.zones_visited and 
                    len(trajectory.zones_visited[zone_id]) % 2 == 1):
                    
                    # Calculate dwell time using video end as exit time
                    dwell_time = trajectory.get_dwell_time_in_zone(zone_id, video_duration)
                    
                    # Check if this constitutes a transaction
                    if zone.min_interaction_time <= dwell_time <= zone.max_interaction_time:
                        transaction_event = self._create_transaction_event(
                            person_id=person_id,
                            zone=zone,
                            dwell_time=dwell_time,
                            timestamp=video_duration
                        )
                        final_transactions.append(transaction_event)
                        log.info(f"Finalized transaction for Person {person_id} in {zone_id}: {dwell_time:.1f}s dwell time")
        
        return final_transactions
    
    def process_video_for_transactions(self, video_path: str, zones: List[TransactionZone], 
                                     max_duration: Optional[float] = None) -> List[Dict]:
        """Process entire video and return detected transaction events"""
        
        log.info(f"Processing video: {video_path}")
        
        if not Path(video_path).exists():
            raise FileNotFoundError(f"Video not found: {video_path}")
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps if fps > 0 else 0
        
        if max_duration:
            duration = min(duration, max_duration)
            frame_count = int(fps * duration)
        
        log.info(f"Video: {duration:.1f}s, {fps:.1f}fps, {frame_count} frames")
        
        all_transaction_events = []
        frame_number = 0
        
        # Process video frame by frame
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            timestamp = frame_number / fps
            if max_duration and timestamp > max_duration:
                break
            
            # Detect persons in frame
            detections = self.detect_persons_in_frame(frame, timestamp, frame_number)
            
            # Update tracking
            tracked_detections = self.update_person_tracking(detections)
            
            # Analyze zone interactions
            transaction_events = self.analyze_zone_interactions(tracked_detections, zones)
            all_transaction_events.extend(transaction_events)
            
            frame_number += 1
            
            # Progress logging
            if frame_number % (fps * 10) == 0:  # Every 10 seconds
                progress = (frame_number / frame_count) * 100
                log.info(f"Processing: {progress:.1f}% ({len(all_transaction_events)} transactions so far)")
        
        cap.release()
        
        # Finalize any ongoing zone interactions at end of video
        final_transactions = self._finalize_ongoing_interactions(zones, duration)
        all_transaction_events.extend(final_transactions)
        
        log.info(f"Processing complete: {len(all_transaction_events)} transactions detected")
        
        return all_transaction_events

# Factory function to create zones for different verticals
def create_default_zones(vertical_type: str, video_resolution: Tuple[int, int] = (1920, 1080)) -> List[TransactionZone]:
    """Create default transaction zones for different vertical types"""
    zones = []
    
    if vertical_type == "banking":
        # ATM zone (center-right of frame)
        zones.append(TransactionZone(
            zone_id="atm_1",
            name="ATM Terminal",
            bbox=(0.6, 0.3, 0.9, 0.8),  # Right side of frame
            zone_type="atm",
            vertical_type="banking",
            min_interaction_time=15.0,
            max_interaction_time=120.0,
            confidence_threshold=0.8
        ))
        
        # Teller window zone (left side)
        zones.append(TransactionZone(
            zone_id="teller_1",
            name="Teller Window 1",
            bbox=(0.1, 0.2, 0.4, 0.7),  # Left side of frame
            zone_type="teller",
            vertical_type="banking",
            min_interaction_time=20.0,
            max_interaction_time=180.0,
            confidence_threshold=0.8
        ))
    
    elif vertical_type == "qsr":
        # Counter ordering zone
        zones.append(TransactionZone(
            zone_id="counter_1",
            name="Order Counter",
            bbox=(0.3, 0.4, 0.7, 0.8),  # Center-bottom of frame
            zone_type="counter",
            vertical_type="qsr",
            min_interaction_time=10.0,
            max_interaction_time=90.0,
            confidence_threshold=0.7
        ))
        
        # Drive-through window
        zones.append(TransactionZone(
            zone_id="drive_thru_1", 
            name="Drive-Through Window",
            bbox=(0.7, 0.2, 1.0, 0.6),  # Right side of frame
            zone_type="drive_thru",
            vertical_type="qsr",
            min_interaction_time=8.0,
            max_interaction_time=60.0,
            confidence_threshold=0.7
        ))
    
    elif vertical_type == "retail":
        # Checkout counter zone
        zones.append(TransactionZone(
            zone_id="checkout_1",
            name="Checkout Counter 1",
            bbox=(0.2, 0.5, 0.5, 0.9),  # Bottom-left of frame
            zone_type="pos",
            vertical_type="retail",
            min_interaction_time=12.0,
            max_interaction_time=120.0,
            confidence_threshold=0.7
        ))
        
        # Self-checkout zone
        zones.append(TransactionZone(
            zone_id="self_checkout_1",
            name="Self-Checkout 1",
            bbox=(0.5, 0.5, 0.8, 0.9),  # Bottom-right of frame
            zone_type="self_checkout",
            vertical_type="retail",
            min_interaction_time=8.0,
            max_interaction_time=180.0,
            confidence_threshold=0.6
        ))
    
    return zones

# Global instance (only create if YOLO is available)
enhanced_detector = EnhancedTransactionDetector() if YOLO_AVAILABLE else None