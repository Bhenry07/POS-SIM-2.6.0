# How Video Metadata Drives Transaction Generation During RTSP Streaming

## Overview

The system uses **Video Metadata JSON files** to synchronize transaction generation with specific moments in video playback. This creates realistic POS simulations where transactions occur at visually appropriate times (e.g., when a customer reaches the register, scans items, or makes payment).

---

## 📋 The Complete Flow

### 1. Video Analysis Phase (Pre-Streaming)

**AI Analyzes Video** → **Detects Transaction Moments** → **Creates Metadata JSON**

```
Videos/raw/video.mp4
         ↓
    [AI Analysis]
         ↓
Videos/analyzed/video.mp4 + video.json (metadata)
```

**What the AI Detects:**
- Customer arrival at register/drive-thru
- Item scanning/ordering moments
- Payment processing
- Void/return activities
- Transaction completion

---

### 2. Metadata File Structure

The metadata JSON contains **transaction cues** - specific timestamps where transactions should occur:

```json
{
  "video_file": "retail_checkout_demo.mp4",
  "duration": 120.0,
  "fps": 30.0,
  "sync_mode": "cues",
  "transaction_cues": [
    {
      "timestamp": 15.0,              // 15 seconds into video
      "transaction_type": "purchase",
      "items": [
        {"sku": "MILK001", "name": "Whole Milk", "price": 3.99, "qty": 1},
        {"sku": "BREAD002", "name": "White Bread", "price": 2.49, "qty": 1}
      ],
      "payment_method": "Credit",
      "description": "Customer scanning milk and bread"
    },
    {
      "timestamp": 45.0,              // 45 seconds into video
      "transaction_type": "return",
      "items": [
        {"sku": "SHIRT001", "name": "T-Shirt", "price": 19.99, "qty": 1, "void": true}
      ],
      "payment_method": "Credit",
      "description": "Customer returning shirt"
    }
  ]
}
```

**Key Fields:**
- `timestamp`: When in the video (seconds) to trigger transaction
- `transaction_type`: "purchase", "return", "void", "random"
- `items`: Specific products to include (or null for random)
- `payment_method`: "Cash", "Credit", "Debit", "Mobile"
- `amount_range`: [min, max] for random amounts if items not specified

---

### 3. Three Synchronization Modes

#### Mode 1: **Cues Mode** (Most Precise)
```json
{
  "sync_mode": "cues",
  "transaction_cues": [...]
}
```

- Transactions fire **exactly** at specified timestamps
- Uses metadata cues exclusively
- Best for: Scripted demos, training videos, realistic simulations

**How it works:**
```python
# Every 0.1 seconds, check video position
video_position = (time.time() - started_at) % video_duration

# Check if we've reached next cue timestamp
if video_position >= current_cue.timestamp:
    send_transaction_for_cue(current_cue)
    move_to_next_cue()
```

#### Mode 2: **Random Mode** (Traditional)
```json
{
  "sync_mode": "random",
  "random_interval": 30.0
}
```

- Sends transactions at fixed intervals (e.g., every 30 seconds)
- Ignores video content
- Best for: Generic streaming, background activity

**How it works:**
```python
while streaming:
    send_random_transaction()
    await asyncio.sleep(30.0)  # Wait 30 seconds
```

#### Mode 3: **Hybrid Mode** (Best of Both)
```json
{
  "sync_mode": "hybrid",
  "transaction_cues": [...],
  "random_interval": 20.0
}
```

- Sends cued transactions at specific moments
- ALSO sends random transactions between cues
- Best for: Realistic volume with specific events

---

## 🔄 Real-Time Synchronization During Streaming

### Step-by-Step Process

#### 1. Start RTSP Stream
```python
# User assigns video to vertical and starts stream
POST /api/video-library/assign
{
  "video_file": "retail_checkout_demo.mp4",
  "target_vertical": "retail"
}

# Video moves to: data/verticals/retail/videos/
# Metadata at: data/verticals/retail/video_metadata/retail_checkout_demo.json
```

#### 2. Load Metadata
```python
# VideoSyncManager loads metadata when stream starts
metadata = load_video_metadata("retail_checkout_demo.mp4", "retail")

# Returns:
{
  "video_file": "retail_checkout_demo.mp4",
  "duration": 120.0,
  "sync_mode": "cues",
  "transaction_cues": [
    {"timestamp": 5.0, "type": "purchase", ...},
    {"timestamp": 15.0, "type": "purchase", ...},
    {"timestamp": 45.0, "type": "return", ...}
  ]
}
```

#### 3. Start Synchronization Loop

**For Cues Mode:**
```python
async def _cue_based_sync_loop(rtsp_url):
    while streaming:
        # Calculate position in video
        elapsed = time.time() - started_at
        video_position = elapsed % metadata.duration  # Handle looping
        
        # Get next cue
        current_cue = transaction_cues[cue_index]
        
        # Check if it's time to fire this cue
        if video_position >= current_cue.timestamp:
            # SEND TRANSACTION NOW!
            await send_cue_transaction(current_cue)
            
            # Move to next cue
            cue_index += 1
        
        # If all cues processed, reset for next video loop
        if cue_index >= len(transaction_cues):
            cue_index = 0  # Start over when video loops
        
        await asyncio.sleep(0.1)  # Check every 100ms
```

#### 4. Send Cue-Based Transaction
```python
async def send_cue_transaction(cue):
    # Extract cue details
    terminals = [cue.terminal_id] if cue.terminal_id else all_terminals
    
    # Build transaction from cue data
    if cue.items:
        # Use specific items from cue
        transaction = {
            "terminal_id": terminals[0],
            "items": cue.items,  # Exact items from metadata
            "payment_method": cue.payment_method,
            "transaction_type": cue.transaction_type
        }
    else:
        # Use amount range for random items
        transaction = generate_random_transaction(
            amount_range=cue.amount_range,
            payment_method=cue.payment_method
        )
    
    # Send to POS/target system
    await send_transaction(transaction)
    
    logger.info(f"Sent transaction at {cue.timestamp}s: {cue.description}")
```

---

## 🎯 Example: Real-Time Execution

### Video: "retail_checkout_demo.mp4" (120 seconds, looping)

**Stream starts at 2:00 PM**

| Real Time | Video Position | Action |
|-----------|---------------|--------|
| 2:00:05 PM | 0:05 | ✅ **CUE 1** - Customer approaches counter → Send $15 cash purchase |
| 2:00:15 PM | 0:15 | ✅ **CUE 2** - Scanning items → Send transaction: Milk + Bread ($6.48) |
| 2:00:25 PM | 0:25 | ✅ **CUE 3** - Payment processing → Send $12 cash purchase |
| 2:00:45 PM | 0:45 | ✅ **CUE 4** - Customer returns item → Send $19.99 return (T-shirt) |
| 2:01:20 PM | 1:20 | ✅ **CUE 5** - Large purchase → Send $45 debit purchase |
| 2:01:50 PM | 1:50 | ✅ **CUE 6** - Void transaction → Send $10 void |
| 2:02:05 PM | 0:05 | ✅ **CUE 1** - Video looped! Fire first cue again |
| 2:02:15 PM | 0:15 | ✅ **CUE 2** - Second loop, scanning items again |

**Result:** Transactions perfectly synchronized with video events, repeating naturally as video loops!

---

## 📁 File Locations

### Metadata Storage Priority

The system checks for metadata in this order:

1. **Vertical-specific metadata** (highest priority)
   ```
   data/verticals/{vertical_type}/video_metadata/{video_name}.json
   ```
   Example: `data/verticals/retail/video_metadata/retail_checkout_demo.json`

2. **Global metadata** (fallback)
   ```
   videos/metadata/{video_name}.json
   ```
   Example: `videos/metadata/retail_checkout_demo.json`

3. **Default metadata** (no cues, random mode)
   - Used when no metadata file exists
   - Sends random transactions every 30 seconds

---

## 🔧 Code Components

### 1. VideoSyncManager (`app/services/video_sync_manager.py`)

**Main Class:** Manages all video-transaction synchronization

**Key Methods:**
- `load_video_metadata()` - Loads cues from JSON
- `start_synchronized_feed()` - Starts video stream + transaction sync
- `_cue_based_sync_loop()` - Monitors video position and fires cues
- `_send_cue_transaction()` - Sends transaction for a specific cue

### 2. VideoMetadata & TransactionCue (Data Classes)

```python
@dataclass
class TransactionCue:
    timestamp: float              # When to fire (seconds)
    transaction_type: str         # "purchase", "return", "void"
    terminal_id: Optional[str]    # Specific terminal or None for random
    items: Optional[List[Dict]]   # Specific items or None for random
    payment_method: str           # "Cash", "Credit", "Debit"
    amount_range: Optional[tuple] # (min, max) for random amounts
    description: str              # Human-readable description

@dataclass
class VideoMetadata:
    video_file: str
    duration: float
    fps: float
    sync_mode: str                # "cues", "random", "hybrid"
    transaction_cues: List[TransactionCue]
    random_interval: float
    description: str
```

### 3. RTSPStreamManager (`app/services/rtsp_streamer.py`)

**Handles actual video streaming via ffmpeg:**
- Starts RTSP stream with looping
- Manages ffmpeg process
- VideoSyncManager subscribes to stream lifecycle

---

## 🎬 Creating Custom Cues

### Option 1: AI Auto-Detection

1. Upload video to `/bulk-video-analysis`
2. AI analyzes and creates metadata automatically
3. Review/edit cues in AI Video Cue editor

### Option 2: Manual Creation

Create JSON file in `videos/metadata/` or `data/verticals/{type}/video_metadata/`:

```json
{
  "video_file": "my_video.mp4",
  "duration": 180.0,
  "fps": 30.0,
  "sync_mode": "cues",
  "description": "Custom transaction video",
  "transaction_cues": [
    {
      "timestamp": 10.0,
      "transaction_type": "purchase",
      "items": [
        {"sku": "ITEM001", "name": "Product A", "price": 9.99, "qty": 1}
      ],
      "payment_method": "Credit",
      "description": "First transaction"
    },
    {
      "timestamp": 30.0,
      "transaction_type": "purchase",
      "payment_method": "Cash",
      "amount_range": [5.0, 20.0],
      "description": "Random purchase between $5-$20"
    }
  ]
}
```

### Option 3: Edit via UI

1. Go to `/ai-video-cue-v2`
2. Load analyzed video
3. Edit cues visually
4. Save changes (updates JSON file)

---

## ⚡ Performance & Accuracy

### Timing Precision
- **Check interval:** 100ms (0.1 seconds)
- **Typical accuracy:** ±200ms from exact timestamp
- **Good enough for:** Visual synchronization (humans perceive <300ms as instant)

### Video Looping
- Videos loop infinitely via ffmpeg `-stream_loop -1`
- Cue index resets automatically at video end
- Transactions repeat perfectly each loop

### Multiple Terminals
- Single video can drive multiple terminals
- Each cue can specify terminal or use random selection
- Transactions distributed across vertical's terminals

---

## 🔍 Debugging & Monitoring

### Check Active Syncs
```
GET /api/video-sync/status/{rtsp_url}

Response:
{
  "rtsp_url": "rtsp://localhost:8554/retail_lane1",
  "video_file": "retail_checkout_demo.mp4",
  "sync_mode": "cues",
  "runtime_seconds": 125.3,
  "video_position": 5.3,          // Currently at 5.3 seconds in video
  "transaction_count": 8,          // Sent 8 transactions so far
  "cue_index": 1,                  // On cue #2 (0-indexed)
  "total_cues": 6                  // 6 total cues in metadata
}
```

### Log Messages
```
[video_sync] Loaded video metadata for retail_checkout_demo.mp4: 6 cues, cues mode
[video_sync] Started synchronized feed: rtsp://localhost:8554/retail_lane1 (cues mode)
[video_sync] Sent cue transaction: Customer scanning items at 15.0s
[video_sync] All cues processed, resetting for next video loop
```

---

## 🎯 Use Cases

### 1. Retail Training Videos
- Cue transactions when cashier scans items
- Demonstrate returns/voids at exact moments
- Show payment processing in real-time

### 2. Drive-Thru Simulations
- Trigger orders when car reaches window
- Sync payment with visual handoff
- Model peak hour rush (hybrid mode)

### 3. Banking Demos
- Deposit transactions at teller interactions
- ATM transactions at screen events
- Balance inquiries synchronized with UI

### 4. QSR Order Flows
- Kitchen display updates with video events
- Order modifications at correct moments
- Payment at handoff

---

## 📊 Benefits

✅ **Visual Realism** - Transactions match what's happening on screen
✅ **Repeatable** - Same transactions every video loop
✅ **Customizable** - Edit cues to match your needs
✅ **Scalable** - One video can drive many terminals
✅ **Flexible** - Mix cued and random transactions
✅ **Training-Ready** - Perfect for demos and education

---

## 🚀 Quick Start

1. **Upload video** → Bulk Video Analysis
2. **AI analyzes** → Creates metadata with cues
3. **Assign to vertical** → Video Library → Assign to Vertical
4. **Start stream** → RTSP Streams page → Select video
5. **Watch magic happen** → Transactions fire at perfect moments!

---

## 📝 Summary

**The system uses metadata JSON files to tell the transaction generator:**
- ⏱️ **WHEN** to send transactions (timestamp)
- 🛒 **WHAT** to send (specific items or amount range)
- 💳 **HOW** to pay (Cash/Credit/Debit/Mobile)
- 🖥️ **WHERE** to send (specific terminal or random)

**During RTSP streaming:**
- VideoSyncManager monitors video position every 100ms
- When video position reaches a cue timestamp → Fire transaction
- Transactions sync perfectly with visual events
- Video loops → Cues reset → Perfect repeatable simulation

**Result:** A realistic POS simulation where transactions happen at visually appropriate moments, creating an immersive training/demo experience! 🎬✨

---

**Date:** October 28, 2025
**Version:** 2.0 (Cue-based synchronization)
