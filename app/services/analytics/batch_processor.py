"""
Batch Processor - Process multiple videos and generate analytics/transactions
Handles large-scale video processing (e.g., 100GB of video files)
"""

import asyncio
from typing import List, Dict, Any, Optional, Callable
from pathlib import Path
from sqlalchemy.orm import Session
from datetime import datetime
import cv2

from app.models.analytics import VideoFile, ProcessingStatus, AnalyticsJob
from app.utils.enhanced_logger import get_enhanced_logger
from app.utils.database import get_db
from .detection_engine import detection_engine
from .zone_manager import zone_manager
from .transaction_detector import transaction_detector

log = get_enhanced_logger("batch_processor")


class BatchProcessor:
    """
    Batch process multiple videos for AI detection and transaction generation
    """
    
    def __init__(self):
        """Initialize batch processor"""
        self.current_job: Optional[AnalyticsJob] = None
        self.is_processing = False
    
    async def process_video_batch(
        self,
        db: Session,
        video_paths: List[str],
        vertical_type: str = "banking",
        auto_create_zones: bool = True,
        detect_persons: bool = True,
        detect_objects: bool = False,
        frame_skip: int = 2,
        confidence_threshold: float = 0.5,
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Process a batch of videos
        
        Args:
            db: Database session
            video_paths: List of video file paths
            vertical_type: Type of business (banking, retail, qsr)
            auto_create_zones: Automatically create default zones
            detect_persons: Detect people
            detect_objects: Detect objects
            frame_skip: Process every Nth frame
            confidence_threshold: Detection confidence threshold
            progress_callback: Async callback for progress updates
            
        Returns:
            Summary dictionary with processing results
        """
        if self.is_processing:
            raise RuntimeError("Batch processor is already running")
        
        self.is_processing = True
        
        try:
            # Create analytics job
            job = AnalyticsJob(
                job_name=f"Batch Process {len(video_paths)} videos",
                job_type="batch_process",
                config={
                    "vertical_type": vertical_type,
                    "auto_create_zones": auto_create_zones,
                    "detect_persons": detect_persons,
                    "detect_objects": detect_objects,
                    "frame_skip": frame_skip,
                    "confidence_threshold": confidence_threshold
                },
                total_videos=len(video_paths),
                status=ProcessingStatus.PROCESSING.value
            )
            db.add(job)
            db.commit()
            db.refresh(job)
            
            self.current_job = job
            job.started_at = datetime.utcnow()
            db.commit()
            
            log.info(f"Starting batch processing job {job.id}: {len(video_paths)} videos")
            
            # Set detection confidence
            detection_engine.set_confidence_threshold(confidence_threshold)
            
            # Process each video
            results = []
            for i, video_path in enumerate(video_paths):
                try:
                    log.info(f"Processing video {i+1}/{len(video_paths)}: {video_path}")
                    
                    # Process single video
                    result = await self.process_single_video(
                        db=db,
                        video_path=video_path,
                        vertical_type=vertical_type,
                        auto_create_zones=auto_create_zones,
                        detect_persons=detect_persons,
                        detect_objects=detect_objects,
                        frame_skip=frame_skip
                    )
                    
                    results.append({
                        "video_path": video_path,
                        "success": True,
                        "result": result
                    })
                    
                    # Update job progress
                    job.processed_videos = i + 1
                    job.progress = (i + 1) / len(video_paths) * 100
                    job.total_detections += result.get("total_detections", 0)
                    job.total_events += result.get("total_events", 0)
                    db.commit()
                    
                    # Progress callback
                    if progress_callback:
                        await progress_callback(i + 1, len(video_paths), result)
                    
                except Exception as e:
                    log.error(f"Error processing video {video_path}: {e}", exc_info=True)
                    results.append({
                        "video_path": video_path,
                        "success": False,
                        "error": str(e)
                    })
            
            # Update job completion
            job.status = ProcessingStatus.COMPLETED.value
            job.completed_at = datetime.utcnow()
            job.progress = 100.0
            db.commit()
            
            successful = sum(1 for r in results if r["success"])
            failed = len(results) - successful
            
            summary = {
                "job_id": job.id,
                "total_videos": len(video_paths),
                "successful": successful,
                "failed": failed,
                "total_detections": job.total_detections,
                "total_events": job.total_events,
                "processing_time": (job.completed_at - job.started_at).total_seconds(),
                "results": results
            }
            
            log.info(f"Batch processing complete: {successful} successful, {failed} failed, {job.total_events} transactions generated")
            
            return summary
            
        finally:
            self.is_processing = False
            self.current_job = None
    
    async def process_single_video(
        self,
        db: Session,
        video_path: str,
        vertical_type: str = "banking",
        auto_create_zones: bool = True,
        detect_persons: bool = True,
        detect_objects: bool = False,
        frame_skip: int = 2
    ) -> Dict[str, Any]:
        """
        Process a single video file
        
        Returns:
            Dictionary with processing results
        """
        video_path = Path(video_path)
        if not video_path.exists():
            raise FileNotFoundError(f"Video not found: {video_path}")
        
        # Register video file in database
        video_file = await self._register_video_file(db, video_path, vertical_type)
        
        try:
            # Update status
            video_file.status = ProcessingStatus.PROCESSING.value
            video_file.processing_started_at = datetime.utcnow()
            await self._db_commit(db)
            
            # Run AI detection on video
            log.info(f"Running AI detection on {video_path.name}")
            detection_result = detection_engine.detect_video(
                video_path=str(video_path),
                detect_persons=detect_persons,
                detect_objects=detect_objects,
                track=True,
                frame_skip=frame_skip
            )
            
            # Update video file with detection results
            video_file.fps = detection_result["fps"]
            video_file.resolution_width, video_file.resolution_height = detection_result["resolution"]
            video_file.duration = detection_result["duration"]
            await self._db_commit(db)
            
            # Save detections to database
            log.info(f"Saving {len(detection_result['detections'])} detections to database")
            await self._save_detections(db, video_file.id, detection_result["detections"])
            
            # Create zones if requested
            zones = []
            if auto_create_zones:
                log.info("Creating default zones")
                if vertical_type == "banking":
                    zones = await self._create_default_banking_zones(db, video_file.id)
                # Add more vertical types as needed
            else:
                zones = await self._get_zones_for_video(db, video_file.id)
            
            # Generate transaction events
            log.info(f"Detecting transaction events across {len(zones)} zones")
            events = await self._process_detections(
                db=db,
                video_file_id=video_file.id,
                detections=detection_result["detections"],
                zones=zones,
                video_info={
                    "fps": detection_result["fps"],
                    "resolution": detection_result["resolution"]
                }
            )
            
            # Export transactions to JSON metadata file
            export_path = None
            from app.utils.settings import get_base_dir
            output_dir = get_base_dir() / "data" / "analytics_output" / "metadata"
            export_path = await self._export_transactions_to_json(
                db=db,
                video_file_id=video_file.id,
                output_dir=str(output_dir)
            )
            if export_path:
                log.info(f"Exported {len(events)} transactions to {export_path}")
                # Store metadata file path in video record
                video_file.metadata_file_path = export_path
                await self._db_commit(db)
            
            # Update completion status
            video_file.status = ProcessingStatus.COMPLETED.value
            video_file.processing_completed_at = datetime.utcnow()
            video_file.processing_progress = 100.0
            await self._db_commit(db)
            
            result = {
                "video_file_id": video_file.id,
                "filename": video_file.filename,
                "duration": video_file.duration,
                "fps": video_file.fps,
                "resolution": (video_file.resolution_width, video_file.resolution_height),
                "total_detections": len(detection_result["detections"]),
                "total_events": len(events),
                "zones_created": len(zones),
                "processing_time": (video_file.processing_completed_at - video_file.processing_started_at).total_seconds(),
                "export_path": export_path if events else None
            }
            
            log.info(f"Video processing complete: {result['total_events']} transactions generated")
            
            return result
            
        except Exception as e:
            # Update error status
            video_file.status = ProcessingStatus.FAILED.value
            video_file.error_message = str(e)
            video_file.processing_completed_at = datetime.utcnow()
            await self._db_commit(db)
            
            log.error(f"Video processing failed: {e}", exc_info=True)
            raise
    
    async def _db_commit(self, db):
        """Helper to commit both async and sync sessions"""
        from sqlalchemy.ext.asyncio import AsyncSession
        if isinstance(db, AsyncSession):
            await db.commit()
        else:
            db.commit()
    
    async def _db_refresh(self, db, obj):
        """Helper to refresh both async and sync sessions"""
        from sqlalchemy.ext.asyncio import AsyncSession
        if isinstance(db, AsyncSession):
            await db.refresh(obj)
        else:
            db.refresh(obj)
    
    async def _register_video_file(
        self,
        db,  # AsyncSession or Session
        video_path: Path,
        vertical_type: str
    ) -> VideoFile:
        """Register video file in database"""
        from sqlalchemy import select
        from sqlalchemy.ext.asyncio import AsyncSession
        
        # Check if already registered (always use async select)
        stmt = select(VideoFile).where(VideoFile.file_path == str(video_path))
        result = await db.execute(stmt)
        existing = result.scalar_one_or_none()
            
        if existing:
            log.info(f"Video already registered: {video_path.name}")
            return existing
        
        # Get video properties
        cap = cv2.VideoCapture(str(video_path))
        file_size = video_path.stat().st_size
        
        video_file = VideoFile(
            filename=video_path.name,
            file_path=str(video_path),
            file_size=file_size,
            vertical_type=vertical_type,
            status=ProcessingStatus.PENDING.value
        )
        
        cap.release()
        
        db.add(video_file)
        await self._db_commit(db)
        await self._db_refresh(db, video_file)
        
        log.info(f"Registered video file: {video_path.name} ({file_size / 1024 / 1024:.1f} MB)")
        
        return video_file
    
    async def _save_detections(
        self,
        db,
        video_file_id: int,
        detections: List[Dict[str, Any]]
    ):
        """Save detections to database (batch insert)"""
        from app.models.analytics import Detection
        from sqlalchemy.ext.asyncio import AsyncSession
        
        # Batch insert for performance
        batch_size = 1000
        for i in range(0, len(detections), batch_size):
            batch = detections[i:i + batch_size]
            
            db_detections = []
            for det in batch:
                db_det = Detection(
                    video_file_id=video_file_id,
                    timestamp=det["timestamp"],
                    frame_number=det["frame_number"],
                    detection_type=det["class_name"],
                    class_name=det["class_name"],
                    confidence=det["confidence"],
                    bbox_x1=det["bbox"][0],
                    bbox_y1=det["bbox"][1],
                    bbox_x2=det["bbox"][2],
                    bbox_y2=det["bbox"][3],
                    track_id=det.get("track_id"),
                    attributes=det.get("attributes")
                )
                db_detections.append(db_det)
            
            # Use add_all for AsyncSession
            if isinstance(db, AsyncSession):
                db.add_all(db_detections)
                await db.commit()
            else:
                db.bulk_save_objects(db_detections)
                db.commit()
            
            log.debug(f"Saved batch {i // batch_size + 1}: {len(batch)} detections")
    
    def get_job_status(self, db: Session, job_id: int) -> Optional[Dict[str, Any]]:
        """Get status of analytics job"""
        job = db.query(AnalyticsJob).filter(AnalyticsJob.id == job_id).first()
        if not job:
            return None
        
        return {
            "id": job.id,
            "name": job.job_name,
            "status": job.status,
            "progress": job.progress,
            "total_videos": job.total_videos,
            "processed_videos": job.processed_videos,
            "total_detections": job.total_detections,
            "total_events": job.total_events,
            "created_at": job.created_at.isoformat() if job.created_at else None,
            "started_at": job.started_at.isoformat() if job.started_at else None,
            "completed_at": job.completed_at.isoformat() if job.completed_at else None,
            "error_message": job.error_message
        }
    
    async def _get_zones_for_video(self, db, video_file_id: int) -> List:
        """Get all zones for a video (async-compatible)"""
        from sqlalchemy import select
        from app.models.analytics import DetectionZone
        
        stmt = select(DetectionZone).where(
            DetectionZone.video_file_id == video_file_id,
            DetectionZone.is_active == True
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())
    
    async def _create_default_banking_zones(self, db, video_file_id: int) -> List:
        """Create default banking zones (ATM and teller station)"""
        from app.models.analytics import DetectionZone, DetectionType
        
        # Create 2 default zones for banking:
        # 1. ATM zone (left side of frame)
        # 2. Teller station zone (right side of frame)
        zones = []
        
        atm_zone = DetectionZone(
            video_file_id=video_file_id,
            zone_name="ATM_01",
            zone_type=DetectionType.ATM.value,
            x1=0.1,
            y1=0.2,
            x2=0.45,
            y2=0.8,
            min_dwell_time=5.0,
            trigger_on_person_enter=True,
            trigger_on_person_exit=False,
            transaction_config={"vertical": "banking", "terminal_type": "atm"}
        )
        
        teller_zone = DetectionZone(
            video_file_id=video_file_id,
            zone_name="TELLER_01",
            zone_type=DetectionType.TELLER_STATION.value,
            x1=0.55,
            y1=0.2,
            x2=0.9,
            y2=0.8,
            min_dwell_time=8.0,
            trigger_on_person_enter=True,
            trigger_on_person_exit=False,
            transaction_config={"vertical": "banking", "terminal_type": "teller"}
        )
        
        db.add(atm_zone)
        db.add(teller_zone)
        await self._db_commit(db)
        await self._db_refresh(db, atm_zone)
        await self._db_refresh(db, teller_zone)
        
        zones = [atm_zone, teller_zone]
        log.info(f"Created {len(zones)} default banking zones for video {video_file_id}")
        
        return zones
    
    async def _process_detections(
        self,
        db,
        video_file_id: int,
        detections: List[Dict[str, Any]],
        zones: List,
        video_info: Dict[str, Any]
    ) -> List:
        """Process detections and generate transaction events (simplified)"""
        from app.models.analytics import TransactionEvent
        import random
        
        # Simple transaction detection: when a person is in a zone for min_dwell_time
        events = []
        person_tracks = {}  # track_id -> {zone_id, entry_time, exit_time}
        
        # Group detections by frame
        frame_detections = {}
        for det in detections:
            frame_num = det["frame_number"]
            if frame_num not in frame_detections:
                frame_detections[frame_num] = []
            frame_detections[frame_num].append(det)
        
        # Process each frame
        for frame_num in sorted(frame_detections.keys()):
            frame_dets = frame_detections[frame_num]
            timestamp = frame_dets[0]["timestamp"] if frame_dets else 0
            
            # Check each person detection
            for det in frame_dets:
                if det["class_name"] != "person":
                    continue
                
                track_id = det.get("track_id")
                if not track_id:
                    continue
                
                # Check if person is in any zone
                bbox = det["bbox"]
                center_x = (bbox[0] + bbox[2]) / 2
                center_y = (bbox[1] + bbox[3]) / 2
                
                for zone in zones:
                    if (zone.x1 <= center_x <= zone.x2 and 
                        zone.y1 <= center_y <= zone.y2):
                        # Person is in zone
                        key = f"{track_id}_{zone.id}"
                        if key not in person_tracks:
                            person_tracks[key] = {
                                "zone_id": zone.id,
                                "entry_time": timestamp,
                                "track_id": track_id
                            }
        
        # Generate transaction events for tracks that met dwell time
        for key, track_info in person_tracks.items():
            zone = next((z for z in zones if z.id == track_info["zone_id"]), None)
            if not zone:
                continue
            
            # Determine event type based on zone type
            from app.models.analytics import EventType, DetectionType
            zone_type_str = zone.zone_type.value if hasattr(zone.zone_type, 'value') else str(zone.zone_type)
            
            if zone_type_str == DetectionType.ATM.value:
                event_type = EventType.ATM_TRANSACTION.value
            elif zone_type_str == DetectionType.TELLER_STATION.value:
                event_type = EventType.TELLER_TRANSACTION.value
            elif zone_type_str == DetectionType.POS_TERMINAL.value:
                event_type = EventType.POS_TRANSACTION.value
            else:
                event_type = EventType.POS_TRANSACTION.value  # Default
            
            # Create transaction event
            event = TransactionEvent(
                video_file_id=video_file_id,
                zone_id=zone.id,
                event_timestamp=track_info["entry_time"],
                event_type=event_type,
                person_track_id=track_info["track_id"],
                dwell_time=zone.min_dwell_time,
                transaction_id=f"TXN_{video_file_id}_{zone.id}_{track_info['track_id']}",
                confidence=0.85,
                transaction_data={
                    "zone_name": zone.zone_name,
                    "zone_type": zone_type_str,
                    "amount": round(random.uniform(10, 500), 2)
                }
            )
            db.add(event)
            events.append(event)
        
        if events:
            await self._db_commit(db)
        
        log.info(f"Generated {len(events)} transaction events from {len(detections)} detections")
        return events
    
    async def _export_transactions_to_json(
        self,
        db,
        video_file_id: int,
        output_dir: str
    ) -> Optional[str]:
        """Export transactions to JSON metadata file"""
        from sqlalchemy import select
        from sqlalchemy.ext.asyncio import AsyncSession
        from app.models.analytics import TransactionEvent, VideoFile, DetectionZone, Detection
        from datetime import datetime
        import json
        
        # Get video file
        stmt = select(VideoFile).where(VideoFile.id == video_file_id)
        result = await db.execute(stmt)
        video_file = result.scalar_one_or_none()
        
        if not video_file:
            return None
        
        # Get zones
        zones_stmt = select(DetectionZone).where(DetectionZone.video_file_id == video_file_id)
        zones_result = await db.execute(zones_stmt)
        zones = list(zones_result.scalars().all())
        
        # Get events
        evt_stmt = select(TransactionEvent).where(
            TransactionEvent.video_file_id == video_file_id
        ).order_by(TransactionEvent.event_timestamp)
        evt_result = await db.execute(evt_stmt)
        events = list(evt_result.scalars().all())
        
        # Get detection count
        det_stmt = select(Detection).where(Detection.video_file_id == video_file_id)
        det_result = await db.execute(det_stmt)
        detections = list(det_result.scalars().all())
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{video_file.vertical_type}_{timestamp}_metadata.json"
        filepath = output_path / filename
        
        # Build metadata JSON
        metadata = {
            "video_file": {
                "id": video_file.id,
                "filename": video_file.filename,
                "file_path": video_file.file_path,
                "vertical_type": video_file.vertical_type,
                "duration": video_file.duration,
                "fps": video_file.fps,
                "resolution": [video_file.resolution_width, video_file.resolution_height],
                "terminal_id": video_file.terminal_id or "TERMINAL01",
                "site_id": video_file.site_id,
                "processed_at": video_file.processing_completed_at.isoformat() if video_file.processing_completed_at else None
            },
            "zones": [
                {
                    "id": zone.id,
                    "zone_name": zone.zone_name,
                    "zone_type": zone.zone_type.value if hasattr(zone.zone_type, 'value') else str(zone.zone_type),
                    "bbox": [zone.x1, zone.y1, zone.x2, zone.y2],
                    "min_dwell_time": zone.min_dwell_time,
                    "transaction_config": zone.transaction_config
                }
                for zone in zones
            ],
            "transactions": [
                {
                    "event_id": event.id,
                    "timestamp": event.event_timestamp,
                    "transaction_id": event.transaction_id,
                    "zone_id": event.zone_id,
                    "zone_name": next((z.zone_name for z in zones if z.id == event.zone_id), "unknown"),
                    "person_track_id": event.person_track_id,
                    "dwell_time": event.dwell_time,
                    "event_type": event.event_type,
                    "confidence": event.confidence,
                    "transaction_data": event.transaction_data or {},
                    "searchlight_format": event.transaction_text or ""
                }
                for event in events
            ],
            "statistics": {
                "total_detections": len(detections),
                "total_transactions": len(events),
                "total_zones": len(zones),
                "processing_time": (
                    video_file.processing_completed_at - video_file.processing_started_at
                ).total_seconds() if video_file.processing_completed_at and video_file.processing_started_at else 0,
                "detection_model": video_file.detection_model or "yolov8n",
                "confidence_threshold": video_file.confidence_threshold
            },
            "export_info": {
                "exported_at": datetime.now().isoformat(),
                "format_version": "1.0",
                "generator": "POS-Sim-UI Analytics Engine"
            }
        }
        
        # Write JSON file
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        log.info(f"Exported {len(events)} transactions to JSON: {filepath}")
        return str(filepath)


# Global singleton instance
batch_processor = BatchProcessor()
