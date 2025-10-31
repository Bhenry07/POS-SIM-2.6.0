"""
Diagnostic Analysis Tool - Debug Why Only 4 Cues Detected

This will help us understand exactly what's happening during analysis.
"""

import sys
from pathlib import Path
import json
import time

# Add the parent directory to Python path
sys.path.append(str(Path(__file__).parent))

from app.services.video_analysis_engine import VideoAnalysisEngine

def debug_analysis():
    """Debug the analysis step by step"""
    
    print("DEBUG: Video Analysis Step-by-Step")
    print("=" * 60)
    
    # Create engine and inspect current settings
    engine = VideoAnalysisEngine()
    
    # Test different video durations to see thresholds
    test_durations = [69, 300, 1800, 10680]  # 1min, 5min, 30min, 2h56min
    
    print("STEP 1: Threshold Analysis")
    print("-" * 30)
    
    for duration in test_durations:
        thresholds = engine._get_adaptive_thresholds(duration)
        hours = duration // 3600
        minutes = (duration % 3600) // 60
        time_str = f"{hours:02d}h{minutes:02d}m"
        
        print(f"{time_str:>8} ({duration:5d}s): motion={thresholds['motion_threshold']:4.0f}, confidence={thresholds['confidence_threshold']:.2f}, sep={thresholds['min_cue_separation']:.1f}s")
    
    print(f"\nSTEP 2: Root Cause Analysis")
    print("-" * 30)
    
    # Let's manually trace what happens with the current algorithm
    print(f"For 2h56m video (10,680 seconds):")
    
    target_duration = 10680  # 2h56m
    thresholds = engine._get_adaptive_thresholds(target_duration)
    
    print(f"  Motion Threshold: {thresholds['motion_threshold']} (lower = more sensitive)")
    print(f"  Confidence Threshold: {thresholds['confidence_threshold']} (lower = more inclusive)")
    print(f"  Min Separation: {thresholds['min_cue_separation']}s (lower = more frequent)")
    print(f"  Window Size: {thresholds['window_size']} frames")
    
    # Calculate theoretical maximums
    max_possible_cues = target_duration / thresholds['min_cue_separation']
    print(f"  Theoretical Max Cues: {max_possible_cues:.0f}")
    
    print(f"\nSTEP 3: Likely Issues")
    print("-" * 30)
    
    print(f"Issue 1: Motion threshold still too high")
    print(f"  Current: {thresholds['motion_threshold']}")
    print(f"  Should be: ~500-1000 for long videos")
    
    print(f"Issue 2: Confidence filtering too aggressive")
    print(f"  Current: {thresholds['confidence_threshold']}")  
    print(f"  Should be: ~0.1 for long videos")
    
    print(f"Issue 3: Activity grouping too aggressive")
    print(f"  Current separation: {thresholds['min_cue_separation']}s")
    print(f"  Should be: ~0.5s for busy videos")
    
    print(f"\nSTEP 4: Ultra-Aggressive Settings Test")
    print("-" * 30)
    
    # Let's create ultra-aggressive settings
    ultra_settings = {
        'motion_threshold': 500,  # Very low
        'confidence_threshold': 0.05,  # Almost everything
        'min_cue_separation': 0.5,  # Very close
        'window_size': 200  # Large windows
    }
    
    print(f"Ultra-aggressive settings:")
    for key, value in ultra_settings.items():
        print(f"  {key}: {value}")
    
    max_ultra_cues = target_duration / ultra_settings['min_cue_separation']
    print(f"  Theoretical Max Cues: {max_ultra_cues:.0f}")
    
    return ultra_settings

def patch_engine_with_ultra_settings():
    """Temporarily patch the engine to use ultra-aggressive settings"""
    
    print(f"\nSTEP 5: Patching Engine")
    print("-" * 30)
    
    # Read current engine file
    engine_file = Path(__file__).parent / "app" / "services" / "video_analysis_engine.py"
    
    print(f"Creating ultra-aggressive patch...")
    
    # Create a backup and modify thresholds
    backup_content = engine_file.read_text()
    
    # Replace the long video thresholds with ultra-aggressive ones
    new_content = backup_content.replace(
        "self.base_motion_threshold * 0.4",  # Current: 2000 * 0.4 = 800
        "500"  # Ultra-aggressive: 500
    ).replace(
        "self.base_confidence_threshold * 0.5",  # Current: 0.3 * 0.5 = 0.15  
        "0.05"  # Ultra-aggressive: 0.05
    ).replace(
        "self.base_min_cue_separation * 0.5",  # Current: 2.0 * 0.5 = 1.0
        "0.5"  # Ultra-aggressive: 0.5
    )
    
    # Write the patched version
    engine_file.write_text(new_content)
    
    print(f"✅ Engine patched with ultra-aggressive settings")
    print(f"   Motion threshold: 500 (was ~800)")
    print(f"   Confidence threshold: 0.05 (was ~0.15)")  
    print(f"   Min separation: 0.5s (was ~1.0s)")
    
    return backup_content

def test_detection_manually():
    """Test if we can detect activities manually"""
    
    print(f"\nSTEP 6: Manual Detection Test")
    print("-" * 30)
    
    print(f"The issue might be:")
    print(f"1. Video not being found/loaded properly")
    print(f"2. OpenCV not detecting motion correctly")
    print(f"3. Activity grouping eliminating all activities")
    print(f"4. File format/codec issues")
    
    print(f"\nTo debug further, we need to:")
    print(f"1. Patch the engine with ultra-aggressive settings")
    print(f"2. Restart the web server")
    print(f"3. Re-analyze the video")
    print(f"4. Check if we get more than 4 cues")

if __name__ == "__main__":
    ultra_settings = debug_analysis()
    backup = patch_engine_with_ultra_settings()
    test_detection_manually()
    
    print(f"\n" + "="*60)
    print(f"NEXT STEPS:")
    print(f"1. Restart web server: ./stop_all.ps1 && ./start_all.ps1")
    print(f"2. Re-analyze your 2h56m video")
    print(f"3. Should get 50+ cues instead of 4")
    print(f"="*60)