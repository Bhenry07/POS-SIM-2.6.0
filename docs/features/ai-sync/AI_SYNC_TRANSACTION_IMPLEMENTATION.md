# AI-Sync Transaction Implementation Plan

## Overview
Bridge AI-generated transaction metadata into the Multi-Vertical Management transaction system.

## System Architecture

### 1. Transaction Generation Modes
Terminals will support TWO modes:
- **Random Mode** (existing): Generates random transactions using `TransactionGenerator`
- **AI-Sync Mode** (new): Uses AI-generated metadata synchronized with video playback

### 2. Workflow

#### AI-Sync Mode Workflow:
1. User processes video with AI analytics (Video Analytics page)
2. AI generates detection data → stored in database
3. AI generates transaction metadata → saved as JSON file
4. User creates "Analytics Feed" linking video + metadata
5. User goes to Multi-Vertical Management → Terminals screen
6. User selects terminal → chooses "AI-Sync" mode
7. User selects which Analytics Feed to use
8. Terminal streams video via RTSP + sends AI-synced transactions
9. Transactions stay in sync with video using timestamps

### 3. Data Flow

```
Video File → AI Processing → Detections (DB) + Transaction Metadata (JSON)
                                ↓
                          Analytics Feed Created
                                ↓
                    Terminal (Multi-Vertical Mgmt)
                                ↓
                    Mode: AI-Sync (selected)
                                ↓
                Feed Video + Send Synced Transactions
```

### 4. File Structure

```
data/
  analytics_output/
    metadata/
      {vertical}_{video_id}_metadata.json  ← Transaction metadata
  verticals/
    banking/
      videos/
        video.mp4                          ← Source video
```

### 5. JSON Metadata Format

```json
{
  "video_id": 1,
  "video_filename": "video.mp4",
  "vertical_type": "banking",
  "duration": 68.9,
  "total_transactions": 5,
  "transactions": [
    {
      "transaction_id": "TXN_001",
      "timestamp": 12.5,
      "zone_name": "ATM_01",
      "transaction_type": "atm_withdrawal",
      "items": [
        {"name": "Cash Withdrawal", "qty": 1, "price": 100.00}
      ],
      "subtotal": 100.00,
      "tax": 0.00,
      "total": 100.00,
      "payment_method": "card",
      "detected_objects": ["person"],
      "confidence": 0.85
    }
  ]
}
```

## Implementation Tasks

### Phase 1: Update Analytics Processing ✅ (Already Done)
- [x] AI detection engine
- [x] Transaction detection from zones
- [x] Database models for detections

### Phase 2: JSON Metadata Generation (NEW)
- [ ] Modify `batch_processor.py` to generate JSON metadata
- [ ] Save metadata to `data/analytics_output/metadata/`
- [ ] Link metadata path to VideoFile in database

### Phase 3: Terminal Mode Selection (NEW)
- [ ] Add mode selector to terminal UI (Random vs AI-Sync)
- [ ] Add Analytics Feed selector when AI-Sync mode selected
- [ ] Store mode preference per terminal

### Phase 4: AI-Sync Transaction Player (NEW)
- [ ] Create `AISync` transaction mode class
- [ ] Load JSON metadata
- [ ] Sync transactions with video timestamp
- [ ] Send transactions at correct timing

### Phase 5: UI Integration
- [ ] Update Multi-Vertical Management Terminals page
- [ ] Add mode selector UI
- [ ] Add Analytics Feed dropdown
- [ ] Show sync status indicator

### Phase 6: Testing & Validation
- [ ] Test Random mode still works
- [ ] Test AI-Sync mode with processed video
- [ ] Verify transaction timing synchronization
- [ ] Test multiple terminals with different modes

## Key Files to Modify

1. `app/services/analytics/batch_processor.py` - Add JSON export
2. `app/services/transaction_generator.py` - Add AI-sync mode
3. `app/routers/vertical_control.py` - Add mode handling
4. `app/templates/pages/multi-vertical-management.html` - Add UI controls
5. NEW: `app/services/ai_sync_transaction_player.py` - New service

## Database Changes

Add to `VideoFile` model (already exists):
- `metadata_file_path` ✅ Already present

Add new table `terminal_settings`:
```python
class TerminalSettings(Base):
    terminal_id: str (PK)
    vertical_type: str
    transaction_mode: str  # "random" | "ai_sync"
    analytics_feed_id: int  # FK to analytics feeds
    created_at: datetime
    updated_at: datetime
```

## API Endpoints to Add/Modify

```
POST /api/verticals/{vertical_type}/terminals/{terminal_id}/mode
  - Set transaction mode (random/ai_sync)
  
POST /api/verticals/{vertical_type}/terminals/{terminal_id}/feed
  - Link analytics feed to terminal

GET /api/analytics-feeds/
  - List available feeds (already exists)

GET /api/analytics-feeds/{feed_id}/metadata
  - Get transaction metadata for feed
```

## Notes

- Keep existing random transaction system 100% intact
- AI-Sync is an ADDITIONAL mode, not a replacement
- Metadata JSON files are the source of truth for AI transactions
- Video and transaction timing must stay synchronized
- Support multiple terminals with different modes simultaneously
