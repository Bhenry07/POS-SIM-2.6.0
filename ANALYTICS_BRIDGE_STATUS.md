# Analytics Bridge System - Implementation Status

## Executive Summary

The project has **completed the AI Video Analytics Engine** (Stages 1-3) and now needs the **Analytics Feed Manager** (Bridge System) to connect analytics output with the existing Multi-Vertical streaming infrastructure.

---

## ✅ What's Complete

### 1. AI Video Analytics Engine
**Status**: ✅ **COMPLETE**

**Components Built**:
- ✅ `app/services/analytics/detection_engine.py` - YOLO-based person/object detection
- ✅ `app/services/analytics/transaction_detector.py` - Transaction event generation
- ✅ `app/services/analytics/batch_processor.py` - Batch video processing
- ✅ `app/services/analytics/zone_manager.py` - Zone-based detection
- ✅ `app/routers/analytics.py` - API endpoints for video processing
- ✅ `app/templates/analytics.html` - UI for video processing
- ✅ `app/models/analytics.py` - Database models

**Capabilities**:
- ✅ Upload/scan videos from vertical directories
- ✅ Person detection using YOLOv8
- ✅ Object detection using YOLOv8
- ✅ Automatic zone creation (ATM, Teller zones for banking)
- ✅ Transaction event generation based on person dwell time
- ✅ **JSON metadata export** with transaction data
- ✅ Database storage of detections and events
- ✅ Progress monitoring during processing
- ✅ Error handling and logging

**Output Format** (JSON):
```json
{
  "video_file": { ... },
  "zones": [ ... ],
  "transactions": [
    {
      "timestamp": 15.3,
      "transaction_id": "TXN_001",
      "zone_name": "ATM_01",
      "confidence": 0.92
    }
  ],
  "statistics": { ... }
}
```

---

### 2. Multi-Vertical Management System
**Status**: ✅ **COMPLETE** (Existing)

**Components**:
- ✅ `app/services/vertical_feed_manager.py` - Feed orchestration
- ✅ `app/services/rtsp_streamer.py` - RTSP video streaming
- ✅ `app/services/sender.py` - Transaction delivery to Searchlight
- ✅ `app/services/transaction_generator.py` - Random transaction generation
- ✅ `app/services/video_sync_manager.py` - Video/transaction synchronization

**Capabilities**:
- ✅ Stream RTSP video to multiple terminals
- ✅ Generate random transactions
- ✅ Deliver transactions to March Networks Searchlight recorder
- ✅ **Searchlight .txt format** transaction output
- ✅ Video-transaction synchronization
- ✅ Multi-vertical support (banking, retail, QSR)

**Transaction Format** (Searchlight V1):
```
2025-01-30T14:30:45.123|ATM_001|SITE_001|WITHDRAW|$100.00|TXN_12345
```

---

## 🚧 What Needs to Be Built

### 3. Analytics Feed Manager (Bridge System)
**Status**: 🚧 **NOT STARTED** (Design Complete)

This is the **missing piece** that connects the two systems.

#### Components to Build:

##### A. Core Bridge Logic
**File**: `app/services/analytics_feed_manager.py`

```python
class AnalyticsFeedManager:
    """Bridge between AI Analytics and Multi-Vertical system"""
    
    def load_analytics_metadata(video_path, vertical_type) -> dict:
        """Load JSON metadata for a video"""
        # TODO: Implement
    
    def convert_to_searchlight_format(metadata) -> str:
        """Convert JSON transactions to Searchlight .txt format"""
        # TODO: Implement
    
    def register_analytics_feed(video_path, metadata_path, vertical):
        """Register analytics feed with vertical system"""
        # TODO: Implement
    
    def start_analytics_stream(feed_id, terminal_id, rtsp_url):
        """Start streaming video + AI-generated transactions"""
        # TODO: Integrate with vertical_feed_manager.py
    
    def sync_transactions_with_video(video_timestamp, transactions):
        """Sync transaction timing with video playback"""
        # TODO: Integrate with video_sync_manager.py
```

**Requirements**:
- Load JSON metadata from `data/analytics_output/metadata/`
- Parse transaction events
- Map transactions to video timestamps
- Convert to Searchlight format
- Register with vertical feed system

---

##### B. Searchlight Transaction Formatter
**File**: `app/services/analytics/searchlight_formatter.py`

```python
class SearchlightFormatter:
    """Format AI-generated transactions for Searchlight"""
    
    def format_banking_transaction(event: dict) -> str:
        """Format banking ATM/teller transaction"""
        # TODO: Implement
        # Input: JSON transaction event
        # Output: "2025-01-30T14:30:45.123|ATM_001|SITE_001|WITHDRAW|$100.00|TXN_12345"
    
    def format_retail_transaction(event: dict, items: list) -> str:
        """Format retail POS transaction with line items"""
        # TODO: Implement
    
    def format_qsr_transaction(event: dict, items: list) -> str:
        """Format QSR transaction"""
        # TODO: Implement
    
    def export_transactions_txt(transactions: list, output_path: str):
        """Export to .txt file compatible with sender.py"""
        # TODO: Implement
```

**Requirements**:
- Convert JSON transaction to Searchlight V1 format
- Support multiple vertical types (banking, retail, QSR)
- Handle transaction details (amount, items, etc.)
- Export to `.txt` file for sender.py compatibility

---

##### C. Database Extensions
**File**: `alembic/versions/XXX_add_analytics_feeds.py`

New tables needed:

```sql
-- Analytics Feed Configuration
CREATE TABLE analytics_feeds (
    id INTEGER PRIMARY KEY,
    feed_name VARCHAR(255),
    vertical_type VARCHAR(50),
    video_file_id INTEGER REFERENCES video_files(id),
    metadata_path VARCHAR(500),
    is_active BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- Feed-to-Terminal Mappings
CREATE TABLE analytics_feed_mappings (
    id INTEGER PRIMARY KEY,
    analytics_feed_id INTEGER REFERENCES analytics_feeds(id),
    terminal_id VARCHAR(100),
    rtsp_url VARCHAR(500),
    transaction_endpoint VARCHAR(500),
    sync_offset_ms INTEGER DEFAULT 0,
    is_streaming BOOLEAN DEFAULT FALSE
);
```

**Requirements**:
- Store feed configurations
- Map feeds to terminals
- Track streaming status
- Support multiple terminals per feed

---

##### D. API Endpoints
**File**: `app/routers/analytics_feeds.py`

```python
@router.get("/api/analytics-feeds")
async def list_analytics_feeds():
    """List all analytics feeds"""
    # TODO: Implement

@router.post("/api/analytics-feeds")
async def create_analytics_feed():
    """Create new analytics feed"""
    # TODO: Implement

@router.post("/api/analytics-feeds/{feed_id}/start")
async def start_feed():
    """Start streaming analytics feed"""
    # TODO: Implement

@router.post("/api/analytics-feeds/{feed_id}/stop")
async def stop_feed():
    """Stop streaming analytics feed"""
    # TODO: Implement

@router.get("/api/analytics-feeds/{feed_id}/status")
async def get_feed_status():
    """Get real-time feed status"""
    # TODO: Implement
```

**Requirements**:
- CRUD operations for feeds
- Start/stop controls
- Status monitoring
- Integration with existing auth

---

##### E. UI Page
**File**: `app/templates/analytics_feeds.html`

**Page Structure**:
```html
<!-- Analytics Feeds Management -->
<div class="page-container">
    <!-- Feed List -->
    <section class="feeds-list">
        <!-- Display all configured feeds -->
        <!-- Status indicators -->
        <!-- Action buttons (Start/Stop) -->
    </section>
    
    <!-- Feed Configuration Modal -->
    <section class="feed-config-modal">
        <!-- Video selection -->
        <!-- Terminal mapping -->
        <!-- Sync settings -->
    </section>
    
    <!-- Feed Monitoring Dashboard -->
    <section class="feed-monitoring">
        <!-- Real-time metrics -->
        <!-- Transaction delivery log -->
        <!-- Error alerts -->
    </section>
</div>
```

**Requirements**:
- Use `sidebar_layout.html` as base
- Follow March Horizon design system
- Display feed list with status
- Configure new feeds
- Monitor active streams
- Control start/stop

---

##### F. Vertical Feed Manager Integration
**File**: `app/services/vertical_feed_manager.py` (modify)

**Changes Needed**:

```python
async def start_vertical_feed(self, vertical_type: str, config: dict, sync_mode: str = "auto"):
    """Start continuous video and transaction feeds for a vertical"""
    
    # EXISTING MODES:
    # - "random" - Random transactions
    # - "ai_sync" - Synchronized with video cues
    
    # NEW MODE TO ADD:
    # - "ai_analytics" - Use AI-generated metadata
    
    if sync_mode == "ai_analytics":
        # TODO: Load metadata from JSON
        # TODO: Convert to Searchlight format
        # TODO: Start synchronized stream
        return await self._start_analytics_feed(vertical_type, config, terminals)
```

**Requirements**:
- Add `ai_analytics` mode
- Load JSON metadata
- Use `AnalyticsFeedManager` for conversion
- Integrate with existing RTSP streaming
- Maintain compatibility with existing modes

---

##### G. Sender Integration
**File**: `app/services/sender.py` (modify)

**Changes Needed**:

```python
class TransactionSender:
    """Send transactions to Searchlight recorder"""
    
    def send_analytics_transaction(self, transaction_data: dict):
        """Send AI-generated transaction"""
        # TODO: Accept JSON transaction
        # TODO: Convert using SearchlightFormatter
        # TODO: Send to recorder endpoint
        # REUSE existing send logic
```

**Requirements**:
- Accept JSON transaction input
- Convert using formatter
- Reuse existing delivery mechanism
- Maintain compatibility with random mode

---

## 📋 Implementation Checklist

### Phase 1: Core Bridge (Week 1-2)
- [ ] Create `AnalyticsFeedManager` class
- [ ] Create `SearchlightFormatter` class
- [ ] Implement JSON metadata loader
- [ ] Implement Searchlight format converter
- [ ] Add database migration for new tables
- [ ] Unit tests for conversion logic

### Phase 2: Integration (Week 3-4)
- [ ] Modify `vertical_feed_manager.py` for analytics mode
- [ ] Modify `sender.py` for JSON input
- [ ] Implement video-transaction synchronization
- [ ] Create API endpoints
- [ ] Integration tests

### Phase 3: UI & Testing (Week 5-6)
- [ ] Build Analytics Feeds UI page
- [ ] Add navigation to sidebar
- [ ] Implement feed controls
- [ ] Real-time status monitoring
- [ ] End-to-end testing
- [ ] Documentation updates

---

## 🎯 Current Priority

**IMMEDIATE NEXT STEP**: Implement Phase 1 - Core Bridge

### What to Build First:

1. **SearchlightFormatter** - Critical for format conversion
   - Input: JSON transaction event
   - Output: Searchlight text format
   - Banking format first, then retail/QSR

2. **AnalyticsFeedManager** - Core orchestration
   - Load JSON metadata
   - Use SearchlightFormatter
   - Register feeds
   - Start/stop streams

3. **Database Tables** - Data persistence
   - Create migration
   - Add models
   - Test CRUD operations

Once these are complete, we can wire up the UI and test end-to-end.

---

## 🔗 Key Integration Points

### Where Systems Connect:

1. **Analytics Output → Bridge Input**
   - Source: `data/analytics_output/metadata/*.json`
   - Bridge: `AnalyticsFeedManager.load_analytics_metadata()`
   - Format: JSON with transactions array

2. **Bridge Output → Multi-Vertical Input**
   - Source: `SearchlightFormatter.format_transaction()`
   - Target: `sender.py` transaction delivery
   - Format: Searchlight V1 text format

3. **Video Files → RTSP Streaming**
   - Source: `data/verticals/{vertical}/videos/*.mp4`
   - Existing: `rtsp_streamer.py` (no changes needed)
   - Format: MP4 video files

4. **Synchronization**
   - Source: Transaction timestamps from JSON
   - Target: `video_sync_manager.py`
   - Mechanism: Frame-to-timestamp mapping

---

## 📁 File Changes Summary

### New Files (7):
1. `app/services/analytics_feed_manager.py` - Core bridge
2. `app/services/analytics/searchlight_formatter.py` - Format converter
3. `app/routers/analytics_feeds.py` - API endpoints
4. `app/templates/analytics_feeds.html` - UI page
5. `app/models/analytics_config.py` - Feed models
6. `alembic/versions/XXX_add_analytics_feeds.py` - Migration
7. `data/analytics_feeds/` - Configuration directory

### Modified Files (3):
1. `app/services/vertical_feed_manager.py` - Add analytics mode
2. `app/services/sender.py` - Support JSON input
3. `app/main.py` - Register new router

### No Changes Needed:
- ✅ `app/services/rtsp_streamer.py` - Works as-is
- ✅ `app/services/video_sync_manager.py` - Works as-is
- ✅ Analytics processing (already complete)

---

## 🧪 Testing Strategy

### Unit Tests
- [ ] JSON metadata parsing
- [ ] Searchlight format conversion
- [ ] Timestamp calculations
- [ ] Feed registration

### Integration Tests
- [ ] Load metadata → Convert → Deliver
- [ ] Video stream + Transaction sync
- [ ] Multiple concurrent feeds
- [ ] Error handling

### End-to-End Tests
- [ ] Process video with AI
- [ ] Create analytics feed
- [ ] Start streaming
- [ ] Verify transactions at recorder
- [ ] Stop/restart feed

---

## 📊 Success Criteria

The bridge system will be **complete** when:

1. ✅ User can process video with AI analytics
2. ✅ System exports JSON metadata automatically
3. ✅ User can create analytics feed from processed video
4. ✅ User can start RTSP stream with AI-generated transactions
5. ✅ Transactions are delivered to Searchlight in correct format
6. ✅ Video and transactions are synchronized accurately
7. ✅ Multiple feeds can run simultaneously
8. ✅ User can monitor feed status in real-time
9. ✅ System handles errors gracefully
10. ✅ Documentation is complete

---

## 📖 Documentation References

1. **Design Document**: [AI_ANALYTICS_BRIDGE_DESIGN.md](./docs/technical/AI_ANALYTICS_BRIDGE_DESIGN.md)
2. **Workflow Guide**: [ANALYTICS_WORKFLOW_GUIDE.md](./docs/guides/ANALYTICS_WORKFLOW_GUIDE.md)
3. **Project Status**: This document

---

## ❓ Questions Answered

**Q: Does the app have all functionality to perform the workflow?**  
**A**: **NO** - The AI analytics (Stages 1-3) is complete, but the bridge system (Stages 4-5) needs to be built.

**Q: What's missing?**  
**A**: Analytics Feed Manager that converts JSON metadata to Searchlight format and integrates with Multi-Vertical system.

**Q: Can we use existing code?**  
**A**: **YES** - RTSP streaming, transaction delivery, and synchronization code all exist. We just need the bridge layer.

**Q: How long to implement?**  
**A**: ~6 weeks for complete implementation (3 phases)

**Q: What's the first step?**  
**A**: Build `SearchlightFormatter` to convert JSON transactions to Searchlight text format.

---

**Document Version**: 1.0  
**Created**: 2025-01-30  
**Status**: Current Implementation State  
**Next Action**: Begin Phase 1 Implementation
