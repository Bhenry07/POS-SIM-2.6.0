"""
Debug person detection and tracking
"""

import cv2
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from app.services.analytics.enhanced_transaction_detector import EnhancedTransactionDetector, TransactionZone

def debug_person_detection():
    """Debug what YOLO is actually seeing"""
    
    detector = EnhancedTransactionDetector()
    
    # Test video
    video_path = "data/verticals/banking/videos/Walk-Up ATM-Banking_CEC_GH-20150221.160447-20150221.180137_1.mp4"
    
    print(f"Debugging person detection in: {Path(video_path).name}")
    print("=" * 60)
    
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    frame_count = 0
    max_frames = int(fps * 30)  # 30 seconds
    detections_log = []
    
    print(f"Processing {max_frames} frames ({30}s at {fps:.1f} fps)...")
    
    while frame_count < max_frames:
        ret, frame = cap.read()
        if not ret:
            break
        
        timestamp = frame_count / fps
        
        # Get person detections
        person_detections = detector.detect_persons_in_frame(frame, timestamp, frame_count)
        
        if person_detections:
            for detection in person_detections:
                detections_log.append({
                    'timestamp': timestamp,
                    'frame': frame_count,
                    'confidence': detection.confidence,
                    'bbox': detection.bbox,
                    'center': detection.center_point
                })
                print(f"Frame {frame_count:4d} ({timestamp:6.2f}s): Person detected - conf:{detection.confidence:.2f}, center:({detection.center_point[0]:.0f},{detection.center_point[1]:.0f})")
        
        frame_count += 1
        
        # Progress
        if frame_count % int(fps * 5) == 0:
            print(f"Progress: {frame_count}/{max_frames} frames ({frame_count/max_frames*100:.0f}%)")
    
    cap.release()
    
    print("\\n" + "=" * 60)
    print(f"Detection Summary:")
    print(f"Total frames processed: {frame_count}")
    print(f"Person detections found: {len(detections_log)}")
    
    if detections_log:
        print(f"\\nDetection Timeline:")
        for detection in detections_log:
            print(f"  {detection['timestamp']:6.2f}s: conf={detection['confidence']:.2f} at ({detection['center'][0]:.0f},{detection['center'][1]:.0f})")
        
        # Now test tracking
        print(f"\\n" + "=" * 60)
        print("Testing Person Tracking:")
        
        # Simulate the tracking process
        cap = cv2.VideoCapture(video_path)
        frame_count = 0
        
        # Create broad zones
        zones = [
            TransactionZone(
                zone_id="full_frame",
                name="Full Frame Zone",
                bbox=(0.0, 0.0, 1.0, 1.0),
                zone_type="atm",
                vertical_type="banking",
                min_interaction_time=3.0,  # Very low threshold
                max_interaction_time=180.0,
                confidence_threshold=0.3
            )
        ]
        
        all_detections = []
        
        while frame_count < max_frames:
            ret, frame = cap.read()
            if not ret:
                break
            
            timestamp = frame_count / fps
            detections = detector.detect_persons_in_frame(frame, timestamp, frame_count)
            
            if detections:
                # Update tracking
                tracked_detections = detector.update_person_tracking(detections)
                all_detections.extend(tracked_detections)
                
                # Analyze zone interactions
                zone_events = detector.analyze_zone_interactions(tracked_detections, zones)
                
                if zone_events:
                    for event in zone_events:
                        print(f"TRANSACTION EVENT: {event}")
            
            frame_count += 1
        
        cap.release()
        
        print(f"\\nTracking Results:")
        print(f"Total tracked detections: {len(all_detections)}")
        print(f"Person trajectories: {len(detector.person_trajectories)}")
        
        for person_id, trajectory in detector.person_trajectories.items():
            duration = trajectory.last_seen - trajectory.first_seen
            print(f"  Person {person_id}: {len(trajectory.detections)} detections, {duration:.1f}s duration")
            for zone_id, times in trajectory.zones_visited.items():
                dwell = trajectory.get_dwell_time_in_zone(zone_id, trajectory.last_seen)
                print(f"    Zone {zone_id}: {dwell:.1f}s dwell time")
    
    else:
        print("\\n❌ No person detections found!")
        print("This suggests:")
        print("  1. No people are visible in this video segment")
        print("  2. YOLO confidence is too low") 
        print("  3. People are too small/unclear in the frame")

if __name__ == "__main__":
    debug_person_detection()