"""
Enhanced Video Analysis CLI Tool
Command line interface for processing your 150GB of video files with enhanced AI detection
"""

import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import List, Dict, Optional
import logging

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from app.services.analytics.enhanced_video_analysis_integration import enhanced_video_analysis
from app.utils.logger import get_logger

# Initialize logger with file logging enabled
log = get_logger("enhanced_analysis_cli", log_to_file=True)

def setup_logging(level: str = "INFO"):
    """Setup logging configuration - now uses centralized logger"""
    # Set logging level
    logging.getLogger().setLevel(getattr(logging, level.upper()))
    log.setLevel(getattr(logging, level.upper()))

def load_zone_config(config_file: str) -> Optional[List[Dict]]:
    """Load custom zone configuration from JSON file"""
    try:
        with open(config_file, 'r') as f:
            zones = json.load(f)
        log.info(f"Loaded {len(zones)} custom zones from {config_file}")
        return zones
    except Exception as e:
        log.error(f"Failed to load zone config {config_file}: {e}")
        return None

def create_sample_zone_config(output_file: str, vertical_type: str):
    """Create a sample zone configuration file"""
    
    sample_zones = []
    
    if vertical_type == "banking":
        sample_zones = [
            {
                "zone_id": "atm_main",
                "name": "Main ATM Terminal",
                "bbox": [0.6, 0.3, 0.9, 0.8],
                "zone_type": "atm",
                "vertical_type": "banking",
                "min_interaction_time": 15.0,
                "max_interaction_time": 120.0,
                "confidence_threshold": 0.8
            },
            {
                "zone_id": "teller_window_1",
                "name": "Teller Window 1",
                "bbox": [0.1, 0.2, 0.4, 0.7],
                "zone_type": "teller",
                "vertical_type": "banking",
                "min_interaction_time": 20.0,
                "max_interaction_time": 180.0,
                "confidence_threshold": 0.8
            }
        ]
    
    elif vertical_type == "qsr":
        sample_zones = [
            {
                "zone_id": "order_counter",
                "name": "Order Counter",
                "bbox": [0.3, 0.4, 0.7, 0.8],
                "zone_type": "counter",
                "vertical_type": "qsr",
                "min_interaction_time": 10.0,
                "max_interaction_time": 90.0,
                "confidence_threshold": 0.7
            },
            {
                "zone_id": "drive_thru",
                "name": "Drive-Through Window",
                "bbox": [0.7, 0.2, 1.0, 0.6],
                "zone_type": "drive_thru",
                "vertical_type": "qsr",
                "min_interaction_time": 8.0,
                "max_interaction_time": 60.0,
                "confidence_threshold": 0.7
            }
        ]
    
    elif vertical_type == "retail":
        sample_zones = [
            {
                "zone_id": "checkout_1",
                "name": "Checkout Counter 1",
                "bbox": [0.2, 0.5, 0.5, 0.9],
                "zone_type": "pos",
                "vertical_type": "retail",
                "min_interaction_time": 12.0,
                "max_interaction_time": 120.0,
                "confidence_threshold": 0.7
            },
            {
                "zone_id": "self_checkout_1",
                "name": "Self-Checkout 1",
                "bbox": [0.5, 0.5, 0.8, 0.9],
                "zone_type": "self_checkout",
                "vertical_type": "retail",
                "min_interaction_time": 8.0,
                "max_interaction_time": 180.0,
                "confidence_threshold": 0.6
            }
        ]
    
    try:
        with open(output_file, 'w') as f:
            json.dump(sample_zones, f, indent=2)
        print(f"Sample zone configuration created: {output_file}")
        return True
    except Exception as e:
        print(f"Failed to create sample config: {e}")
        return False

async def analyze_single_video(
    video_path: str,
    vertical_type: str,
    zones_config: Optional[str] = None,
    max_duration: Optional[float] = None
) -> bool:
    """Analyze a single video file"""
    
    log.info(f"Analyzing single video: {video_path}")
    
    # Load custom zones if provided
    custom_zones = None
    if zones_config:
        custom_zones = load_zone_config(zones_config)
        if custom_zones is None:
            return False
    
    # Analyze video
    success = await enhanced_video_analysis.analyze_and_save_enhanced_metadata(
        video_path=video_path,
        vertical_type=vertical_type,
        custom_zones=custom_zones,
        max_duration=max_duration
    )
    
    if success:
        log.info(f"✓ Successfully analyzed {video_path}")
    else:
        log.error(f"✗ Failed to analyze {video_path}")
    
    return success

def analyze_directory(
    directory_path: str,
    vertical_type: str,
    zones_config: Optional[str] = None,
    max_duration: Optional[float] = None
) -> Dict[str, bool]:
    """Analyze all videos in a directory"""
    
    log.info(f"Analyzing directory: {directory_path}")
    
    # Load custom zones if provided
    custom_zones = None
    if zones_config:
        custom_zones = load_zone_config(zones_config)
        if custom_zones is None:
            return {}
    
    # Batch analyze
    results = enhanced_video_analysis.batch_analyze_videos(
        video_directory=directory_path,
        vertical_type=vertical_type,
        max_duration=max_duration
    )
    
    return results

def print_results_summary(results: Dict[str, bool]):
    """Print summary of analysis results"""
    
    total = len(results)
    successful = sum(results.values())
    failed = total - successful
    
    print(f"\\n=== ANALYSIS SUMMARY ===")
    print(f"Total videos: {total}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Success rate: {successful/total*100:.1f}%" if total > 0 else "N/A")
    
    if failed > 0:
        print(f"\\nFailed videos:")
        for video, success in results.items():
            if not success:
                print(f"  ✗ {video}")

def main():
    """Main CLI function"""
    
    parser = argparse.ArgumentParser(
        description="Enhanced Video Analysis for Transaction Detection",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze single video
  python enhanced_analysis_cli.py single video.mp4 banking
  
  # Analyze directory of videos
  python enhanced_analysis_cli.py batch /path/to/videos banking
  
  # Use custom zones configuration
  python enhanced_analysis_cli.py batch /path/to/videos banking --zones zones.json
  
  # Limit analysis to first 5 minutes per video
  python enhanced_analysis_cli.py batch /path/to/videos banking --max-duration 300
  
  # Create sample zone configuration
  python enhanced_analysis_cli.py create-zones banking zones_sample.json
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Single video analysis
    single_parser = subparsers.add_parser('single', help='Analyze single video')
    single_parser.add_argument('video_path', help='Path to video file')
    single_parser.add_argument('vertical_type', choices=['banking', 'qsr', 'retail'], 
                              help='Business vertical type')
    single_parser.add_argument('--zones', help='Custom zones config JSON file')
    single_parser.add_argument('--max-duration', type=float, 
                              help='Maximum duration to analyze (seconds)')
    
    # Batch directory analysis
    batch_parser = subparsers.add_parser('batch', help='Analyze directory of videos')
    batch_parser.add_argument('directory_path', help='Directory containing video files')
    batch_parser.add_argument('vertical_type', choices=['banking', 'qsr', 'retail'],
                             help='Business vertical type')
    batch_parser.add_argument('--zones', help='Custom zones config JSON file')
    batch_parser.add_argument('--max-duration', type=float,
                             help='Maximum duration to analyze per video (seconds)')
    
    # Create sample zone configuration
    zones_parser = subparsers.add_parser('create-zones', help='Create sample zone configuration')
    zones_parser.add_argument('vertical_type', choices=['banking', 'qsr', 'retail'],
                             help='Business vertical type')
    zones_parser.add_argument('output_file', help='Output JSON file for zone configuration')
    
    # Global options
    parser.add_argument('--log-level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       default='INFO', help='Logging level')
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level)
    
    # Handle commands
    if args.command == 'single':
        success = asyncio.run(analyze_single_video(
            video_path=args.video_path,
            vertical_type=args.vertical_type,
            zones_config=args.zones,
            max_duration=args.max_duration
        ))
        sys.exit(0 if success else 1)
    
    elif args.command == 'batch':
        results = analyze_directory(
            directory_path=args.directory_path,
            vertical_type=args.vertical_type,
            zones_config=args.zones,
            max_duration=args.max_duration
        )
        print_results_summary(results)
        
        # Exit with error code if any videos failed
        success_rate = sum(results.values()) / len(results) if results else 0
        sys.exit(0 if success_rate == 1.0 else 1)
    
    elif args.command == 'create-zones':
        success = create_sample_zone_config(args.output_file, args.vertical_type)
        sys.exit(0 if success else 1)
    
    else:
        parser.print_help()
        sys.exit(1)

if __name__ == "__main__":
    main()