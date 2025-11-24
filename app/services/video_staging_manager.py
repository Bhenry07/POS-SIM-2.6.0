"""
Video Staging Manager

Manages the video staging workflow:
1. Upload videos to staging/raw
2. Analyze and move to staging/analyzed
3. Assign to verticals (move to vertical folder)
4. Archive old/rejected videos
"""

from pathlib import Path
import shutil
import json
from typing import List, Dict, Optional
from datetime import datetime
from app.utils.enhanced_logger import get_enhanced_logger

logger = get_enhanced_logger("video_staging")


class VideoStagingManager:
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent.parent / "data"
        self.staging_dir = self.base_dir / "video_staging"
        self.raw_dir = self.staging_dir / "raw"
        self.analyzed_dir = self.staging_dir / "analyzed"
        self.archived_dir = self.staging_dir / "archived"
        self.verticals_dir = self.base_dir / "verticals"
        
        # Ensure directories exist
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.analyzed_dir.mkdir(parents=True, exist_ok=True)
        self.archived_dir.mkdir(parents=True, exist_ok=True)
    
    def save_uploaded_video(self, filename: str, content: bytes) -> Path:
        """
        Save uploaded video to staging/raw
        
        Args:
            filename: Name of the video file
            content: Video file content
            
        Returns:
            Path to saved file
        """
        file_path = self.raw_dir / filename
        
        with open(file_path, 'wb') as f:
            f.write(content)
        
        logger.info(f"Saved video to staging: {filename}")
        return file_path
    
    def move_to_analyzed(self, filename: str, metadata: dict) -> Path:
        """
        Move video from raw to analyzed after AI processing
        
        Args:
            filename: Name of the video file
            metadata: Generated metadata from analysis
            
        Returns:
            Path to analyzed file
        """
        source = self.raw_dir / filename
        dest = self.analyzed_dir / filename
        metadata_dest = self.analyzed_dir / f"{Path(filename).stem}_metadata.json"
        
        if not source.exists():
            raise FileNotFoundError(f"Video not found in raw: {filename}")
        
        # Move video file
        shutil.move(str(source), str(dest))
        
        # Save metadata
        with open(metadata_dest, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Moved to analyzed: {filename}")
        return dest
    
    def list_staged_videos(self) -> List[Dict]:
        """
        List all videos in staging/analyzed with metadata
        
        Returns:
            List of video info dictionaries
        """
        videos = []
        
        for video_file in self.analyzed_dir.glob("*.mp4"):
            metadata_file = self.analyzed_dir / f"{video_file.stem}_metadata.json"
            
            video_info = {
                "video_file": video_file.name,  # Changed from "filename" to "video_file"
                "filename": video_file.name,  # Keep for backwards compatibility
                "file_size": video_file.stat().st_size,
                "analyzed_at": datetime.fromtimestamp(video_file.stat().st_mtime).isoformat(),
                "has_metadata": metadata_file.exists(),
                "vertical": None,  # Not assigned yet
                "location": "staging"
            }
            
            # Load metadata if exists
            if metadata_file.exists():
                try:
                    with open(metadata_file, 'r') as f:
                        metadata = json.load(f)
                    
                    video_info.update({
                        "duration": metadata.get("duration", 0),
                        "duration_seconds": metadata.get("duration", 0),
                        "cues_detected": len(metadata.get("transaction_cues", [])),
                        "sync_mode": metadata.get("sync_mode", "unknown"),
                        "quality_score": self._calculate_quality_score(metadata)
                    })
                except Exception as e:
                    logger.error(f"Error reading metadata for {video_file.name}: {e}")
                    video_info["metadata_error"] = str(e)
            
            videos.append(video_info)
        
        # Sort by analyzed date (newest first)
        videos.sort(key=lambda x: x['analyzed_at'], reverse=True)
        
        return videos
    
    def get_video_metadata(self, filename: str) -> Optional[Dict]:
        """
        Get metadata for a staged video
        
        Args:
            filename: Name of the video file
            
        Returns:
            Metadata dictionary or None
        """
        metadata_file = self.analyzed_dir / f"{Path(filename).stem}_metadata.json"
        
        if not metadata_file.exists():
            return None
        
        try:
            with open(metadata_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading metadata for {filename}: {e}")
            return None
    
    def assign_to_vertical(self, filename: str, vertical_name: str) -> Dict:
        """
        Assign video to a vertical (move from staging to vertical folder)
        
        Args:
            filename: Name of the video file
            vertical_name: Target vertical name
            
        Returns:
            Result dictionary with success status and paths
        """
        source_video = self.analyzed_dir / filename
        source_metadata = self.analyzed_dir / f"{Path(filename).stem}_metadata.json"
        
        if not source_video.exists():
            raise FileNotFoundError(f"Video not found in analyzed: {filename}")
        
        # Target vertical directory
        vertical_dir = self.verticals_dir / vertical_name / "videos"
        vertical_dir.mkdir(parents=True, exist_ok=True)
        
        dest_video = vertical_dir / filename
        dest_metadata = vertical_dir / f"{Path(filename).stem}_metadata.json"
        
        # Check if file already exists in vertical
        if dest_video.exists():
            raise FileExistsError(f"Video already exists in {vertical_name}: {filename}")
        
        # Move video and metadata
        shutil.move(str(source_video), str(dest_video))
        
        if source_metadata.exists():
            shutil.move(str(source_metadata), str(dest_metadata))
        
        logger.info(f"Assigned {filename} to vertical: {vertical_name}")
        
        return {
            "success": True,
            "video_path": str(dest_video),
            "metadata_path": str(dest_metadata) if dest_metadata.exists() else None,
            "vertical": vertical_name
        }
    
    def archive_video(self, filename: str) -> Path:
        """
        Archive a video from staging/analyzed
        
        Args:
            filename: Name of the video file
            
        Returns:
            Path to archived file
        """
        source_video = self.analyzed_dir / filename
        source_metadata = self.analyzed_dir / f"{Path(filename).stem}_metadata.json"
        
        if not source_video.exists():
            raise FileNotFoundError(f"Video not found in analyzed: {filename}")
        
        dest_video = self.archived_dir / filename
        dest_metadata = self.archived_dir / f"{Path(filename).stem}_metadata.json"
        
        # Move video and metadata
        shutil.move(str(source_video), str(dest_video))
        
        if source_metadata.exists():
            shutil.move(str(source_metadata), str(dest_metadata))
        
        logger.info(f"Archived video: {filename}")
        return dest_video
    
    def delete_video(self, filename: str, from_dir: str = "analyzed") -> bool:
        """
        Permanently delete a video and its metadata
        
        Args:
            filename: Name of the video file
            from_dir: Directory to delete from (analyzed, archived)
            
        Returns:
            True if deleted successfully
        """
        if from_dir == "analyzed":
            base_dir = self.analyzed_dir
        elif from_dir == "archived":
            base_dir = self.archived_dir
        else:
            raise ValueError(f"Invalid directory: {from_dir}")
        
        video_path = base_dir / filename
        metadata_path = base_dir / f"{Path(filename).stem}_metadata.json"
        
        deleted = False
        
        if video_path.exists():
            video_path.unlink()
            deleted = True
        
        if metadata_path.exists():
            metadata_path.unlink()
        
        if deleted:
            logger.info(f"Deleted video: {filename}")
        
        return deleted
    
    def list_available_verticals(self) -> List[str]:
        """
        List all available verticals
        
        Returns:
            List of vertical names
        """
        verticals = []
        
        if self.verticals_dir.exists():
            for item in self.verticals_dir.iterdir():
                if item.is_dir() and not item.name.startswith('.'):
                    verticals.append(item.name)
        
        return sorted(verticals)
    
    def list_videos_from_verticals(self) -> List[Dict]:
        """
        List all videos from vertical folders with metadata
        
        Returns:
            List of video info dictionaries with vertical assignment
        """
        videos = []
        
        if not self.verticals_dir.exists():
            return videos
        
        for vertical_dir in self.verticals_dir.iterdir():
            if not vertical_dir.is_dir() or vertical_dir.name.startswith('.'):
                continue
                
            vertical_name = vertical_dir.name
            videos_dir = vertical_dir / "videos"
            
            if not videos_dir.exists():
                continue
            
            for video_file in videos_dir.glob("*.mp4"):
                metadata_file = videos_dir / f"{video_file.stem}_metadata.json"
                
                video_info = {
                    "video_file": video_file.name,
                    "filename": video_file.name,
                    "file_size": video_file.stat().st_size,
                    "analyzed_at": datetime.fromtimestamp(video_file.stat().st_mtime).isoformat(),
                    "has_metadata": metadata_file.exists(),
                    "vertical": vertical_name,
                    "location": "vertical"
                }
                
                # Load metadata if exists
                if metadata_file.exists():
                    try:
                        with open(metadata_file, 'r') as f:
                            metadata = json.load(f)
                        
                        video_info.update({
                            "duration": metadata.get("duration", 0),
                            "duration_seconds": metadata.get("duration", 0),
                            "cues_detected": len(metadata.get("transaction_cues", [])),
                            "sync_mode": metadata.get("sync_mode", "unknown"),
                            "quality_score": self._calculate_quality_score(metadata)
                        })
                    except Exception as e:
                        logger.error(f"Error reading metadata for {video_file.name}: {e}")
                        video_info["metadata_error"] = str(e)
                
                videos.append(video_info)
        
        return videos
    
    def list_all_videos(self) -> List[Dict]:
        """
        List all videos from both staging and verticals
        
        Returns:
            Combined list of all videos
        """
        staged_videos = self.list_staged_videos()
        vertical_videos = self.list_videos_from_verticals()
        
        all_videos = staged_videos + vertical_videos
        
        # Sort by analyzed date (newest first)
        all_videos.sort(key=lambda x: x.get('analyzed_at', ''), reverse=True)
        
        return all_videos
    
    def _calculate_quality_score(self, metadata: dict) -> float:
        """
        Calculate quality score based on metadata
        
        Args:
            metadata: Video metadata
            
        Returns:
            Quality score (0.0 - 1.0)
        """
        score = 0.5  # Base score
        
        # More cues = higher quality
        cue_count = len(metadata.get("transaction_cues", []))
        if cue_count > 50:
            score += 0.3
        elif cue_count > 30:
            score += 0.2
        elif cue_count > 10:
            score += 0.1
        
        # Cue-based sync = higher quality
        if metadata.get("sync_mode") == "cue-based":
            score += 0.2
        
        # Reasonable duration (1-3 hours)
        duration = metadata.get("duration", 0)
        if 3600 <= duration <= 10800:  # 1-3 hours
            score += 0.1
        
        # Average confidence of cues
        cues = metadata.get("transaction_cues", [])
        if cues:
            avg_confidence = sum(c.get("confidence", 0.5) for c in cues) / len(cues)
            score = score * 0.7 + avg_confidence * 0.3
        
        return min(max(score, 0.0), 1.0)  # Clamp to 0-1
    
    def get_stats(self) -> Dict:
        """
        Get statistics about staging area
        
        Returns:
            Dictionary with counts and sizes
        """
        raw_videos = list(self.raw_dir.glob("*.mp4"))
        analyzed_videos = list(self.analyzed_dir.glob("*.mp4"))
        archived_videos = list(self.archived_dir.glob("*.mp4"))
        
        return {
            "raw": {
                "count": len(raw_videos),
                "size_mb": sum(f.stat().st_size for f in raw_videos) / (1024 * 1024)
            },
            "analyzed": {
                "count": len(analyzed_videos),
                "size_mb": sum(f.stat().st_size for f in analyzed_videos) / (1024 * 1024)
            },
            "archived": {
                "count": len(archived_videos),
                "size_mb": sum(f.stat().st_size for f in archived_videos) / (1024 * 1024)
            }
        }


# Global instance
video_staging_manager = VideoStagingManager()
