# Video Sync Control - Preventing Random Transactions During Cued Video

## Problem
When a video with metadata cues is streaming, random transactions still fire from the automation settings, causing duplicate/overlapping transactions.

## Solution
Add control to disable random transactions when video sync with cues is active.

---

## Implementation

### 1. Add Config Flag

In each vertical's `config.json`, add to `automation_settings`:

```json
"automation_settings": {
  "transaction_frequency_seconds": 300,
  "disable_random_when_video_sync": true,  // <-- ADD THIS
  "min_items_per_transaction": 1,
  "max_items_per_transaction": 4
}
```

### 2. Update vertical_feed_manager.py

In `_try_synchronized_feed` method, check the flag:

```python
async def _try_synchronized_feed(self, vertical_type: str, config: dict, terminals: List[str]) -> dict:
    """Try to start a synchronized video-transaction feed"""
    automation_settings = config.get("automation_settings", {})
    video_file = automation_settings.get("video_file")
    
    # Check if random transactions should be disabled during sync
    disable_random = automation_settings.get("disable_random_when_video_sync", True)
    
    if not video_file:
        return {"success": False, "error": "No video configured"}
    
    # Check for video metadata
    from app.services.video_sync_manager import video_sync_manager
    metadata = video_sync_manager.load_video_metadata(video_file, vertical_type)
    
    if not metadata:
        return {"success": False, "error": f"No metadata found for video: {video_file}"}
    
    # Check sync mode
    if metadata.sync_mode == "cues" and disable_random:
        logger.info(f"🎯 Video sync mode: CUES ONLY - Random transactions DISABLED")
    elif metadata.sync_mode == "hybrid":
        logger.info(f"🎯 Video sync mode: HYBRID - Cues + Random transactions")
    elif metadata.sync_mode == "random":
        logger.info(f"🎯 Video sync mode: RANDOM - Ignoring cues, using random only")
    
    # Start synchronized feed
    result = await video_sync_manager.start_synchronized_feed(
        video_file=video_file,
        vertical_type=vertical_type,
        terminals=terminals
    )
    
    return result
```

### 3. Respect the Flag

The key is that when `disable_random_when_video_sync: true` and video sync starts successfully:
- **DO NOT** call `_start_random_feed()`
- Only the video sync manager handles transactions

When `disable_random_when_video_sync: false` or `sync_mode: "hybrid"`:
- Start BOTH video sync AND random feed
- Transactions from both sources

---

## Behavior Matrix

| Config Setting | Sync Mode | Result |
|----------------|-----------|--------|
| `disable_random: true` | `cues` | ✅ Only cued transactions |
| `disable_random: false` | `cues` | ✅ Cued + random (hybrid) |
| `disable_random: true` | `hybrid` | ⚠️ Hybrid mode overrides, both fire |
| `disable_random: true` | `random` | ✅ Only random (ignores cues) |
| `disable_random: false` | `random` | ✅ Only random + background random |

---

## Priority Order

1. **Metadata `sync_mode`** (in video JSON) - Highest priority
2. **Config `disable_random_when_video_sync`** - Fallback behavior
3. **Default** - If neither set, use "cues" mode (disable random)

---

## Testing

### Test Case 1: Cues Only
```json
// config.json
"disable_random_when_video_sync": true

// video_metadata.json  
"sync_mode": "cues"

Expected: Only cued transactions fire
```

### Test Case 2: Hybrid Mode
```json
// config.json
"disable_random_when_video_sync": false

// video_metadata.json
"sync_mode": "cues"

Expected: Cued transactions + random background transactions
```

### Test Case 3: Random Only
```json
// video_metadata.json
"sync_mode": "random"

Expected: Random transactions every X seconds, cues ignored
```

---

## UI Integration

### Option 1: Vertical Config Editor
Add checkbox in `/vertical-config-editor`:

```html
<div class="form-check">
  <input 
    type="checkbox" 
    id="disableRandomDuringSync"
    class="form-check-input"
  >
  <label for="disableRandomDuringSync">
    Disable random transactions when video with cues is playing
  </label>
  <small class="text-muted">
    When checked, only video-cued transactions will fire. 
    Uncheck for hybrid mode (cues + random background).
  </small>
</div>
```

### Option 2: Video Assignment Modal
Add option when assigning video to vertical:

```html
<div class="modal-body">
  <h5>Transaction Behavior</h5>
  <div class="btn-group" role="group">
    <input type="radio" name="syncBehavior" id="cuesOnly" checked>
    <label for="cuesOnly">Cues Only</label>
    
    <input type="radio" name="syncBehavior" id="hybrid">
    <label for="hybrid">Hybrid (Cues + Random)</label>
    
    <input type="radio" name="syncBehavior" id="randomOnly">
    <label for="randomOnly">Random Only</label>
  </div>
</div>
```

---

## Benefits

✅ **Clean Control** - Clear separation of transaction sources
✅ **No Duplicates** - Prevent overlapping transactions
✅ **Flexible** - Support hybrid mode when needed
✅ **Per-Vertical** - Each vertical can configure independently
✅ **Metadata-Driven** - Video metadata can override vertical defaults

---

## Migration Path

### For Existing Verticals:

1. Add `"disable_random_when_video_sync": true` to all vertical configs
2. This maintains current expected behavior (cues only)
3. Users can change to `false` for hybrid mode if desired

### Default Behavior:

If the flag is not present:
- Default to `true` (disable random during sync)
- Log a warning that the default is being used
- Recommend setting explicitly

---

## Summary

**Before:** Video cues + random transactions = chaos
**After:** Clear control over which transaction sources are active

**Simple Rule:**
- Video with cues = Use cues (default)
- Want both = Set `disable_random_when_video_sync: false`
- Want random only = Set video `sync_mode: "random"`

**Result:** Clean, predictable transaction behavior! 🎯✨

---

**Date:** October 29, 2025
**Version:** 1.0
