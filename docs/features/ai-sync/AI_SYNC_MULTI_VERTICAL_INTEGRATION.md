# AI Sync Multi-Vertical Integration Plan

## Current Status

### ✅ Backend Complete
- AI Video Analytics processes videos → generates JSON metadata
- Analytics Feed Orchestrator loads metadata from JSON files
- AI Sync Transaction Player synchronizes transaction sending with video timestamps
- Vertical Feed Manager detects AI sync mode and uses AI player

### ❌ Missing: UI Integration
The Multi-Vertical Management Terminals Screen needs UI controls to enable AI Sync mode.

---

## Integration Requirements

### 1. Transaction Mode Selector (Per Terminal)
Each terminal in Multi-Vertical Management needs:
- **Radio buttons or toggle**: Random Generated vs AI Sync
- **Video selector**: Dropdown to select processed videos (when AI Sync selected)
- **Metadata preview**: Show transaction count, duration, zones
- **Status indicator**: Show if AI sync is active

### 2. Data Flow
```
AI Analytics (Process Video)
    ↓
JSON Metadata File Created
    ↓
Multi-Vertical Management UI
    → User selects "AI Sync" mode
    → User picks processed video
    → System loads metadata
    ↓
Vertical Feed Manager
    → Detects AI Sync mode
    → Creates AI Sync Transaction Player
    → Starts synchronized playback
    ↓
Transactions sent in sync with video
```

---

## Implementation Plan

### Phase 1: Add Transaction Mode UI to Terminal Configuration

**File**: `app/templates/pages/multi-vertical-management.html`

Add to terminal configuration modal:

```html
<!-- Transaction Mode Selection -->
<div class="form-group">
    <label>Transaction Mode</label>
    <div class="transaction-mode-selector">
        <label class="radio-option">
            <input type="radio" name="transaction_mode" value="random" checked>
            <span>🎲 Random Generated</span>
            <p class="help-text">Generate random transactions on-the-fly</p>
        </label>
        <label class="radio-option">
            <input type="radio" name="transaction_mode" value="ai_sync">
            <span>🤖 AI Sync</span>
            <p class="help-text">Use AI-generated metadata from processed videos</p>
        </label>
    </div>
</div>

<!-- AI Sync Settings (shown when AI Sync selected) -->
<div class="ai-sync-settings" style="display: none;">
    <div class="form-group">
        <label>Select Processed Video</label>
        <select id="ai-sync-video-select" class="form-control">
            <option value="">-- Select Video --</option>
            <!-- Populated dynamically -->
        </select>
    </div>
    
    <div class="metadata-preview" id="metadata-preview" style="display: none;">
        <h4>Metadata Preview</h4>
        <div class="preview-stats">
            <div class="stat">
                <label>Duration:</label>
                <span id="preview-duration">--</span>
            </div>
            <div class="stat">
                <label>Transactions:</label>
                <span id="preview-transactions">--</span>
            </div>
            <div class="stat">
                <label>Zones:</label>
                <span id="preview-zones">--</span>
            </div>
        </div>
    </div>
    
    <div class="form-group">
        <label>
            <input type="checkbox" id="loop-video" checked>
            Loop video when it ends
        </label>
    </div>
</div>
```

### Phase 2: Add JavaScript to Handle Mode Selection

**File**: `app/static/js/multi-vertical-management.js`

Add:

```javascript
// Transaction mode selection
document.querySelectorAll('input[name="transaction_mode"]').forEach(radio => {
    radio.addEventListener('change', (e) => {
        const aiSyncSettings = document.querySelector('.ai-sync-settings');
        if (e.target.value === 'ai_sync') {
            aiSyncSettings.style.display = 'block';
            loadProcessedVideos();
        } else {
            aiSyncSettings.style.display = 'none';
        }
    });
});

// Load processed videos from AI Analytics
async function loadProcessedVideos() {
    try {
        const response = await fetch('/api/analytics/videos?status=completed');
        const data = await response.json();
        
        const select = document.getElementById('ai-sync-video-select');
        select.innerHTML = '<option value="">-- Select Video --</option>';
        
        data.videos.forEach(video => {
            const option = document.createElement('option');
            option.value = video.id;
            option.textContent = `${video.filename} (${video.transaction_count} transactions)`;
            option.dataset.metadata = JSON.stringify(video);
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Failed to load processed videos:', error);
        showNotification('Failed to load processed videos', 'error');
    }
}

// Show metadata preview when video selected
document.getElementById('ai-sync-video-select')?.addEventListener('change', async (e) => {
    const selectedOption = e.target.selectedOptions[0];
    if (!selectedOption.value) {
        document.getElementById('metadata-preview').style.display = 'none';
        return;
    }
    
    const videoId = selectedOption.value;
    
    // Load full metadata
    const response = await fetch(`/api/analytics/videos/${videoId}/metadata`);
    const metadata = await response.json();
    
    // Show preview
    document.getElementById('preview-duration').textContent = `${metadata.video_file.duration.toFixed(2)}s`;
    document.getElementById('preview-transactions').textContent = metadata.transactions.length;
    document.getElementById('preview-zones').textContent = metadata.zones?.length || 0;
    document.getElementById('metadata-preview').style.display = 'block';
});
```

### Phase 3: Update Terminal Configuration Saving

**File**: `app/static/js/multi-vertical-management.js`

Modify the `saveTerminal()` function to include transaction mode:

```javascript
function saveTerminal() {
    const transactionMode = document.querySelector('input[name="transaction_mode"]:checked').value;
    
    const terminalData = {
        terminal_id: document.getElementById('terminal-id').value,
        rtsp_url: document.getElementById('rtsp-url').value,
        transaction_host: document.getElementById('transaction-host').value,
        transaction_port: document.getElementById('transaction-port').value,
        transaction_mode: transactionMode
    };
    
    // If AI Sync mode, add settings
    if (transactionMode === 'ai_sync') {
        const videoId = document.getElementById('ai-sync-video-select').value;
        if (!videoId) {
            showNotification('Please select a processed video for AI Sync mode', 'error');
            return;
        }
        
        terminalData.ai_sync_settings = {
            video_file_id: parseInt(videoId),
            loop_video: document.getElementById('loop-video').checked
        };
    }
    
    // Save terminal with new configuration
    // ... existing save logic
}
```

### Phase 4: Update API Endpoint to Accept AI Sync Config

**File**: `app/routers/verticals.py`

The endpoint should already accept `transaction_mode` in the config. Verify it passes through to the Vertical Feed Manager.

### Phase 5: Display AI Sync Status in Terminal Cards

Add status indicators to show which terminals are using AI Sync:

```html
<div class="terminal-stream-card" data-terminal-id="TERMINAL01">
    <div class="terminal-header">
        <h4 class="terminal-id">TERMINAL01</h4>
        <span class="transaction-mode-badge ai-sync">
            <i class="bi bi-robot"></i> AI Sync
        </span>
    </div>
    <div class="terminal-body">
        <!-- Video preview -->
    </div>
    <div class="terminal-footer">
        <span class="video-name">banking_video.mp4</span>
        <span class="transaction-count">12 transactions queued</span>
    </div>
</div>
```

---

## API Endpoints Needed

### 1. Get Processed Videos (Already Exists ✅)
```
GET /api/analytics/videos?status=completed
```

Response:
```json
{
  "videos": [
    {
      "id": 1,
      "filename": "banking_video.mp4",
      "vertical_type": "banking",
      "status": "completed",
      "transaction_count": 12,
      "duration": 68.9
    }
  ]
}
```

### 2. Get Video Metadata (Need to Add ❌)
```
GET /api/analytics/videos/{video_id}/metadata
```

Response:
```json
{
  "video_file": { ... },
  "transactions": [ ... ],
  "zones": [ ... ],
  "statistics": { ... }
}
```

---

## Configuration Flow

### Terminal Config Structure (Updated)
```json
{
  "vertical_type": "banking",
  "sites": [
    {
      "site_id": "SITE001",
      "terminals": [
        {
          "terminal_id": "TERMINAL01",
          "transaction_mode": "ai_sync",
          "ai_sync_settings": {
            "video_file_id": 1,
            "loop_video": true
          },
          "rtsp_url": "rtsp://localhost:8554/banking_terminal01",
          "transaction_host": "localhost",
          "transaction_port": 8080
        },
        {
          "terminal_id": "TERMINAL02",
          "transaction_mode": "random",
          "rtsp_url": "rtsp://localhost:8554/banking_terminal02",
          "transaction_host": "localhost",
          "transaction_port": 8080
        }
      ]
    }
  ]
}
```

---

## Testing Workflow

### End-to-End Test:
1. Process video in AI Analytics → Generate metadata ✅
2. Go to Multi-Vertical Management
3. Create/Edit terminal
4. Select "AI Sync" mode
5. Choose processed video from dropdown
6. Preview metadata (see transaction count, duration)
7. Save terminal
8. Start vertical
9. Verify:
   - Video streams via RTSP ✅
   - Transactions sent in sync with video timestamps ✅
   - Transactions loop when video loops ✅
   - Status shows "AI Sync Active"

---

## Visual Design

### Transaction Mode Badge Colors:
- **Random Mode**: `#6c757d` (gray) - 🎲 Random
- **AI Sync Mode**: `#0dcaf0` (cyan) - 🤖 AI Sync

### Radio Button Styles:
- Large clickable areas
- Visual distinction between modes
- Help text to explain each mode
- Icons for visual recognition

---

## Implementation Priority

1. ✅ **Phase 1**: Add UI elements to terminal modal (2 hours)
2. ✅ **Phase 2**: Add JavaScript handlers (2 hours)  
3. ✅ **Phase 3**: Update save logic (1 hour)
4. ❌ **Phase 4**: Add metadata preview API endpoint (1 hour)
5. ✅ **Phase 5**: Add status indicators (1 hour)
6. ❌ **Phase 6**: Testing & refinement (2 hours)

**Total**: ~9 hours

---

## Benefits

### For Users:
- ✅ Keep using random mode for quick testing
- ✅ Switch to AI Sync for realistic, reproducible transactions
- ✅ Mix modes across different terminals
- ✅ Visual feedback on which mode is active

### For System:
- ✅ No breaking changes to existing functionality
- ✅ Clean separation of concerns
- ✅ Scalable to many terminals with different modes
- ✅ All backend infrastructure already exists

---

## Next Step

**Start with Phase 1**: Add the UI elements to the Multi-Vertical Management terminal configuration modal.

