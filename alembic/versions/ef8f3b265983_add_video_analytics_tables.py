"""add_video_analytics_tables

Revision ID: ef8f3b265983
Revises: a8c9f3e1b4d2
Create Date: 2025-10-30 11:34:50.420183

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ef8f3b265983'
down_revision: Union[str, None] = 'a8c9f3e1b4d2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create video_files table
    op.create_table(
        'video_files',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('filename', sa.String(length=255), nullable=False),
        sa.Column('file_path', sa.String(length=500), nullable=False),
        sa.Column('file_size', sa.Integer(), nullable=True),
        sa.Column('duration', sa.Float(), nullable=True),
        sa.Column('fps', sa.Float(), nullable=True),
        sa.Column('resolution_width', sa.Integer(), nullable=True),
        sa.Column('resolution_height', sa.Integer(), nullable=True),
        sa.Column('vertical_type', sa.String(length=50), nullable=True),
        sa.Column('site_id', sa.String(length=50), nullable=True),
        sa.Column('terminal_id', sa.String(length=50), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('processing_started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('processing_completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('processing_progress', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('detection_model', sa.String(length=100), nullable=True),
        sa.Column('confidence_threshold', sa.Float(), nullable=False, server_default='0.5'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_video_files_filename', 'video_files', ['filename'])
    
    # Create detection_zones table
    op.create_table(
        'detection_zones',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('video_file_id', sa.Integer(), nullable=False),
        sa.Column('zone_name', sa.String(length=100), nullable=False),
        sa.Column('zone_type', sa.String(length=50), nullable=False),
        sa.Column('x1', sa.Float(), nullable=False),
        sa.Column('y1', sa.Float(), nullable=False),
        sa.Column('x2', sa.Float(), nullable=False),
        sa.Column('y2', sa.Float(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('trigger_on_person_enter', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('trigger_on_person_exit', sa.Boolean(), nullable=False, server_default='0'),
        sa.Column('min_dwell_time', sa.Float(), nullable=False, server_default='3.0'),
        sa.Column('transaction_config', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['video_file_id'], ['video_files.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create detections table
    op.create_table(
        'detections',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('video_file_id', sa.Integer(), nullable=False),
        sa.Column('timestamp', sa.Float(), nullable=False),
        sa.Column('frame_number', sa.Integer(), nullable=False),
        sa.Column('detection_type', sa.String(length=50), nullable=False),
        sa.Column('class_name', sa.String(length=50), nullable=False),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('bbox_x1', sa.Float(), nullable=False),
        sa.Column('bbox_y1', sa.Float(), nullable=False),
        sa.Column('bbox_x2', sa.Float(), nullable=False),
        sa.Column('bbox_y2', sa.Float(), nullable=False),
        sa.Column('track_id', sa.Integer(), nullable=True),
        sa.Column('attributes', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['video_file_id'], ['video_files.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_detections_video_file_id', 'detections', ['video_file_id'])
    op.create_index('ix_detections_timestamp', 'detections', ['timestamp'])
    op.create_index('ix_detections_type', 'detections', ['detection_type'])
    op.create_index('ix_detections_track_id', 'detections', ['track_id'])
    
    # Create transaction_events table
    op.create_table(
        'transaction_events',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('video_file_id', sa.Integer(), nullable=False),
        sa.Column('zone_id', sa.Integer(), nullable=True),
        sa.Column('event_timestamp', sa.Float(), nullable=False),
        sa.Column('event_type', sa.String(length=50), nullable=False),
        sa.Column('person_track_id', sa.Integer(), nullable=True),
        sa.Column('dwell_time', sa.Float(), nullable=True),
        sa.Column('transaction_id', sa.String(length=100), nullable=True),
        sa.Column('transaction_data', sa.JSON(), nullable=False),
        sa.Column('transaction_text', sa.Text(), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=False, server_default='1.0'),
        sa.Column('is_validated', sa.Boolean(), nullable=False, server_default='0'),
        sa.Column('is_exported', sa.Boolean(), nullable=False, server_default='0'),
        sa.Column('exported_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('export_path', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['video_file_id'], ['video_files.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['zone_id'], ['detection_zones.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_transaction_events_video_file_id', 'transaction_events', ['video_file_id'])
    op.create_index('ix_transaction_events_timestamp', 'transaction_events', ['event_timestamp'])
    op.create_index('ix_transaction_events_type', 'transaction_events', ['event_type'])
    op.create_index('ix_transaction_events_transaction_id', 'transaction_events', ['transaction_id'])
    
    # Create product_detections table
    op.create_table(
        'product_detections',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('detection_id', sa.Integer(), nullable=False),
        sa.Column('product_name', sa.String(length=100), nullable=False),
        sa.Column('product_category', sa.String(length=50), nullable=True),
        sa.Column('upc', sa.String(length=50), nullable=True),
        sa.Column('estimated_price', sa.Float(), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('in_cart', sa.Boolean(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['detection_id'], ['detections.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create analytics_jobs table
    op.create_table(
        'analytics_jobs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('job_name', sa.String(length=100), nullable=False),
        sa.Column('job_type', sa.String(length=50), nullable=False),
        sa.Column('config', sa.JSON(), nullable=False),
        sa.Column('video_files', sa.JSON(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('progress', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('total_videos', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('processed_videos', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_detections', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_events', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    op.drop_table('analytics_jobs')
    op.drop_table('product_detections')
    op.drop_index('ix_transaction_events_transaction_id', 'transaction_events')
    op.drop_index('ix_transaction_events_type', 'transaction_events')
    op.drop_index('ix_transaction_events_timestamp', 'transaction_events')
    op.drop_index('ix_transaction_events_video_file_id', 'transaction_events')
    op.drop_table('transaction_events')
    op.drop_index('ix_detections_track_id', 'detections')
    op.drop_index('ix_detections_type', 'detections')
    op.drop_index('ix_detections_timestamp', 'detections')
    op.drop_index('ix_detections_video_file_id', 'detections')
    op.drop_table('detections')
    op.drop_table('detection_zones')
    op.drop_index('ix_video_files_filename', 'video_files')
    op.drop_table('video_files')
