"""
Auto-Detection System Usage Demo

This script demonstrates the complete workflow of the video auto-detection system.
"""

import sys
from pathlib import Path
import json

# Add the parent directory to Python path
sys.path.append(str(Path(__file__).parent))

from app.services.video_analysis_engine import video_analysis_engine
from app.services.video_sync_manager import video_sync_manager

def demo_auto_detection():
    """Demonstrate the complete auto-detection workflow"""
    
    print("🎬 Auto-Detection System Usage Demo")
    print("=" * 50)
    
    # Step 1: Find available videos
    videos_dir = Path(__file__).parent / "videos"
    video_files = list(videos_dir.glob("*.mp4"))
    
    if not video_files:
        print("❌ No video files found in videos directory")
        return
    
    # Use the first video as example
    demo_video = video_files[0]
    print(f"📹 Demo Video: {demo_video.name}")
    print(f"   Path: {demo_video}")
    
    print(f"\n🔍 Step 1: Auto-Analysis")
    print("-" * 30)
    
    # Step 2: Analyze the video automatically
    print(f"Analyzing video (limited to 60 seconds for demo)...")
    
    try:
        metadata = video_analysis_engine.analyze_video(
            str(demo_video), 
            max_duration=60.0  # Analyze first 60 seconds
        )
        
        print(f"✅ Analysis Complete!")
        print(f"   Duration: {metadata.duration:.1f} seconds")
        print(f"   FPS: {metadata.fps:.1f}")
        print(f"   Detected Cues: {len(metadata.transaction_cues)}")
        print(f"   Sync Mode: {metadata.sync_mode}")
        
        # Step 3: Show detected cues
        print(f"\n🎯 Step 2: Generated Transaction Cues")
        print("-" * 30)
        
        if metadata.transaction_cues:
            for i, cue in enumerate(metadata.transaction_cues, 1):
                print(f"Cue {i}:")
                print(f"   ⏰ Timestamp: {cue.timestamp:.1f}s")
                print(f"   💰 Type: {cue.transaction_type}")
                print(f"   💳 Payment: {cue.payment_method}")
                print(f"   📝 Description: {cue.description}")
                print()
        else:
            print("No transaction cues detected in this video segment")
        
        # Step 4: Save metadata
        print(f"💾 Step 3: Save Auto-Generated Metadata")
        print("-" * 30)
        
        success = video_sync_manager.save_video_metadata(
            demo_video.name,
            metadata,
            "retail"  # Save to retail vertical
        )
        
        if success:
            print(f"✅ Metadata saved successfully!")
            
            # Show where it was saved
            metadata_path = Path(__file__).parent / "data" / "verticals" / "retail" / "video_metadata" / f"{demo_video.name.replace('.mp4', '.json')}"
            print(f"   Saved to: {metadata_path}")
            
            # Step 5: Show how to use with sync system
            print(f"\n🎮 Step 4: Using with Video Sync")
            print("-" * 30)
            
            print("Now you can use this video with synchronized feeds:")
            print()
            print("API Usage:")
            print(f"   POST /api/verticals/retail/feeds/start")
            print(f"   {{")
            print(f"     \"sync_mode\": \"auto\",")
            print(f"     \"video_file\": \"{demo_video.name}\"")
            print(f"   }}")
            print()
            print("Dashboard Usage:")
            print(f"   1. Go to Retail vertical dashboard")
            print(f"   2. Click 'Start All' (auto-detects sync capability)")
            print(f"   3. Transactions will fire at detected timestamps!")
            print()
            
            # Step 6: Show metadata content
            print(f"📄 Step 5: Generated Metadata Content")
            print("-" * 30)
            
            metadata_dict = metadata.to_dict()
            print(json.dumps(metadata_dict, indent=2))
            
        else:
            print(f"❌ Failed to save metadata")
        
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        return
    
    print(f"\n🎉 Demo Complete!")
    print("=" * 50)

def show_usage_options():
    """Show different ways to use the auto-detection system"""
    
    print(f"\n📚 How to Use Auto-Detection System")
    print("=" * 50)
    
    print("""
🎯 METHOD 1: Automatic (Recommended)
────────────────────────────────────
1. Place video files in videos/ directory
2. Start any vertical feed with sync_mode="auto"
3. System automatically detects if metadata exists
4. If no metadata → auto-analyzes → generates cues → synchronized playback
5. If metadata exists → uses existing cues

Example Dashboard Usage:
  • Click "Start All" on any vertical
  • System handles everything automatically

Example API Usage:
  POST /api/verticals/retail/feeds/start
  {
    "sync_mode": "auto"
  }

🔧 METHOD 2: Manual Analysis
────────────────────────────
1. Use video analysis API endpoints:

   # Analyze single video
   POST /api/video-analysis/analyze
   {
     "video_file": "my_video.mp4",
     "vertical_type": "retail",
     "auto_save": true
   }

   # Batch analyze multiple videos
   POST /api/video-analysis/batch-analyze
   {
     "video_files": ["video1.mp4", "video2.mp4"],
     "vertical_type": "qsr"
   }

2. Review/edit cues in web interface:
   • Open app/templates/video_cue_review.html
   • Load video and auto-generated cues
   • Edit timestamps, types, descriptions
   • Export refined metadata

🎬 METHOD 3: Programmatic
─────────────────────────
from app.services.video_analysis_engine import video_analysis_engine

# Analyze video
metadata = video_analysis_engine.analyze_video("my_video.mp4")

# Use generated cues
for cue in metadata.transaction_cues:
    print(f"Transaction at {cue.timestamp}s: {cue.transaction_type}")

🔄 METHOD 4: Background Processing
──────────────────────────────────
   # Start background analysis
   POST /api/video-analysis/analyze-async
   
   # Check progress
   GET /api/video-analysis/progress/my_video.mp4
   
   # Get results when complete
   GET /api/video-analysis/progress/my_video.mp4

📊 OPTIMAL VIDEO FORMATS
─────────────────────────
✅ MP4, AVI, MOV (best compatibility)
✅ 720p+ resolution (better detection)
✅ 30+ seconds duration (more cues)
✅ Good lighting and contrast
✅ Clear motion and activity
✅ People interacting with terminals/checkout

🎯 DETECTION STRENGTHS
──────────────────────
✅ Motion patterns (people moving, scanning items)
✅ Scene changes (camera cuts, lighting changes)
✅ Activity peaks (busy transaction moments)
✅ Temporal analysis (realistic transaction spacing)
    """)

def show_integration_examples():
    """Show how the auto-detection integrates with existing system"""
    
    print(f"\n🔗 Integration with Existing System")
    print("=" * 50)
    
    print("""
The auto-detection system seamlessly integrates with your existing POS-Sim infrastructure:

🎥 VIDEO SYNC INTEGRATION
─────────────────────────
Before Auto-Detection:
  1. Create metadata files manually ❌
  2. Define transaction cues by hand ❌  
  3. Test and refine timing ❌

After Auto-Detection:
  1. Drop video in videos/ folder ✅
  2. System auto-analyzes ✅
  3. Perfect sync automatically ✅

🎮 DASHBOARD INTEGRATION  
────────────────────────
Your existing Start/Stop buttons now support:
  • Auto-detection mode (default)
  • Falls back to random if no video
  • Works with existing video metadata
  • No UI changes needed!

🔌 API INTEGRATION
──────────────────
All existing API endpoints enhanced:
  • /api/verticals/{type}/feeds/start accepts sync_mode
  • Auto-detection triggers if sync_mode="auto"
  • Backward compatible with existing calls

📁 FILE SYSTEM INTEGRATION
───────────────────────────
Auto-generated metadata saves to:
  data/verticals/{vertical}/video_metadata/{video_name}.json

Same location as manual metadata, same format!

🔄 WORKFLOW INTEGRATION
───────────────────────
1. Traditional workflow still works (manual metadata)
2. Auto-detection workflow runs in parallel
3. Review interface bridges both approaches
4. No disruption to existing setups
    """)

if __name__ == "__main__":
    demo_auto_detection()
    show_usage_options()
    show_integration_examples()