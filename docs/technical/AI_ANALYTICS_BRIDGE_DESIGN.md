# AI Analytics Bridge System Design

## Overview

This document outlines the bridge system that connects the **AI Video Analytics Engine** with the **Multi-Vertical Management System** to enable AI-generated transaction data to be seamlessly integrated into the existing RTSP streaming and transaction delivery pipeline.

---

## Current System Architecture

### 1. **AI Video Analytics System** (New)
- **Location**: `app/services/analytics/`
- **Purpose**: Process videos with AI to detect persons, objects, and generate transaction metadata
- **Output**: JSON metadata files containing transaction data
- **Components**:
  - `detection_engine.py` - YOLO-based object/person detection
  - `transaction_detector.py` - Transaction event generation from detections
  - `batch_processor.py` - Batch video processing
  - `zone_manager.py` - Zone-based detection management

### 2. **Multi-Vertical Management System** (Existing)
- **Location**: `app/services/`
- **Purpose**: Stream RTSP video and send transaction data to March Networks Searchlight
- **Input**: Video files + Transaction metadata (JSON or text)
- **Components**:
  - `vertical_feed_manager.py` - Manages video/transaction feeds
  - `rtsp_streamer.py` - RTSP video streaming via MediaMTX
  - `sender.py` - Sends transactions to Searchlight recorder
  - `transaction_generator.py` - Random transaction generation (legacy)
  - `video_sync_manager.py` - Syncs video with transactions

---

## Proposed Bridge System: **"Analytics Feed Manager"**

### System Name
**Analytics Feed Manager** (AFM)

### Purpose
Bridge the gap between AI-generated analytics and the existing Multi-Vertical system by:
1. Loading AI-generated JSON metadata
2. Converting it to Searchlight-compatible transaction format
3. Synchronizing transactions with video playback
4. Feeding into the existing RTSP/transaction pipeline

---

## Architecture Design

### High-Level Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    VIDEO PROCESSING STAGE                     │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  1. User uploads video files to vertical directory          │
│     └─ data/verticals/{vertical}/videos/*.mp4               │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  2. AI Analytics Engine processes videos                     │
│     ├─ Person detection (YOLO)                              │
│     ├─ Object detection (YOLO)                              │
│     ├─ Zone-based event detection                           │
│     └─ Transaction generation                               │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  3. Export to JSON metadata                                  │
│     └─ data/analytics_output/metadata/{vertical}_*.json     │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                 ANALYTICS FEED STAGE (NEW)                   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  4. Analytics Feed Manager loads JSON metadata               │
│     ├─ Validates video file exists                          │
│     ├─ Loads transaction events                             │
│     └─ Registers with Multi-Vertical system                 │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  5. Convert transactions to Searchlight format               │
│     └─ Generate .txt files compatible with sender.py        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  6. Feed into existing Multi-Vertical pipeline               │
│     ├─ RTSP Stream (rtsp_streamer.py)                       │
│     ├─ Transaction Sync (video_sync_manager.py)             │
│     └─ Send to Recorder (sender.py)                         │
└─────────────────────────────────────────────────────────────┘
```

---

## Component Design

### 1. **Analytics Feed Manager**
**File**: `app/services/analytics_feed_manager.py`

```python
class AnalyticsFeedManager:
    """
    Bridge between AI Analytics and Multi-Vertical system
    """
    
    def load_analytics_metadata(video_path: str, vertical_type: str) -> dict:
        """Load JSON metadata for a video"""
        
    def convert_to_searchlight_format(metadata: dict) -> str:
        """Convert JSON transactions to Searchlight .txt format"""
        
    def register_analytics_feed(video_path: str, metadata_path: str, vertical: str):
        """Register analytics feed with vertical system"""
        
    def start_analytics_stream(feed_id: str, terminal_id: str, rtsp_url: str):
        """Start streaming video + AI-generated transactions"""
        
    def sync_transactions_with_video(video_timestamp: float, transactions: list):
        """Sync transaction timing with video playback"""
```

### 2. **Searchlight Transaction Formatter**
**File**: `app/services/analytics/searchlight_formatter.py`

Converts JSON metadata to Searchlight-compatible text format:

```python
class SearchlightFormatter:
    """
    Format AI-generated transactions for Searchlight
    """
    
    def format_banking_transaction(event: dict) -> str:
        """Format banking ATM/teller transaction"""
        
    def format_retail_transaction(event: dict, items: list) -> str:
        """Format retail POS transaction with line items"""
        
    def format_qsr_transaction(event: dict, items: list) -> str:
        """Format QSR transaction"""
        
    def export_transactions_txt(transactions: list, output_path: str):
        """Export to .txt file compatible with sender.py"""
```

### 3. **Analytics Configuration Manager**
**File**: `app/models/analytics_config.py`

Manage analytics feed configurations:

```python
class AnalyticsFeedConfig:
    """Configuration for analytics-based feeds"""
    
    video_file: str           # Path to video file
    metadata_file: str        # Path to JSON metadata
    vertical_type: str        # banking, retail, qsr
    terminal_id: str          # Target terminal
    site_id: str              # Target site
    sync_mode: str            # "ai_analytics" mode
    transaction_format: str   # "searchlight_v1" or "searchlight_v2"
    loop_video: bool          # Loop video playback
    real_time_speed: float    # Playback speed multiplier
```

---

## Database Schema Extensions

### New Tables

#### `analytics_feeds`
```sql
CREATE TABLE analytics_feeds (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    feed_name VARCHAR(255) NOT NULL,
    vertical_type VARCHAR(50) NOT NULL,
    video_file_id INTEGER REFERENCES video_files(id),
    metadata_path VARCHAR(500),
    terminal_id VARCHAR(100),
    site_id VARCHAR(100),
    is_active BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### `analytics_feed_mappings`
```sql
CREATE TABLE analytics_feed_mappings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analytics_feed_id INTEGER REFERENCES analytics_feeds(id),
    rtsp_url VARCHAR(500),
    transaction_endpoint VARCHAR(500),
    sync_offset_ms INTEGER DEFAULT 0,
    is_streaming BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## Configuration Files

### Analytics Feed Configuration
**Location**: `data/analytics_feeds/{feed_name}/config.json`

```json
{
  "feed_name": "banking_atm_feed_01",
  "vertical_type": "banking",
  "video": {
    "file_path": "data/verticals/banking/videos/atm_video_01.mp4",
    "metadata_path": "data/analytics_output/metadata/banking_20250101_120000_metadata.json",
    "loop": true,
    "playback_speed": 1.0
  },
  "terminals": [
    {
      "terminal_id": "ATM_001",
      "site_id": "SITE_001",
      "rtsp_url": "rtsp://localhost:8554/banking/atm_001",
      "transaction_endpoint": "http://recorder-ip:port/transactions"
    }
  ],
  "sync_settings": {
    "mode": "ai_analytics",
    "sync_offset_ms": 0,
    "transaction_format": "searchlight_v1"
  }
}
```

---

## API Endpoints

### Analytics Feed Management

```python
# List all analytics feeds
GET /api/analytics-feeds

# Get specific feed
GET /api/analytics-feeds/{feed_id}

# Create new analytics feed
POST /api/analytics-feeds
{
  "feed_name": "string",
  "vertical_type": "banking",
  "video_file_id": 123,
  "terminal_ids": ["ATM_001"]
}

# Start analytics feed streaming
POST /api/analytics-feeds/{feed_id}/start

# Stop analytics feed streaming
POST /api/analytics-feeds/{feed_id}/stop

# Get feed status
GET /api/analytics-feeds/{feed_id}/status
```

---

## UI Integration

### New Page: "Analytics Feeds"
**Route**: `/analytics-feeds`
**Template**: `app/templates/analytics_feeds.html`

#### Features:
1. **Feed List View**
   - Display all configured analytics feeds
   - Status indicators (active/inactive)
   - Video thumbnail preview
   - Transaction count

2. **Feed Configuration**
   - Select processed video
   - Choose terminals for streaming
   - Configure sync settings
   - Preview transactions

3. **Feed Controls**
   - Start/Stop streaming
   - View real-time metrics
   - Monitor transaction delivery
   - View logs

4. **Integration with Existing UI**
   - Add to main sidebar navigation
   - Link from Analytics Management page
   - Link from Multi-Vertical Management page

---

## Transaction Format Compatibility

### Searchlight V1 Format (Current)
```
2025-01-30T14:30:45.123|ATM_001|SITE_001|WITHDRAW|$100.00|TXN_12345
```

### Searchlight V2 Format (Enhanced)
```json
{
  "timestamp": "2025-01-30T14:30:45.123Z",
  "terminal_id": "ATM_001",
  "site_id": "SITE_001",
  "transaction_type": "WITHDRAW",
  "amount": 100.00,
  "transaction_id": "TXN_12345",
  "metadata": {
    "ai_confidence": 0.92,
    "zone_name": "ATM_01",
    "person_track_id": 42
  }
}
```

**Formatter handles both formats based on configuration**

---

## Synchronization Strategy

### Video-Transaction Sync Options

1. **Frame-Perfect Sync**
   - Use frame numbers from metadata
   - Calculate exact timing: `timestamp = frame_number / fps`
   - Best for replay accuracy

2. **Time-Based Sync**
   - Use transaction timestamps from metadata
   - Apply sync offset if needed
   - Better for real-world scenarios

3. **Cue-Based Sync**
   - Use transaction events as video cues
   - Reuse existing `video_sync_manager.py` logic
   - Compatible with current system

**Recommended: Frame-Perfect Sync** for analytics feeds

---

## Implementation Plan

### Phase 1: Core Bridge (Week 1-2)
- [ ] Create `AnalyticsFeedManager` class
- [ ] Create `SearchlightFormatter` class
- [ ] Add database tables and migrations
- [ ] Implement JSON metadata loader
- [ ] Implement transaction format converter

### Phase 2: Integration (Week 3-4)
- [ ] Integrate with `vertical_feed_manager.py`
- [ ] Integrate with `sender.py`
- [ ] Implement synchronization logic
- [ ] Add API endpoints
- [ ] Create configuration schema

### Phase 3: UI & Testing (Week 5-6)
- [ ] Build Analytics Feeds UI page
- [ ] Add navigation and controls
- [ ] Integration testing
- [ ] Performance optimization
- [ ] Documentation

---

## File Structure

```
app/
├── services/
│   ├── analytics/
│   │   ├── batch_processor.py          # Existing
│   │   ├── detection_engine.py         # Existing
│   │   ├── transaction_detector.py     # Existing
│   │   ├── zone_manager.py             # Existing
│   │   ├── searchlight_formatter.py    # NEW
│   │   └── __init__.py
│   ├── analytics_feed_manager.py       # NEW - Bridge manager
│   ├── vertical_feed_manager.py        # Modified - Add analytics mode
│   └── sender.py                       # Modified - Support analytics feeds
├── routers/
│   └── analytics_feeds.py              # NEW - API endpoints
├── models/
│   ├── analytics_config.py             # NEW - Feed configurations
│   └── analytics.py                    # Modified - Add feed tables
└── templates/
    └── analytics_feeds.html            # NEW - UI page

data/
├── analytics_feeds/                     # NEW - Feed configs
│   └── {feed_name}/
│       └── config.json
├── analytics_output/                    # Existing
│   ├── metadata/                       # JSON metadata files
│   └── transactions/                   # NEW - Searchlight .txt files
└── verticals/
    └── {vertical}/
        ├── videos/                     # Source videos
        └── video_metadata/             # Existing metadata
```

---

## Benefits of This Approach

### 1. **Separation of Concerns**
- AI Analytics system remains independent
- Multi-Vertical system unchanged (minimal modifications)
- Bridge system acts as adapter layer

### 2. **Flexibility**
- Support both random and AI-generated transactions
- Switch between modes per terminal
- Mix analytics feeds with traditional feeds

### 3. **Compatibility**
- Reuses existing Searchlight format
- Compatible with current sender.py
- Works with existing video sync logic

### 4. **Scalability**
- Process videos in batch offline
- Stream multiple analytics feeds simultaneously
- Handle large video libraries (100GB+)

### 5. **Maintainability**
- Clear boundaries between systems
- Easy to debug and test
- Modular architecture

---

## Testing Strategy

### Unit Tests
- JSON metadata parsing
- Transaction format conversion
- Sync timing calculations

### Integration Tests
- End-to-end feed workflow
- RTSP streaming with analytics
- Transaction delivery to recorder

### Performance Tests
- Multiple simultaneous feeds
- Large video processing
- Transaction throughput

---

## Monitoring & Metrics

### Key Metrics
- Active analytics feeds count
- Transactions delivered per feed
- Sync accuracy (timing drift)
- AI confidence scores
- Processing errors

### Logging
- Feed start/stop events
- Transaction delivery success/failure
- Sync offset adjustments
- Error conditions

---

## Future Enhancements

### Phase 4+
- Real-time video analytics (not batch)
- Custom zone editor UI
- Advanced object detection (products, faces)
- Multi-camera scene correlation
- AI training feedback loop
- Cloud storage integration
- Enhanced reporting dashboard

---

## Questions & Considerations

### 1. Transaction Timing
**Q**: How accurate does video-transaction sync need to be?  
**A**: Frame-perfect (±33ms at 30fps) for demonstrations, second-level for testing

### 2. Video Looping
**Q**: Should analytics feeds loop indefinitely?  
**A**: Yes, with configurable loop mode (loop, once, count)

### 3. Terminal Mapping
**Q**: Can one video feed multiple terminals?  
**A**: Yes, one-to-many mapping supported

### 4. Metadata Updates
**Q**: What if video is reprocessed with better AI?  
**A**: Version metadata files, allow feed reconfiguration

---

## Conclusion

The **Analytics Feed Manager** provides a clean bridge between the AI Analytics system and the Multi-Vertical system. It enables seamless integration of AI-generated transaction data while maintaining compatibility with existing infrastructure.

**Key Advantages:**
- ✅ Non-invasive integration
- ✅ Reuses existing components
- ✅ Flexible and scalable
- ✅ Production-ready design

---

**Document Version**: 1.0  
**Created**: 2025-01-30  
**Status**: Proposed Design  
**Next Step**: Implementation Phase 1
