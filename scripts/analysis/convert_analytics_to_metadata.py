#!/usr/bin/env python3
"""
Convert Video Analytics Detection JSON to POS Simulator Metadata Format

This script bridges the Video Analytics System with the POS Simulator by converting
person detection data into transaction cue metadata.

Usage:
    python convert_analytics_to_metadata.py <input_json> <video_filename> [vertical_type] [options]

Example:
    python convert_analytics_to_metadata.py analytics.json bank_lobby.mp4 banking --min-separation 10

Author: Integration Script
Date: 2025-01-13
"""

import json
import sys
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime


class AnalyticsToMetadataConverter:
    """Converts Video Analytics detection data to POS Simulator metadata format"""
    
    # Default configuration per vertical type
    VERTICAL_DEFAULTS = {
        "banking": {
            "transaction_type": "withdrawal",
            "min_separation": 10.0,  # Slower transactions
            "min_people": 1,
            "payment_method": "Cash",
            "description": "Banking transaction"
        },
        "retail": {
            "transaction_type": "purchase",
            "min_separation": 5.0,  # Medium speed
            "min_people": 1,
            "payment_method": "Credit",
            "description": "Retail purchase"
        },
        "qsr": {
            "transaction_type": "purchase",
            "min_separation": 3.0,  # Fast service
            "min_people": 1,
            "payment_method": "Cash",
            "description": "QSR order"
        }
    }
    
    def __init__(self, vertical_type: str = "retail"):
        """Initialize converter with vertical-specific defaults"""
        self.vertical_type = vertical_type.lower()
        self.defaults = self.VERTICAL_DEFAULTS.get(
            self.vertical_type,
            self.VERTICAL_DEFAULTS["retail"]
        )
    
    def convert(
        self,
        analytics_json: Dict[str, Any],
        video_file: str,
        min_separation: Optional[float] = None,
        min_people: Optional[int] = None,
        transaction_type: Optional[str] = None,
        payment_method: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Convert analytics JSON to POS metadata format
        
        Args:
            analytics_json: Video analytics detection data
            video_file: Name of video file
            min_separation: Minimum seconds between transactions (overrides default)
            min_people: Minimum people count to trigger transaction (overrides default)
            transaction_type: Type of transaction (overrides default)
            payment_method: Payment method (overrides default)
            
        Returns:
            POS Simulator metadata dictionary
        """
        # Use defaults if not specified
        min_separation = min_separation or self.defaults["min_separation"]
        min_people = min_people or self.defaults["min_people"]
        transaction_type = transaction_type or self.defaults["transaction_type"]
        payment_method = payment_method or self.defaults["payment_method"]
        
        # Extract detection data
        detections = analytics_json.get("detections", [])
        duration = analytics_json.get("videoDuration", 0)
        settings = analytics_json.get("detectionSettings", {})
        
        # Generate transaction cues
        transaction_cues = self._generate_cues(
            detections,
            min_separation,
            min_people,
            transaction_type,
            payment_method
        )
        
        # Create metadata structure
        metadata = {
            "video_file": video_file,
            "duration": duration,
            "fps": 30.0,
            "sync_mode": "cues",
            "transaction_cues": transaction_cues,
            "random_interval": 30.0,
            "description": self._generate_description(
                len(transaction_cues),
                analytics_json,
                settings
            ),
            "generation_info": {
                "generated_at": datetime.now().isoformat(),
                "source": "video-analytics-system",
                "vertical_type": self.vertical_type,
                "conversion_settings": {
                    "min_separation": min_separation,
                    "min_people": min_people,
                    "transaction_type": transaction_type,
                    "payment_method": payment_method
                }
            }
        }
        
        return metadata
    
    def _generate_cues(
        self,
        detections: List[Dict],
        min_separation: float,
        min_people: int,
        transaction_type: str,
        payment_method: str
    ) -> List[Dict]:
        """Generate transaction cues from detections"""
        cues = []
        last_timestamp = -min_separation  # Allow first detection immediately
        
        for detection in detections:
            timestamp = detection.get("timestamp", 0)
            predictions = detection.get("predictions", [])
            
            # Count people in this frame
            people_count = sum(
                1 for p in predictions 
                if p.get("class") == "person"
            )
            
            # Check if we should create a cue
            if (people_count >= min_people and 
                (timestamp - last_timestamp) >= min_separation):
                
                # Calculate average confidence for people detected
                people_predictions = [
                    p for p in predictions 
                    if p.get("class") == "person"
                ]
                avg_confidence = (
                    sum(p.get("score", 0) for p in people_predictions) / len(people_predictions)
                    if people_predictions else 0
                )
                
                # Create transaction cue
                cue = {
                    "timestamp": round(timestamp, 2),
                    "transaction_type": transaction_type,
                    "terminal_id": None,  # Random terminal selection
                    "items": None,  # Random items for transaction
                    "payment_method": payment_method,
                    "amount_range": None,  # Use default ranges
                    "description": f"{people_count} person(s) detected (confidence: {avg_confidence:.2f})"
                }
                
                cues.append(cue)
                last_timestamp = timestamp
        
        return cues
    
    def _generate_description(
        self,
        cue_count: int,
        analytics_json: Dict,
        settings: Dict
    ) -> str:
        """Generate human-readable description"""
        stats = analytics_json.get("statistics", {})
        total_frames = analytics_json.get("totalFrames", 0)
        duration = analytics_json.get("videoDuration", 0)
        
        desc_parts = [
            f"Auto-generated from video analytics",
            f"{cue_count} transaction cues",
            f"Video: {duration:.1f}s ({total_frames} frames)",
            f"Detection: confidence≥{settings.get('confidenceThreshold', 0.5):.0%}"
        ]
        
        if stats:
            total_people = stats.get("totalPeople", 0)
            desc_parts.append(f"{total_people} total person detections")
        
        return " | ".join(desc_parts)


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="Convert Video Analytics detection JSON to POS Simulator metadata",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic conversion for retail video
  python convert_analytics_to_metadata.py analytics.json store_checkout.mp4 retail
  
  # Banking with custom separation
  python convert_analytics_to_metadata.py analytics.json atm_lobby.mp4 banking --min-separation 15
  
  # QSR with specific transaction type
  python convert_analytics_to_metadata.py analytics.json drive_thru.mp4 qsr --transaction-type purchase
  
  # Custom output location
  python convert_analytics_to_metadata.py analytics.json video.mp4 retail --output custom_metadata.json
        """
    )
    
    # Required arguments
    parser.add_argument(
        "input_json",
        type=Path,
        help="Input JSON file from Video Analytics System"
    )
    parser.add_argument(
        "video_filename",
        type=str,
        help="Name of video file (e.g., bank_lobby.mp4)"
    )
    
    # Optional arguments
    parser.add_argument(
        "vertical_type",
        nargs="?",
        default="retail",
        choices=["banking", "retail", "qsr"],
        help="Vertical type (default: retail)"
    )
    parser.add_argument(
        "--min-separation",
        type=float,
        help="Minimum seconds between transactions (overrides vertical default)"
    )
    parser.add_argument(
        "--min-people",
        type=int,
        help="Minimum people count to trigger transaction (default: 1)"
    )
    parser.add_argument(
        "--transaction-type",
        type=str,
        help="Transaction type (e.g., purchase, withdrawal)"
    )
    parser.add_argument(
        "--payment-method",
        type=str,
        help="Payment method (e.g., Cash, Credit, Debit)"
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output file path (default: <input>.metadata.json)"
    )
    
    return parser.parse_args()


def main():
    """Main conversion workflow"""
    args = parse_arguments()
    
    # Validate input file
    if not args.input_json.exists():
        print(f"❌ Error: Input file not found: {args.input_json}")
        sys.exit(1)
    
    # Load analytics JSON
    try:
        with open(args.input_json, 'r', encoding='utf-8') as f:
            analytics_data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON in {args.input_json}: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        sys.exit(1)
    
    # Create converter
    converter = AnalyticsToMetadataConverter(args.vertical_type)
    
    # Convert to metadata
    print(f"\n🔄 Converting analytics data to POS metadata...")
    print(f"   Vertical: {args.vertical_type.upper()}")
    print(f"   Video: {args.video_filename}")
    
    metadata = converter.convert(
        analytics_data,
        args.video_filename,
        min_separation=args.min_separation,
        min_people=args.min_people,
        transaction_type=args.transaction_type,
        payment_method=args.payment_method
    )
    
    # Determine output file
    if args.output:
        output_file = args.output
    else:
        output_file = args.input_json.with_suffix('.metadata.json')
    
    # Write metadata file
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
    except Exception as e:
        print(f"❌ Error writing output file: {e}")
        sys.exit(1)
    
    # Print success summary
    print(f"\n✅ Conversion successful!")
    print(f"\n📊 Summary:")
    print(f"   Transaction cues generated: {len(metadata['transaction_cues'])}")
    print(f"   Video duration: {metadata['duration']:.1f} seconds")
    print(f"   Sync mode: {metadata['sync_mode']}")
    print(f"   Output file: {output_file}")
    
    # Print first few cues as preview
    if metadata['transaction_cues']:
        print(f"\n📋 First 3 transaction cues:")
        for i, cue in enumerate(metadata['transaction_cues'][:3], 1):
            print(f"   {i}. t={cue['timestamp']}s - {cue['description']}")
    
    # Calculate metadata filename for POS app
    video_stem = Path(args.video_filename).stem
    metadata_filename = f"{video_stem}.json"
    
    # Print next steps
    print(f"\n📝 Next steps:")
    print(f"\n1. Copy metadata file to POS Simulator:")
    print(f"   copy \"{output_file}\" \"data\\verticals\\{args.vertical_type}\\video_metadata\\{metadata_filename}\"")
    
    print(f"\n2. Ensure video file is in POS Simulator videos directory:")
    print(f"   copy \"{args.video_filename}\" \"videos\\{args.video_filename}\"")
    
    print(f"\n3. Configure terminal in POS Simulator:")
    print(f"   - Navigate to: Verticals → {args.vertical_type.title()}")
    print(f"   - Create/Edit Terminal")
    print(f"   - Set Video File: {args.video_filename}")
    print(f"   - Set Video Sync Mode: cues")
    print(f"   - Save configuration")
    
    print(f"\n4. Test the integration:")
    print(f"   - Start RTSP stream for the terminal")
    print(f"   - Verify transactions fire when people appear in video")
    
    print(f"\n✨ Integration complete! Your transactions will now sync with video activity.")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
