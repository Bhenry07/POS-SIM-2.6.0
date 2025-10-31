#!/usr/bin/env python3
"""
Batch Video Analytics Processing Script
Process multiple videos for AI detection and transaction generation

Usage:
    python batch_process_videos.py H:\\Videos\\banking\\ banking
    python batch_process_videos.py --help
"""

import glob
import requests
import time
import argparse
from pathlib import Path
from typing import List


def find_videos(directory: str, extension: str = "*.mp4") -> List[str]:
    """Find all video files in a directory"""
    search_pattern = str(Path(directory) / extension)
    videos = glob.glob(search_pattern)
    return [str(Path(v).resolve()) for v in videos]


def batch_process(
    video_paths: List[str],
    vertical_type: str = "banking",
    api_url: str = "http://localhost:8000",
    frame_skip: int = 2,
    confidence: float = 0.5,
    auto_zones: bool = True
):
    """
    Submit batch processing job via API
    
    Args:
        video_paths: List of video file paths
        vertical_type: Type of business (banking, retail, qsr)
        api_url: Base URL of POS-Sim-UI API
        frame_skip: Process every Nth frame
        confidence: Detection confidence threshold (0-1)
        auto_zones: Automatically create detection zones
    """
    print(f"\n🎬 Starting batch processing of {len(video_paths)} videos...")
    print(f"   Vertical: {vertical_type}")
    print(f"   Frame skip: {frame_skip}")
    print(f"   Confidence: {confidence}")
    print(f"   Auto zones: {auto_zones}\n")
    
    # Submit batch job
    response = requests.post(
        f"{api_url}/api/analytics/batch-process",
        json={
            "video_paths": video_paths,
            "vertical_type": vertical_type,
            "auto_create_zones": auto_zones,
            "detect_persons": True,
            "detect_objects": False,
            "frame_skip": frame_skip,
            "confidence_threshold": confidence
        }
    )
    
    if response.status_code != 200:
        print(f"❌ Error: {response.text}")
        return
    
    data = response.json()
    if not data.get("success"):
        print(f"❌ Failed: {data.get('message', 'Unknown error')}")
        return
    
    print(f"✅ Batch processing started!")
    print(f"   {data['total_videos']} videos queued for processing")
    print(f"\n⏳ Monitoring progress...\n")
    
    # Monitor progress
    while True:
        time.sleep(10)  # Check every 10 seconds
        
        # Get jobs status
        jobs_response = requests.get(f"{api_url}/api/analytics/jobs")
        if jobs_response.status_code != 200:
            print("⚠️  Could not fetch job status")
            continue
        
        jobs_data = jobs_response.json()
        if not jobs_data.get("jobs"):
            continue
        
        # Find latest job
        latest_job = jobs_data["jobs"][0]
        
        status = latest_job["status"]
        progress = latest_job["progress"]
        processed = latest_job["processed_videos"]
        total = latest_job["total_videos"]
        detections = latest_job["total_detections"]
        events = latest_job["total_events"]
        
        print(f"📊 Progress: {progress:.1f}% ({processed}/{total} videos)")
        print(f"   Detections: {detections:,} | Transactions: {events:,}")
        
        if status == "completed":
            print(f"\n🎉 Batch processing complete!")
            print(f"   Total videos: {total}")
            print(f"   Total detections: {detections:,}")
            print(f"   Total transactions: {events:,}")
            print(f"\n📁 Transaction files exported to: data/analytics_output/")
            break
        
        elif status == "failed":
            print(f"\n❌ Batch processing failed!")
            if latest_job.get("error_message"):
                print(f"   Error: {latest_job['error_message']}")
            break


def export_all_transactions(api_url: str = "http://localhost:8000"):
    """Export transaction data for all processed videos"""
    print("\n📤 Exporting transaction data...")
    
    # Get all completed videos
    response = requests.get(
        f"{api_url}/api/analytics/videos",
        params={"status": "completed"}
    )
    
    if response.status_code != 200:
        print(f"❌ Error fetching videos: {response.text}")
        return
    
    data = response.json()
    videos = data.get("videos", [])
    
    if not videos:
        print("⚠️  No completed videos found")
        return
    
    print(f"   Found {len(videos)} completed videos")
    
    exported = 0
    for video in videos:
        video_id = video["id"]
        
        # Export transactions
        export_response = requests.post(
            f"{api_url}/api/analytics/videos/{video_id}/export"
        )
        
        if export_response.status_code == 200:
            export_data = export_response.json()
            if export_data.get("success"):
                exported += 1
                print(f"   ✅ Exported: {video['filename']}")
    
    print(f"\n✅ Exported {exported}/{len(videos)} videos")
    print(f"   Output directory: data/analytics_output/")


def main():
    parser = argparse.ArgumentParser(
        description="Batch process videos for AI analytics",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process all videos in a directory
  python batch_process_videos.py H:\\Videos\\banking\\ banking
  
  # Custom settings
  python batch_process_videos.py H:\\Videos\\retail\\ retail --frame-skip 3 --confidence 0.6
  
  # Export only (skip processing)
  python batch_process_videos.py --export-only
        """
    )
    
    parser.add_argument(
        "directory",
        nargs="?",
        help="Directory containing video files"
    )
    
    parser.add_argument(
        "vertical",
        nargs="?",
        choices=["banking", "retail", "qsr"],
        default="banking",
        help="Vertical type (default: banking)"
    )
    
    parser.add_argument(
        "--frame-skip",
        type=int,
        default=2,
        help="Process every Nth frame (default: 2)"
    )
    
    parser.add_argument(
        "--confidence",
        type=float,
        default=0.5,
        help="Detection confidence threshold 0-1 (default: 0.5)"
    )
    
    parser.add_argument(
        "--no-auto-zones",
        action="store_true",
        help="Disable automatic zone creation"
    )
    
    parser.add_argument(
        "--api-url",
        default="http://localhost:8000",
        help="POS-Sim-UI API URL (default: http://localhost:8000)"
    )
    
    parser.add_argument(
        "--export-only",
        action="store_true",
        help="Only export transactions (skip processing)"
    )
    
    parser.add_argument(
        "--extension",
        default="*.mp4",
        help="Video file extension (default: *.mp4)"
    )
    
    args = parser.parse_args()
    
    # Export only mode
    if args.export_only:
        export_all_transactions(args.api_url)
        return
    
    # Validate arguments
    if not args.directory:
        parser.print_help()
        return
    
    # Check directory exists
    if not Path(args.directory).exists():
        print(f"❌ Error: Directory not found: {args.directory}")
        return
    
    # Find videos
    print(f"\n🔍 Searching for videos in: {args.directory}")
    video_paths = find_videos(args.directory, args.extension)
    
    if not video_paths:
        print(f"❌ No videos found in {args.directory}")
        return
    
    print(f"   Found {len(video_paths)} video(s)")
    for i, path in enumerate(video_paths[:5], 1):
        print(f"   {i}. {Path(path).name}")
    if len(video_paths) > 5:
        print(f"   ... and {len(video_paths) - 5} more")
    
    # Confirm
    print(f"\n⚠️  About to process {len(video_paths)} videos")
    response = input("Continue? (y/n): ")
    if response.lower() not in ['y', 'yes']:
        print("Cancelled")
        return
    
    # Process videos
    batch_process(
        video_paths=video_paths,
        vertical_type=args.vertical,
        api_url=args.api_url,
        frame_skip=args.frame_skip,
        confidence=args.confidence,
        auto_zones=not args.no_auto_zones
    )


if __name__ == "__main__":
    main()
