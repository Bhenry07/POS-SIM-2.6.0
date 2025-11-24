"""
Video Analysis Engine for Auto-Detecting Transaction Cues

This module analyzes video files to automatically detect moments when
transactions are likely occurring, creating metadata cues without manual input.

Detection Methods:
1. Motion Detection - Identifies when objects/people move in frame
2. Scene Change Detection - Detects cuts, camera angle changes
3. Activity Recognition - Identifies transaction-like behaviors
4. Audio Analysis - Detects register sounds, beeps, voices (optional)
5. Face/Person Detection - Tracks when people enter/exit frame
"""
from __future__ import annotations

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("[WARNING] cv2 not available - video analysis features will be disabled")

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    np = None
    print("[WARNING] numpy not available - video analysis features will be disabled")

from typing import List, Dict, Tuple, Optional
from pathlib import Path
import json
from dataclasses import dataclass, asdict
from datetime import timedelta
import logging

from app.services.video_sync_manager import VideoMetadata, TransactionCue
from app.utils.enhanced_logger import get_enhanced_logger

logger = get_enhanced_logger("video_analysis")

@dataclass
class DetectedActivity:
    """Represents a detected activity that might be a transaction"""
    timestamp: float
    confidence: float
    activity_type: str  # "motion", "scene_change", "person_detected", "activity_peak"
    description: str
    frame_number: int
    additional_data: dict = None

class VideoAnalysisEngine:
    """Analyzes videos to automatically detect transaction moments"""
    
    def __init__(self):
        if not CV2_AVAILABLE or not NUMPY_AVAILABLE:
            logger.warning("cv2 or numpy not available - video analysis will not work")
        
        # Adaptive thresholds based on video duration
        self.base_motion_threshold = 2000  # More sensitive base threshold
        self.base_confidence_threshold = 0.3  # Lower confidence barrier
        self.base_min_cue_separation = 2.0  # Allow closer transactions
        self.base_window_size = 90  # 3-second windows at 30fps
        
        # Long video handling
        self.long_video_threshold = 300  # 5 minutes
        self.very_long_video_threshold = 1800  # 30 minutes
    
    def _calculate_frame_skip(self, duration: float, fps: float) -> int:
        """
        Calculate how many frames to skip based on video duration
        Balances speed vs accuracy
        """
        if duration < 300:  # < 5 minutes
            return 1  # Process every frame
        elif duration < 1800:  # < 30 minutes
            return 2  # Process every 2nd frame
        elif duration < 3600:  # < 1 hour
            return 3  # Process every 3rd frame
        else:  # > 1 hour
            return 5  # Process every 5th frame (6 fps at 30fps video)
        
    def _get_adaptive_thresholds(self, video_duration: float) -> dict:
        """Get adaptive thresholds based on video duration"""
        
        if video_duration <= self.long_video_threshold:
            # Short videos: use stricter thresholds
            return {
                'motion_threshold': self.base_motion_threshold * 1.5,
                'confidence_threshold': self.base_confidence_threshold + 0.2,
                'min_cue_separation': self.base_min_cue_separation * 2,
                'window_size': self.base_window_size // 2
            }
        elif video_duration <= self.very_long_video_threshold:
            # Medium videos: use base thresholds
            return {
                'motion_threshold': self.base_motion_threshold,
                'confidence_threshold': self.base_confidence_threshold,
                'min_cue_separation': self.base_min_cue_separation,
                'window_size': self.base_window_size
            }
        else:
            # Long videos: use more sensitive thresholds
            return {
                'motion_threshold': 500,  # Much more sensitive
                'confidence_threshold': 0.05,  # Much lower bar  
                'min_cue_separation': 0.5,  # Much closer together
                'window_size': self.base_window_size * 2  # Larger windows
            }
        
    def analyze_video(self, video_path: str, max_duration: Optional[float] = None, progress_callback=None) -> VideoMetadata:
        """
        Analyze a video file and generate transaction cues automatically
        
        Args:
            video_path: Path to video file
            max_duration: Optional maximum duration to analyze (for testing)
            progress_callback: Optional callback function(percent, message) to track progress
            
        Returns:
            VideoMetadata with auto-generated transaction cues
        """
        
        if not CV2_AVAILABLE or not NUMPY_AVAILABLE:
            raise ImportError("cv2 (OpenCV) or numpy is not installed. Install with: pip install opencv-python numpy")
        
        logger.info(f"Starting video analysis: {video_path}")
        
        if not Path(video_path).exists():
            # Try looking in videos directory
            videos_dir = Path(__file__).parent.parent.parent / "videos"
            full_path = videos_dir / video_path
            if full_path.exists():
                video_path = str(full_path)
            else:
                raise FileNotFoundError(f"Video file not found: {video_path}")
        
        # Open video
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps if fps > 0 else 0
        
        if max_duration:
            duration = min(duration, max_duration)
            frame_count = int(fps * duration)
        
        logger.info(f"Video properties: {duration:.1f}s, {fps:.1f}fps, {frame_count} frames")
        
        # Callback: Video loaded
        if progress_callback:
            progress_callback(15, "Loading video...")
        
        # Get adaptive thresholds for this video duration
        thresholds = self._get_adaptive_thresholds(duration)
        logger.info(f"Using adaptive thresholds for {duration:.1f}s video: {thresholds}")
        
        # Callback: Starting analysis
        if progress_callback:
            progress_callback(20, "Starting analysis...")
        
        # Analyze video for activities
        activities = self._detect_activities(cap, fps, frame_count, max_duration, thresholds, duration, progress_callback)
        
        # Callback: Converting to cues
        if progress_callback:
            progress_callback(75, "Processing results...")
        
        # Convert activities to transaction cues
        transaction_cues = self._activities_to_cues(activities, duration, thresholds)
        
        # Callback: Finalizing
        if progress_callback:
            progress_callback(90, "Finalizing...")
        
        # Determine best sync mode
        sync_mode = "cues" if len(transaction_cues) > 0 else "random"
        
        # Create metadata
        video_file = Path(video_path).name
        metadata = VideoMetadata(
            video_file=video_file,
            duration=duration,
            fps=fps,
            sync_mode=sync_mode,
            transaction_cues=transaction_cues,
            random_interval=30.0,
            description=f"Auto-generated metadata with {len(transaction_cues)} detected cues"
        )
        
        cap.release()
        
        # Callback: Complete
        if progress_callback:
            progress_callback(100, "Complete!")
        
        logger.info(f"Analysis complete: {len(transaction_cues)} cues detected")
        return metadata
    
    def _detect_activities(self, cap: cv2.VideoCapture, fps: float, 
                          frame_count: int, max_duration: Optional[float], 
                          thresholds: dict, video_duration: float, progress_callback=None) -> List[DetectedActivity]:
        """Detect various activities in the video that might indicate transactions"""
        
        activities = []
        prev_frame = None
        prev_gray = None
        prev_hist = None
        
        frame_num = 0
        processed_frames = 0
        motion_scores = []
        scene_change_scores = []
        
        # Calculate frame skip for performance
        frame_skip = self._calculate_frame_skip(video_duration, fps)
        logger.info(f"Using frame skip: {frame_skip} (processing every {frame_skip} frame(s))")
        
        # Process frames
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            timestamp = frame_num / fps
            
            # Stop if we've reached max duration
            if max_duration and timestamp > max_duration:
                break
            
            # Skip frames based on strategy (except first frame)
            if frame_num > 0 and frame_num % frame_skip != 0:
                frame_num += 1
                continue
            
            # Convert to grayscale for analysis
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            if prev_gray is not None:
                # Motion detection
                motion_score = self._detect_motion(gray, prev_gray)
                motion_scores.append((timestamp, motion_score))
                
                # Scene change detection
                scene_score = self._detect_scene_change(frame, prev_frame)
                scene_change_scores.append((timestamp, scene_score))
                
                # Activity detection (combination of motion + scene changes)
                activity_score = self._calculate_activity_score(motion_score, scene_score, thresholds)
                
                # Record significant activities
                if motion_score > thresholds['motion_threshold']:
                    activities.append(DetectedActivity(
                        timestamp=timestamp,
                        confidence=min(motion_score / (thresholds['motion_threshold'] * 2), 1.0),
                        activity_type="motion",
                        description=f"Significant motion detected (score: {motion_score:.0f})",
                        frame_number=frame_num,
                        additional_data={"motion_score": motion_score}
                    ))
                
                # Use fixed scene change threshold (0.3) as it's already well-tuned
                if scene_score > 0.3:
                    activities.append(DetectedActivity(
                        timestamp=timestamp,
                        confidence=scene_score,
                        activity_type="scene_change",
                        description=f"Scene change detected (score: {scene_score:.2f})",
                        frame_number=frame_num,
                        additional_data={"scene_score": scene_score}
                    ))
                
                processed_frames += 1
            
            prev_frame = frame.copy() if frame_skip > 1 else frame
            prev_gray = gray.copy()
            frame_num += 1
            
            # Progress logging and callback - MORE FREQUENT UPDATES
            if processed_frames % 10 == 0:  # Every 10 PROCESSED frames
                progress = (frame_num / frame_count) * 100
                progress = min(int(progress * 0.55 + 20), 70)  # Scale to 20-75%
                logger.info(f"Analysis progress: {progress:.1f}% (frame {frame_num}/{frame_count})")
                if progress_callback:
                    progress_callback(progress, f"Analyzing... {progress:.0f}% complete")
        
        # Post-process to find activity peaks (likely transaction moments)
        peak_activities = self._find_activity_peaks(motion_scores, scene_change_scores, thresholds)
        activities.extend(peak_activities)
        
        # For very long videos, add time-based segmentation
        if video_duration > self.very_long_video_threshold:
            segment_activities = self._add_temporal_segmentation(activities, video_duration)
            activities.extend(segment_activities)
        
        # Sort by timestamp
        activities.sort(key=lambda x: x.timestamp)
        
        logger.info(f"Detected {len(activities)} activities")
        return activities
    
    def _detect_motion(self, current_gray: np.ndarray, prev_gray: np.ndarray) -> float:
        """Detect motion between two frames"""
        
        # Calculate absolute difference
        diff = cv2.absdiff(current_gray, prev_gray)
        
        # Apply threshold to get binary image
        _, thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
        
        # Calculate motion score (number of changed pixels)
        motion_score = np.sum(thresh) / 255
        
        return motion_score
    
    def _detect_scene_change(self, current_frame: np.ndarray, prev_frame: np.ndarray) -> float:
        """Detect scene changes using histogram comparison"""
        
        # Calculate histograms
        current_hist = cv2.calcHist([current_frame], [0, 1, 2], None, [50, 50, 50], [0, 256, 0, 256, 0, 256])
        prev_hist = cv2.calcHist([prev_frame], [0, 1, 2], None, [50, 50, 50], [0, 256, 0, 256, 0, 256])
        
        # Compare histograms using correlation
        correlation = cv2.compareHist(current_hist, prev_hist, cv2.HISTCMP_CORREL)
        
        # Convert to difference score (1.0 = complete change, 0.0 = no change)
        scene_change_score = 1.0 - correlation
        
        return scene_change_score
    
    def _calculate_activity_score(self, motion_score: float, scene_score: float, thresholds: dict) -> float:
        """Combine motion and scene change scores to get overall activity"""
        
        # Normalize motion score
        normalized_motion = min(motion_score / (thresholds['motion_threshold'] * 2), 1.0)
        
        # Combine scores (weighted combination)
        activity_score = (normalized_motion * 0.7) + (scene_score * 0.3)
        
        return activity_score
    
    def _find_activity_peaks(self, motion_scores: List[Tuple[float, float]], 
                           scene_scores: List[Tuple[float, float]], 
                           thresholds: dict) -> List[DetectedActivity]:
        """Find peaks in activity that likely represent transaction moments"""
        
        activities = []
        
        if not motion_scores:
            return activities
        
        # Combine motion and scene scores with timestamps
        combined_scores = []
        for i, (timestamp, motion) in enumerate(motion_scores):
            scene = scene_scores[i][1] if i < len(scene_scores) else 0
            activity = self._calculate_activity_score(motion, scene, thresholds)
            combined_scores.append((timestamp, activity))
        
        # Use adaptive window size
        window_size = thresholds['window_size']
        confidence_threshold = thresholds['confidence_threshold']
        
        for i in range(window_size, len(combined_scores) - window_size):
            timestamp, current_score = combined_scores[i]
            
            # Check if this is a local maximum
            is_peak = True
            for j in range(i - window_size, i + window_size + 1):
                if j != i and combined_scores[j][1] >= current_score:
                    is_peak = False
                    break
            
            # If it's a peak and above threshold, consider it an activity
            if is_peak and current_score > confidence_threshold:
                activities.append(DetectedActivity(
                    timestamp=timestamp,
                    confidence=current_score,
                    activity_type="activity_peak",
                    description=f"Activity peak detected (confidence: {current_score:.2f})",
                    frame_number=i,
                    additional_data={"activity_score": current_score}
                ))
        
        return activities
    
    def _activities_to_cues(self, activities: List[DetectedActivity], 
                           video_duration: float, thresholds: dict) -> List[TransactionCue]:
        """Convert detected activities to transaction cues"""
        
        # Filter activities by confidence and type
        confidence_threshold = thresholds['confidence_threshold']
        high_confidence_activities = [
            a for a in activities 
            if a.confidence >= confidence_threshold
        ]
        
        # Group nearby activities (within min_cue_separation seconds)
        grouped_activities = self._group_nearby_activities(high_confidence_activities, thresholds)
        
        # Convert to transaction cues
        cues = []
        
        for i, activity_group in enumerate(grouped_activities):
            # Use the highest confidence activity in the group
            best_activity = max(activity_group, key=lambda x: x.confidence)
            
            # Determine transaction type based on timing and position in video
            transaction_type = self._determine_transaction_type(
                best_activity.timestamp, 
                video_duration, 
                i, 
                len(grouped_activities)
            )
            
            # Generate description
            description = self._generate_cue_description(
                best_activity, 
                transaction_type, 
                i + 1
            )
            
            cue = TransactionCue(
                timestamp=best_activity.timestamp,
                transaction_type=transaction_type,
                payment_method=self._suggest_payment_method(i),
                description=description
            )
            
            cues.append(cue)
        
        logger.info(f"Generated {len(cues)} transaction cues from {len(activities)} activities")
        return cues
    
    def _group_nearby_activities(self, activities: List[DetectedActivity], 
                                thresholds: dict) -> List[List[DetectedActivity]]:
        """Group activities that are close together in time"""
        
        if not activities:
            return []
        
        min_cue_separation = thresholds['min_cue_separation']
        
        # Sort by timestamp
        sorted_activities = sorted(activities, key=lambda x: x.timestamp)
        
        groups = []
        current_group = [sorted_activities[0]]
        
        for activity in sorted_activities[1:]:
            # If this activity is close to the last one in current group, add to group
            if activity.timestamp - current_group[-1].timestamp <= min_cue_separation:
                current_group.append(activity)
            else:
                # Start new group
                groups.append(current_group)
                current_group = [activity]
        
        # Don't forget the last group
        groups.append(current_group)
        
        return groups
    
    def _determine_transaction_type(self, timestamp: float, duration: float, 
                                  cue_index: int, total_cues: int) -> str:
        """Determine the most likely transaction type based on timing and context"""
        
        # Calculate position in video (0.0 to 1.0)
        position = timestamp / duration
        
        # Transaction type probabilities based on position and context
        if total_cues <= 2:
            # Simple video, just purchases
            return "purchase"
        
        # More complex logic for longer videos
        if position < 0.2:
            # Early in video - likely customer arriving/starting
            return "purchase"
        elif position > 0.8:
            # Late in video - might be completion or special case
            if cue_index % 4 == 0:  # Occasional void
                return "void"
            else:
                return "purchase"
        else:
            # Middle of video - mix of transaction types
            if cue_index % 6 == 0:  # Occasional return
                return "return"
            elif cue_index % 8 == 0:  # Occasional void
                return "void"
            else:
                return "purchase"
    
    def _suggest_payment_method(self, cue_index: int) -> str:
        """Suggest payment method based on cue position"""
        
        payment_methods = ["Cash", "Credit", "Debit", "Mobile", "Gift Card"]
        
        # Vary payment methods
        return payment_methods[cue_index % len(payment_methods)]
    
    def _generate_cue_description(self, activity: DetectedActivity, 
                                transaction_type: str, cue_number: int) -> str:
        """Generate a descriptive name for the transaction cue"""
        
        base_descriptions = {
            "purchase": [
                "Customer checkout begins",
                "Items being scanned", 
                "Payment processing",
                "Transaction completion",
                "Customer purchase"
            ],
            "return": [
                "Customer return process",
                "Item return verification",
                "Return transaction"
            ],
            "void": [
                "Transaction cancellation",
                "Void process initiated",
                "Price check void"
            ]
        }
        
        descriptions = base_descriptions.get(transaction_type, ["Transaction activity"])
        description = descriptions[(cue_number - 1) % len(descriptions)]
        
        # Add activity context
        activity_context = ""
        if activity.activity_type == "motion":
            activity_context = " (high motion detected)"
        elif activity.activity_type == "scene_change":
            activity_context = " (scene change detected)"
        elif activity.activity_type == "activity_peak":
            activity_context = " (activity peak)"
        
        return f"{description}{activity_context}"
    
    def _add_temporal_segmentation(self, activities: List[DetectedActivity], 
                                  video_duration: float) -> List[DetectedActivity]:
        """Add time-based transaction cues for very long videos to ensure coverage"""
        
        segment_activities = []
        
        # For videos longer than 30 minutes, add regular temporal markers
        if video_duration > 1800:  # 30 minutes
            segment_interval = 120  # Every 2 minutes
            segment_count = int(video_duration / segment_interval)
            
            for i in range(1, segment_count):
                timestamp = i * segment_interval
                
                # Add some randomness to avoid too regular patterns
                timestamp += (i % 3 - 1) * 15  # ±15 seconds variance
                
                if timestamp > 0 and timestamp < video_duration:
                    segment_activities.append(DetectedActivity(
                        timestamp=timestamp,
                        confidence=0.4,  # Medium confidence for temporal segments
                        activity_type="temporal_segment",
                        description=f"Temporal marker {i} (long video segmentation)",
                        frame_number=int(timestamp * 30),  # Approximate frame
                        additional_data={"segment_index": i, "interval": segment_interval}
                    ))
        
        return segment_activities
    
    def analyze_and_save_metadata(self, video_path: str, vertical_type: str = None, 
                                 max_duration: Optional[float] = None) -> bool:
        """Analyze video and automatically save metadata"""
        
        try:
            # Analyze the video
            metadata = self.analyze_video(video_path, max_duration)
            
            # Save the metadata
            from app.services.video_sync_manager import video_sync_manager
            success = video_sync_manager.save_video_metadata(
                Path(video_path).name, 
                metadata, 
                vertical_type
            )
            
            if success:
                logger.info(f"Auto-generated metadata saved for {video_path}")
                return True
            else:
                logger.error(f"Failed to save metadata for {video_path}")
                return False
                
        except Exception as e:
            logger.error(f"Error analyzing video {video_path}: {e}")
            return False
    
    def analyze_video_people_count(self, video_path: str, max_duration: Optional[float] = None, 
                                   progress_callback=None, people_threshold: int = 1) -> VideoMetadata:
        """
        Analyze video using people count logic:
        - Start transaction timer when more than people_threshold people present
        - Stop timer when people_threshold or fewer people remain
        - Each start/stop cycle = 1 transaction window
        
        Args:
            video_path: Path to video file
            max_duration: Optional maximum duration to analyze
            progress_callback: Optional callback(percent, message)
            people_threshold: Number of people to trigger transaction (default: 1, so >1 starts timer)
            
        Returns:
            VideoMetadata with people-count-based transaction cues
        """
        
        if not CV2_AVAILABLE or not NUMPY_AVAILABLE:
            raise ImportError("cv2 (OpenCV) or numpy is not installed")
        
        # Try to use YOLO-based person detection
        try:
            from app.services.analytics.enhanced_transaction_detector import EnhancedTransactionDetector, YOLO_AVAILABLE
            
            if not YOLO_AVAILABLE:
                logger.warning("YOLO not available, falling back to motion-based detection")
                return self.analyze_video(video_path, max_duration, progress_callback)
            
            detector = EnhancedTransactionDetector()
            
        except ImportError:
            logger.warning("Enhanced detector not available, falling back to motion-based detection")
            return self.analyze_video(video_path, max_duration, progress_callback)
        
        logger.info(f"Starting people-count analysis: {video_path} (threshold: >{people_threshold} people)")
        
        if not Path(video_path).exists():
            videos_dir = Path(__file__).parent.parent.parent / "videos"
            full_path = videos_dir / video_path
            if full_path.exists():
                video_path = str(full_path)
            else:
                raise FileNotFoundError(f"Video file not found: {video_path}")
        
        # Open video
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps if fps > 0 else 0
        
        if max_duration:
            duration = min(duration, max_duration)
            frame_count = int(fps * duration)
        
        logger.info(f"Video properties: {duration:.1f}s, {fps:.1f}fps, {frame_count} frames")
        
        if progress_callback:
            progress_callback(15, "Loading video...")
        
        # Track transaction windows
        transaction_windows = []
        in_transaction = False
        transaction_start = None
        people_counts = []  # For debugging/visualization
        
        frame_num = 0
        frame_skip = max(1, int(fps / 5))  # Process 5 frames per second
        
        logger.info(f"Processing every {frame_skip} frame(s)")
        
        if progress_callback:
            progress_callback(20, "Detecting people...")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            timestamp = frame_num / fps
            
            if max_duration and timestamp > max_duration:
                break
            
            # Skip frames for performance
            if frame_num % frame_skip != 0:
                frame_num += 1
                continue
            
            # Detect people in frame
            try:
                results = detector.model(frame, verbose=False)
                people_in_frame = 0
                
                # Count person detections (class 0 in COCO dataset)
                for result in results:
                    boxes = result.boxes
                    for box in boxes:
                        if int(box.cls[0]) == 0:  # Person class
                            if float(box.conf[0]) > 0.5:  # Confidence threshold
                                people_in_frame += 1
                
                people_counts.append((timestamp, people_in_frame))
                
                # Transaction logic: >threshold starts, ≤threshold stops
                if not in_transaction and people_in_frame > people_threshold:
                    # Start transaction
                    in_transaction = True
                    transaction_start = timestamp
                    logger.info(f"Transaction START at {timestamp:.2f}s ({people_in_frame} people)")
                
                elif in_transaction and people_in_frame <= people_threshold:
                    # Stop transaction
                    in_transaction = False
                    transaction_end = timestamp
                    duration_sec = transaction_end - transaction_start
                    
                    # Only record if transaction lasted reasonable time (>2 seconds)
                    if duration_sec >= 2.0:
                        transaction_windows.append({
                            "start": transaction_start,
                            "end": transaction_end,
                            "duration": duration_sec
                        })
                        logger.info(f"Transaction END at {transaction_end:.2f}s (duration: {duration_sec:.1f}s)")
                
            except Exception as e:
                logger.error(f"Error detecting people at frame {frame_num}: {e}")
            
            frame_num += 1
            
            # Progress updates
            if frame_num % 30 == 0:
                progress = min(int((frame_num / frame_count) * 50 + 20), 70)
                if progress_callback:
                    progress_callback(progress, f"Analyzing... {progress}%")
        
        # Handle case where transaction is still active at end of video
        if in_transaction and transaction_start is not None:
            transaction_windows.append({
                "start": transaction_start,
                "end": duration,
                "duration": duration - transaction_start
            })
            logger.info(f"Transaction ongoing at end of video (duration: {duration - transaction_start:.1f}s)")
        
        cap.release()
        
        if progress_callback:
            progress_callback(75, "Converting to transaction cues...")
        
        # Convert transaction windows to cues
        transaction_cues = []
        for idx, window in enumerate(transaction_windows):
            # Create a cue at the midpoint of the transaction window
            midpoint = window["start"] + (window["duration"] / 2)
            
            transaction_cues.append(TransactionCue(
                timestamp=midpoint,
                transaction_type="purchase",
                terminal_id=None,
                items=None,
                payment_method="Cash" if idx % 2 == 0 else "Credit",
                amount_range=None,
                description=f"Transaction window {idx+1} (duration: {window['duration']:.1f}s, people-based)"
            ))
        
        logger.info(f"Detected {len(transaction_windows)} transaction windows -> {len(transaction_cues)} cues")
        
        if progress_callback:
            progress_callback(90, "Finalizing...")
        
        # Create metadata
        video_file = Path(video_path).name
        metadata = VideoMetadata(
            video_file=video_file,
            duration=duration,
            fps=fps,
            sync_mode="cues" if len(transaction_cues) > 0 else "random",
            transaction_cues=transaction_cues,
            random_interval=30.0,
            description=f"People-count analysis: {len(transaction_cues)} transactions detected (threshold: >{people_threshold} people)"
        )
        
        # Add people count data to metadata for visualization
        metadata_dict = asdict(metadata)
        metadata_dict["people_counts"] = people_counts
        metadata_dict["transaction_windows"] = transaction_windows
        metadata_dict["detection_method"] = "people_count"
        metadata_dict["people_threshold"] = people_threshold
        
        if progress_callback:
            progress_callback(100, "Complete!")
        
        logger.info(f"People-count analysis complete: {len(transaction_cues)} cues")
        
        # Return as VideoMetadata (people_counts will be lost in conversion, but saved separately)
        return metadata

# Global instance - only create if dependencies are available
try:
    video_analysis_engine = VideoAnalysisEngine() if (CV2_AVAILABLE and NUMPY_AVAILABLE) else None
except Exception as e:
    print(f"[WARNING] Could not initialize video analysis engine: {e}")
    video_analysis_engine = None