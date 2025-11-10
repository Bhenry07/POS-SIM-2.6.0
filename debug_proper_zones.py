#!/usr/bin/env python3
"""
Debug script to test proper zone configuration for banking videos
"""
import cv2
import logging
from pathlib import Path
from app.services.analytics.enhanced_transaction_detector import (
    EnhancedTransactionDetector, 
    TransactionZone,
    create_default_zones
)

# Setup logging
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

def main():
    # Initialize detector
    detector = EnhancedTransactionDetector()
    
    # Test video - use available QSR video
    video_path = Path("videos/BK12355-POS-1-BK12355-20250911.100112-20250911.100205.mp4")
    if not video_path.exists():
        print(f"Video not found: {video_path}")
        return
    
    print(f"Testing enhanced detection with proper QSR zones on: {video_path.name}")
    
    # Open video
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    print(f"Video info: {width}x{height}, {fps:.1f} fps, {total_frames} frames")
    
    # Create proper QSR zones using the factory function
    zones = create_default_zones("qsr", (width, height))
    print(f"\\nCreated {len(zones)} QSR zones:")
    for zone in zones:
        print(f"  {zone.zone_id}: {zone.name} - bbox: {zone.bbox}")
        print(f"    Type: {zone.zone_type}, Min time: {zone.min_interaction_time}s")
    
    # Process first 30 seconds (or entire video if shorter)
    max_frames = min(int(fps * 30), total_frames)
    frame_count = 0
    all_detections = []
    
    print(f"\\nProcessing {max_frames} frames ({max_frames/fps:.1f}s)...")
    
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
            
            # Analyze zone interactions with proper QSR zones
            zone_events = detector.analyze_zone_interactions(tracked_detections, zones)
            
            # Log detections with zone info
            for detection in tracked_detections:
                print(f"Frame {frame_count:4d} ({timestamp:6.2f}s): "
                      f"Person {detection.person_id} - conf:{detection.confidence:.2f}, "
                      f"center:({detection.center_point[0]:.0f},{detection.center_point[1]:.0f})")
        
        frame_count += 1
        
        # Progress
        if frame_count % int(fps * 5) == 0:
            print(f"Progress: {frame_count}/{max_frames} frames ({frame_count/max_frames*100:.0f}%)")
    
    cap.release()
    
    print("\\n" + "=" * 60)
    print(f"Detection Summary:")
    print(f"Total frames processed: {frame_count}")
    print(f"Person detections found: {len(all_detections)}")
    
    # Test zone interactions with proper zones
    print(f"\\nTesting zone interactions with proper QSR zones...")
    
    # Process final tracking analysis 
    print(f"\\nFinal tracking results:")
    print(f"Total tracked detections: {len(all_detections)}")
    print(f"Person trajectories: {len(detector.person_trajectories)}")
    
    for person_id, trajectory in detector.person_trajectories.items():
        duration = trajectory.last_seen - trajectory.first_seen if hasattr(trajectory, 'first_seen') else 0
        print(f"  Person {person_id}: {len(trajectory.detections)} detections, {duration:.1f}s duration")
        
        # Check zone interactions for this person
        for zone_id in trajectory.zones_visited:
            dwell_time = trajectory.get_dwell_time_in_zone(zone_id)
            if dwell_time > 0:
                print(f"    Zone {zone_id}: {dwell_time:.1f}s dwell time")
    
    # Now run the full analysis to see if transactions are generated
    print(f"\\n" + "=" * 60)
    print("Running full enhanced analysis...")
    
    try:
        transaction_events = detector.process_video_for_transactions(str(video_path), zones)
        print(f"Transaction events generated: {len(transaction_events)}")
        
        for i, event in enumerate(transaction_events):
            print(f"  Transaction {i+1}:")
            print(f"    Time: {event.get('timestamp', 'N/A'):.1f}s")
            print(f"    Zone: {event.get('zone_id', 'N/A')}")
            print(f"    Type: {event.get('zone_type', 'N/A')}")
            print(f"    Confidence: {event.get('confidence', 'N/A'):.2f}")
            
    except Exception as e:
        print(f"Error in full analysis: {e}")

if __name__ == "__main__":
    main()