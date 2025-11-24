"""
AI Detection Engine - YOLO-based object and person detection
Provides local, customizable detection with full control
"""

import cv2
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import time
from dataclasses import dataclass

from app.utils.enhanced_logger import get_enhanced_logger

log = get_enhanced_logger("detection_engine")


@dataclass
class Detection:
    """Single detection result"""
    class_id: int
    class_name: str
    confidence: float
    bbox: Tuple[float, float, float, float]  # (x1, y1, x2, y2)
    track_id: Optional[int] = None
    attributes: Optional[Dict[str, Any]] = None


class DetectionEngine:
    """
    YOLO-based detection engine for video analytics
    Supports YOLOv8 (ultralytics) for person and object detection
    """
    
    def __init__(self, model_path: Optional[str] = None, confidence_threshold: float = 0.5):
        """
        Initialize detection engine
        
        Args:
            model_path: Path to YOLO model weights (None = use default pretrained)
            confidence_threshold: Minimum confidence for detections (0-1)
        """
        self.model_path = model_path
        self.confidence_threshold = confidence_threshold
        self.model = None
        self.tracker = None
        self.is_initialized = False
        
        # Product mapping for retail detection
        self.product_mappings = self._load_product_mappings()
        
    def _load_product_mappings(self) -> Dict[str, Dict[str, Any]]:
        """Load COCO class to product mappings for retail"""
        # Map COCO classes to retail products
        return {
            "bottle": {"name": "BOTTLED WATER", "category": "beverages", "price": 4.99},
            "cup": {"name": "SODA CUP", "category": "beverages", "price": 1.99},
            "banana": {"name": "BANANAS LB", "category": "produce", "price": 0.59},
            "apple": {"name": "APPLES LB", "category": "produce", "price": 1.99},
            "orange": {"name": "ORANGES LB", "category": "produce", "price": 1.49},
            "broccoli": {"name": "BROCCOLI", "category": "produce", "price": 2.99},
            "carrot": {"name": "CARROTS", "category": "produce", "price": 1.79},
            "sandwich": {"name": "SANDWICH", "category": "deli", "price": 6.99},
            "pizza": {"name": "PIZZA SLICE", "category": "hot_food", "price": 3.99},
            "donut": {"name": "DONUT", "category": "bakery", "price": 1.49},
            "cake": {"name": "CAKE SLICE", "category": "bakery", "price": 4.99},
            "hot dog": {"name": "HOT DOG", "category": "hot_food", "price": 2.99},
        }
        
    def initialize(self):
        """Initialize YOLO model"""
        if self.is_initialized:
            return
            
        try:
            # Import ultralytics YOLO
            from ultralytics import YOLO
            
            # Load model
            if self.model_path and Path(self.model_path).exists():
                log.info(f"Loading custom YOLO model from {self.model_path}")
                self.model = YOLO(self.model_path)
            else:
                log.info("Loading default YOLOv8n model (pretrained)")
                self.model = YOLO('yolov8n.pt')  # Nano model - fast and lightweight
            
            log.info(f"YOLO model loaded successfully")
            log.info(f"Confidence threshold: {self.confidence_threshold}")
            
            self.is_initialized = True
            
        except ImportError:
            log.error("ultralytics not installed. Please install: pip install ultralytics")
            raise
        except Exception as e:
            log.error(f"Failed to initialize YOLO model: {e}")
            raise
    
    def detect_frame(
        self, 
        frame: np.ndarray, 
        detect_persons: bool = True,
        detect_objects: bool = False,
        track: bool = False
    ) -> List[Detection]:
        """
        Detect objects in a single frame
        
        Args:
            frame: OpenCV image (BGR format)
            detect_persons: Detect people
            detect_objects: Detect objects (products, etc.)
            track: Enable object tracking across frames
            
        Returns:
            List of Detection objects
        """
        if not self.is_initialized:
            self.initialize()
        
        try:
            # Run YOLO inference
            if track:
                results = self.model.track(frame, persist=True, conf=self.confidence_threshold, verbose=False)
            else:
                results = self.model(frame, conf=self.confidence_threshold, verbose=False)
            
            detections = []
            
            # Process results
            for result in results:
                boxes = result.boxes
                
                for i, box in enumerate(boxes):
                    # Get class info
                    class_id = int(box.cls[0])
                    class_name = self.model.names[class_id]
                    confidence = float(box.conf[0])
                    
                    # Filter by detection type
                    if detect_persons and class_name != "person":
                        continue
                    if detect_objects and class_name == "person":
                        continue
                    
                    # Get bounding box (xyxy format)
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    
                    # Get tracking ID if available
                    track_id = None
                    if track and hasattr(box, 'id') and box.id is not None:
                        track_id = int(box.id[0])
                    
                    # Create detection
                    detection = Detection(
                        class_id=class_id,
                        class_name=class_name,
                        confidence=confidence,
                        bbox=(float(x1), float(y1), float(x2), float(y2)),
                        track_id=track_id
                    )
                    
                    detections.append(detection)
            
            return detections
            
        except Exception as e:
            log.error(f"Detection error: {e}")
            return []
    
    def detect_video(
        self,
        video_path: str,
        detect_persons: bool = True,
        detect_objects: bool = False,
        track: bool = True,
        frame_skip: int = 1,
        callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Process entire video and return all detections
        
        Args:
            video_path: Path to video file
            detect_persons: Detect people
            detect_objects: Detect objects
            track: Enable tracking
            frame_skip: Process every Nth frame (1 = all frames)
            callback: Progress callback function(frame_num, total_frames, detections)
            
        Returns:
            Dictionary with video info and all detections
        """
        if not self.is_initialized:
            self.initialize()
        
        video_path = Path(video_path)
        if not video_path.exists():
            raise FileNotFoundError(f"Video not found: {video_path}")
        
        log.info(f"Processing video: {video_path.name}")
        
        # Open video
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        duration = total_frames / fps if fps > 0 else 0
        
        log.info(f"Video: {width}x{height}, {fps:.2f} FPS, {total_frames} frames, {duration:.2f}s")
        
        all_detections = []
        frame_count = 0
        processed_count = 0
        start_time = time.time()
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Skip frames
                if frame_count % frame_skip != 0:
                    frame_count += 1
                    continue
                
                # Detect in frame
                timestamp = frame_count / fps
                detections = self.detect_frame(frame, detect_persons, detect_objects, track)
                
                # Add timestamp and frame number to each detection
                for det in detections:
                    all_detections.append({
                        "frame_number": frame_count,
                        "timestamp": timestamp,
                        "class_id": det.class_id,
                        "class_name": det.class_name,
                        "confidence": det.confidence,
                        "bbox": det.bbox,
                        "track_id": det.track_id,
                        "attributes": det.attributes
                    })
                
                processed_count += 1
                frame_count += 1
                
                # Progress callback
                if callback and processed_count % 30 == 0:  # Every 30 processed frames
                    callback(frame_count, total_frames, len(all_detections))
                
                # Log progress
                if processed_count % 100 == 0:
                    elapsed = time.time() - start_time
                    fps_processing = processed_count / elapsed if elapsed > 0 else 0
                    progress = (frame_count / total_frames) * 100
                    log.info(f"Progress: {progress:.1f}% ({frame_count}/{total_frames} frames) - {fps_processing:.1f} FPS - {len(all_detections)} detections")
        
        finally:
            cap.release()
        
        elapsed = time.time() - start_time
        
        result = {
            "video_path": str(video_path),
            "filename": video_path.name,
            "duration": duration,
            "fps": fps,
            "resolution": (width, height),
            "total_frames": total_frames,
            "processed_frames": processed_count,
            "frame_skip": frame_skip,
            "processing_time": elapsed,
            "processing_fps": processed_count / elapsed if elapsed > 0 else 0,
            "total_detections": len(all_detections),
            "detections": all_detections,
            "settings": {
                "detect_persons": detect_persons,
                "detect_objects": detect_objects,
                "track": track,
                "confidence_threshold": self.confidence_threshold
            }
        }
        
        log.info(f"Video processing complete: {processed_count} frames in {elapsed:.2f}s ({result['processing_fps']:.1f} FPS)")
        log.info(f"Total detections: {len(all_detections)}")
        
        return result
    
    def get_product_info(self, class_name: str) -> Optional[Dict[str, Any]]:
        """Get product information from detected object class"""
        return self.product_mappings.get(class_name.lower())
    
    def set_confidence_threshold(self, threshold: float):
        """Update confidence threshold"""
        self.confidence_threshold = max(0.0, min(1.0, threshold))
        log.info(f"Confidence threshold updated to {self.confidence_threshold}")
    
    def get_class_names(self) -> List[str]:
        """Get all detectable class names"""
        if not self.is_initialized:
            self.initialize()
        return list(self.model.names.values())


# Global singleton instance
detection_engine = DetectionEngine()
