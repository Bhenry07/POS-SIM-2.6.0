"""
Script to reprocess a video and generate metadata
"""
import asyncio
import sqlite3

async def main():
    from app.utils.database import get_db
    from app.services.analytics.batch_processor import batch_processor
    from sqlalchemy import select, delete
    from app.models.analytics import VideoFile, Detection, TransactionEvent, DetectionZone
    
    print("Reprocessing video ID 1...")
    print("=" * 80)
    
    # Get database session
    async for db in get_db():
        try:
            # Get video file
            stmt = select(VideoFile).where(VideoFile.id == 1)
            result = await db.execute(stmt)
            video = result.scalar_one_or_none()
            
            if not video:
                print("❌ Video not found")
                return
            
            print(f"✅ Found video: {video.filename}")
            print(f"   Status: {video.status}")
            print(f"   File path: {video.file_path}")
            
            # Delete old zones
            print("\n🗑️  Deleting old zones...")
            del_stmt = delete(DetectionZone).where(DetectionZone.video_file_id == 1)
            await db.execute(del_stmt)
            await db.commit()
            print("✅ Old zones deleted")
            
            # Delete old transaction events  
            print("\n🗑️  Deleting old transaction events...")
            del_stmt = delete(TransactionEvent).where(TransactionEvent.video_file_id == 1)
            await db.execute(del_stmt)
            await db.commit()
            print("✅ Old transaction events deleted")
            
            # Keep detections (they're fine)
            det_stmt = select(Detection).where(Detection.video_file_id == 1)
            det_result = await db.execute(det_stmt)
            detections = list(det_result.scalars().all())
            print(f"\n📊 Found {len(detections)} existing detections (keeping these)")
            
            # Create new zones
            print("\n🏗️  Creating new detection zones...")
            zones = await batch_processor._create_default_banking_zones(db, video.id)
            print(f"✅ Created {len(zones)} zones:")
            for zone in zones:
                print(f"   - {zone.zone_name}: ({zone.x1:.2f}, {zone.y1:.2f}) to ({zone.x2:.2f}, {zone.y2:.2f})")
            
            # Process detections to generate transaction events
            print("\n🔄 Processing detections to generate transaction events...")
            
            # Convert Detection objects to dict format expected by _process_detections
            # Normalize pixel coordinates to 0-1 range
            width = video.resolution_width
            height = video.resolution_height
            
            detection_dicts = []
            for det in detections:
                detection_dicts.append({
                    "frame_number": det.frame_number,
                    "timestamp": det.timestamp,
                    "class_name": det.class_name,
                    "track_id": det.track_id,
                    "bbox": [
                        det.bbox_x1 / width,   # Normalize x1
                        det.bbox_y1 / height,  # Normalize y1
                        det.bbox_x2 / width,   # Normalize x2
                        det.bbox_y2 / height   # Normalize y2
                    ],
                    "confidence": det.confidence
                })
            
            events = await batch_processor._process_detections(
                db=db,
                video_file_id=video.id,
                detections=detection_dicts,
                zones=zones,
                video_info={
                    "fps": video.fps,
                    "resolution": [video.resolution_width, video.resolution_height]
                }
            )
            
            print(f"✅ Generated {len(events)} transaction events")
            
            # Export to JSON metadata
            print("\n📝 Exporting to JSON metadata...")
            from pathlib import Path
            from app.utils.settings import get_base_dir
            
            output_dir = get_base_dir() / "data" / "analytics_output" / "metadata"
            export_path = await batch_processor._export_transactions_to_json(
                db=db,
                video_file_id=video.id,
                output_dir=str(output_dir)
            )
            
            if export_path:
                print(f"✅ Exported metadata to: {export_path}")
                
                # Update video record with metadata path
                video.metadata_file_path = export_path
                await db.commit()
                print(f"✅ Updated video record with metadata path")
            else:
                print("❌ Failed to export metadata")
            
            print("\n" + "=" * 80)
            print("✅ Reprocessing complete!")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            break

if __name__ == "__main__":
    asyncio.run(main())
