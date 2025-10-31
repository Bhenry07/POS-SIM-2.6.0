"""
Video Analytics Database Models
Stores AI detection results, zones, and generated transactions
"""

from datetime import datetime
from typing import List, Optional
from sqlalchemy import Boolean, Column, Integer, String, DateTime, ForeignKey, Text, JSON, Float, Enum as SQLEnum
from sqlalchemy.orm import relationship, Mapped, mapped_column
import enum
from app.utils.database import Base


class DetectionType(enum.Enum):
    """Types of objects detected"""
    PERSON = "person"
    ATM = "atm"
    TELLER_STATION = "teller_station"
    POS_TERMINAL = "pos_terminal"
    PRODUCT = "product"
    VEHICLE = "vehicle"
    OTHER = "other"


class EventType(enum.Enum):
    """Types of transaction events"""
    ATM_TRANSACTION = "atm_transaction"
    TELLER_TRANSACTION = "teller_transaction"
    POS_TRANSACTION = "pos_transaction"
    PERSON_LOITERING = "person_loitering"
    PERSON_DEPARTED = "person_departed"


class ProcessingStatus(enum.Enum):
    """Video processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class VideoFile(Base):
    """Video files registered for analytics processing"""
    __tablename__ = "video_files"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer)  # bytes
    duration: Mapped[Optional[float]] = mapped_column(Float)  # seconds
    fps: Mapped[Optional[float]] = mapped_column(Float)
    resolution_width: Mapped[Optional[int]] = mapped_column(Integer)
    resolution_height: Mapped[Optional[int]] = mapped_column(Integer)
    
    # Associated vertical
    vertical_type: Mapped[Optional[str]] = mapped_column(String(50))  # banking, retail, qsr
    site_id: Mapped[Optional[str]] = mapped_column(String(50))
    terminal_id: Mapped[Optional[str]] = mapped_column(String(50))
    
    # Processing status
    status: Mapped[str] = mapped_column(
        SQLEnum(ProcessingStatus, values_callable=lambda x: [e.value for e in x]),
        default=ProcessingStatus.PENDING.value,
        nullable=False
    )
    processing_started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    processing_completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    processing_progress: Mapped[float] = mapped_column(Float, default=0.0)  # 0-100%
    error_message: Mapped[Optional[str]] = mapped_column(Text)
    
    # Analytics settings used
    detection_model: Mapped[Optional[str]] = mapped_column(String(100))
    confidence_threshold: Mapped[float] = mapped_column(Float, default=0.5)
    
    # Metadata export
    metadata_file_path: Mapped[Optional[str]] = mapped_column(String(500))  # Path to exported JSON metadata
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    zones: Mapped[List["DetectionZone"]] = relationship("DetectionZone", back_populates="video_file", cascade="all, delete-orphan")
    detections: Mapped[List["Detection"]] = relationship("Detection", back_populates="video_file", cascade="all, delete-orphan")
    events: Mapped[List["TransactionEvent"]] = relationship("TransactionEvent", back_populates="video_file", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<VideoFile(id={self.id}, filename='{self.filename}', status='{self.status}')>"


class DetectionZone(Base):
    """Zones/ROIs defined in videos (ATM locations, teller stations, POS terminals)"""
    __tablename__ = "detection_zones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    video_file_id: Mapped[int] = mapped_column(Integer, ForeignKey("video_files.id"), nullable=False)
    
    zone_name: Mapped[str] = mapped_column(String(100), nullable=False)  # "ATM_01", "TELLER_01", etc.
    zone_type: Mapped[str] = mapped_column(
        SQLEnum(DetectionType, values_callable=lambda x: [e.value for e in x]),
        nullable=False
    )
    
    # Bounding box (normalized 0-1 coordinates)
    x1: Mapped[float] = mapped_column(Float, nullable=False)  # top-left x
    y1: Mapped[float] = mapped_column(Float, nullable=False)  # top-left y
    x2: Mapped[float] = mapped_column(Float, nullable=False)  # bottom-right x
    y2: Mapped[float] = mapped_column(Float, nullable=False)  # bottom-right y
    
    # Zone settings
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    trigger_on_person_enter: Mapped[bool] = mapped_column(Boolean, default=True)
    trigger_on_person_exit: Mapped[bool] = mapped_column(Boolean, default=False)
    min_dwell_time: Mapped[float] = mapped_column(Float, default=3.0)  # seconds before triggering transaction
    
    # Zone-specific transaction settings
    transaction_config: Mapped[Optional[dict]] = mapped_column(JSON)  # Custom transaction generation rules
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    video_file: Mapped["VideoFile"] = relationship("VideoFile", back_populates="zones")
    events: Mapped[List["TransactionEvent"]] = relationship("TransactionEvent", back_populates="zone", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<DetectionZone(id={self.id}, name='{self.zone_name}', type='{self.zone_type}')>"


class Detection(Base):
    """Individual AI detections (persons, objects) at specific timestamps"""
    __tablename__ = "detections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    video_file_id: Mapped[int] = mapped_column(Integer, ForeignKey("video_files.id"), nullable=False, index=True)
    
    # Detection timing
    timestamp: Mapped[float] = mapped_column(Float, nullable=False, index=True)  # seconds from video start
    frame_number: Mapped[int] = mapped_column(Integer, nullable=False)
    
    # Detection info
    detection_type: Mapped[str] = mapped_column(
        SQLEnum(DetectionType, values_callable=lambda x: [e.value for e in x]),
        nullable=False,
        index=True
    )
    class_name: Mapped[str] = mapped_column(String(50), nullable=False)  # "person", "atm", "milk", etc.
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Bounding box (pixel coordinates)
    bbox_x1: Mapped[float] = mapped_column(Float, nullable=False)
    bbox_y1: Mapped[float] = mapped_column(Float, nullable=False)
    bbox_x2: Mapped[float] = mapped_column(Float, nullable=False)
    bbox_y2: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Tracking ID (for person tracking across frames)
    track_id: Mapped[Optional[int]] = mapped_column(Integer, index=True)
    
    # Additional metadata
    attributes: Mapped[Optional[dict]] = mapped_column(JSON)  # Color, size, pose, etc.
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    
    # Relationships
    video_file: Mapped["VideoFile"] = relationship("VideoFile", back_populates="detections")

    def __repr__(self):
        return f"<Detection(id={self.id}, type='{self.detection_type}', confidence={self.confidence:.2f}, t={self.timestamp:.2f}s)>"


class TransactionEvent(Base):
    """Transaction events generated from AI detections"""
    __tablename__ = "transaction_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    video_file_id: Mapped[int] = mapped_column(Integer, ForeignKey("video_files.id"), nullable=False, index=True)
    zone_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("detection_zones.id"), index=True)
    
    # Event timing
    event_timestamp: Mapped[float] = mapped_column(Float, nullable=False, index=True)  # seconds from video start
    event_type: Mapped[str] = mapped_column(
        SQLEnum(EventType, values_callable=lambda x: [e.value for e in x]),
        nullable=False,
        index=True
    )
    
    # Associated detections
    person_track_id: Mapped[Optional[int]] = mapped_column(Integer)  # Person who triggered event
    dwell_time: Mapped[Optional[float]] = mapped_column(Float)  # Time person spent in zone
    
    # Generated transaction data
    transaction_id: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    transaction_data: Mapped[dict] = mapped_column(JSON, nullable=False)  # Full transaction JSON
    transaction_text: Mapped[Optional[str]] = mapped_column(Text)  # Formatted .txt for Searchlight
    
    # Confidence/quality
    confidence: Mapped[float] = mapped_column(Float, default=1.0)  # How confident are we this is a real transaction
    is_validated: Mapped[bool] = mapped_column(Boolean, default=False)  # Manual validation flag
    
    # Export status
    is_exported: Mapped[bool] = mapped_column(Boolean, default=False)
    exported_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    export_path: Mapped[Optional[str]] = mapped_column(String(500))
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    video_file: Mapped["VideoFile"] = relationship("VideoFile", back_populates="events")
    zone: Mapped[Optional["DetectionZone"]] = relationship("DetectionZone", back_populates="events")

    def __repr__(self):
        return f"<TransactionEvent(id={self.id}, type='{self.event_type}', t={self.event_timestamp:.2f}s, txn_id='{self.transaction_id}')>"


class ProductDetection(Base):
    """Specific product detections for retail scenarios"""
    __tablename__ = "product_detections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    detection_id: Mapped[int] = mapped_column(Integer, ForeignKey("detections.id"), nullable=False)
    
    # Product information
    product_name: Mapped[str] = mapped_column(String(100), nullable=False)
    product_category: Mapped[Optional[str]] = mapped_column(String(50))  # dairy, beverages, etc.
    upc: Mapped[Optional[str]] = mapped_column(String(50))
    estimated_price: Mapped[Optional[float]] = mapped_column(Float)
    
    # Detection details
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    in_cart: Mapped[bool] = mapped_column(Boolean, default=False)  # Is product in cart/basket
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<ProductDetection(id={self.id}, product='{self.product_name}', confidence={self.confidence:.2f})>"


class AnalyticsJob(Base):
    """Batch analytics processing jobs"""
    __tablename__ = "analytics_jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    
    job_name: Mapped[str] = mapped_column(String(100), nullable=False)
    job_type: Mapped[str] = mapped_column(String(50), nullable=False)  # "batch_process", "zone_detection", etc.
    
    # Job configuration
    config: Mapped[dict] = mapped_column(JSON, nullable=False)
    video_files: Mapped[list] = mapped_column(JSON, default=list)  # List of video file IDs
    
    # Status
    status: Mapped[str] = mapped_column(
        SQLEnum(ProcessingStatus, values_callable=lambda x: [e.value for e in x]),
        default=ProcessingStatus.PENDING.value,
        nullable=False
    )
    progress: Mapped[float] = mapped_column(Float, default=0.0)  # 0-100%
    
    # Results
    total_videos: Mapped[int] = mapped_column(Integer, default=0)
    processed_videos: Mapped[int] = mapped_column(Integer, default=0)
    total_detections: Mapped[int] = mapped_column(Integer, default=0)
    total_events: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[Optional[str]] = mapped_column(Text)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<AnalyticsJob(id={self.id}, name='{self.job_name}', status='{self.status}', progress={self.progress:.1f}%)>"
