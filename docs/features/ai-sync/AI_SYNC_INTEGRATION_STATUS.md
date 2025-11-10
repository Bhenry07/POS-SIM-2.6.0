# AI Sync Multi-Vertical Integration - Current Status

## ✅ COMPLETED

### 1. Backend Infrastructure (Already Built)
- **AI Video Analytics System** (`/analytics` page)
  - ✅ YOLOv8 object/person detection
  - ✅ Transaction event detection
  - ✅ JSON metadata generation
  - ✅ Database storage (video files, detections, events, zones)
  
- **AI Sync Transaction Player** (`app/services/ai_sync_transaction_player.py`)
  - ✅ Loads JSON metadata files
  - ✅ Plays transactions synchronized with video timestamps
  - ✅ Supports video looping
  - ✅ Sends transactions in Searchlight .txt format
  
- **Analytics Feed Orchestrator** (`app/services/analytics_feed_orchestrator.py`)
  - ✅ Bridge between AI Analytics and Multi-Vertical
  - ✅ Loads and caches metadata
  - ✅ Manages analytics-driven feeds
  
- **Vertical Feed Manager** (`app/services/vertical_feed_manager.py`)
  - ✅ Detects transaction_mode from config
  - ✅ Switches between random and AI sync modes
  - ✅ Uses AI Sync Transaction Player when mode = "ai_sync"

### 2. New API Endpoint (Just Added)
- **✅ GET `/api/analytics/videos/{video_id}/metadata`**
  - Returns full JSON metadata for processed videos
  - Includes transaction list, zones, statistics
  - Used by Multi-Vertical Management to preview AI data

---

## ❌ TODO: UI Integration

### What's Missing:
The Multi-Vertical Management **Terminals Screen** needs UI controls to:
1. Select transaction mode (Random vs AI Sync)
2. Choose which processed video to use
3. Preview metadata before saving
4. Display AI Sync status on terminal cards

---

## Implementation Steps Remaining

### Step 1: Add Transaction Mode Selector to Terminal Modal
**File**: `app/templates/pages/multi-vertical-management.html`

Find the terminal configuration modal (search for "Add Terminal" or "Edit Terminal") and add:

```html
<!-- Add after terminal_id and before RTSP URL -->

<!-- Transaction Mode Selection -->
<div class="form-group">
    <label class="form-label">
        <i class="bi bi-arrows-move"></i> Transaction Mode
    </label>
    <div class="mode-selector">
        <label class="mode-option">
            <input type="radio" name="transaction_mode" value="random" checked>
            <div class="mode-card">
                <i class="bi bi-dice-5"></i>
                <h4>Random Generated</h4>
                <p>Generate random transactions on-the-fly</p>
            </div>
        </label>
        
        <label class="mode-option">
            <input type="radio" name="transaction_mode" value="ai_sync">
            <div class="mode-card">
                <i class="bi bi-robot"></i>
                <h4>AI Sync</h4>
                <p>Use AI-generated metadata from processed videos</p>
            </div>
        </label>
    </div>
</div>

<!-- AI Sync Settings (shown when AI Sync selected) -->
<div class="ai-sync-settings" style="display: none;">
    <div class="form-group">
        <label class="form-label">
            <i class="bi bi-film"></i> Select Processed Video
        </label>
        <select id="ai-sync-video-select" class="form-control">
            <option value="">-- Select a video --</option>
        </select>
        <small class="form-text">Only videos processed with AI Analytics are shown</small>
    </div>
    
    <div class="metadata-preview" id="metadata-preview" style="display: none;">
        <div class="preview-card">
            <h5><i class="bi bi-info-circle"></i> Metadata Preview</h5>
            <div class="preview-stats">
                <div class="stat-item">
                    <label>Duration</label>
                    <span id="preview-duration">--</span>
                </div>
                <div class="stat-item">
                    <label>Transactions</label>
                    <span id="preview-transactions">--</span>
                </div>
                <div class="stat-item">
                    <label>Detection Zones</label>
                    <span id="preview-zones">--</span>
                </div>
                <div class="stat-item">
                    <label>Vertical Type</label>
                    <span id="preview-vertical">--</span>
                </div>
            </div>
        </div>
    </div>
    
    <div class="form-group">
        <label class="checkbox-label">
            <input type="checkbox" id="loop-video" checked>
            <span>Loop video when playback ends</span>
        </label>
    </div>
</div>
```

Add styles:

```css
/* Transaction Mode Selector */
.mode-selector {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1rem;
    margin-top: 0.5rem;
}

.mode-option {
    cursor: pointer;
}

.mode-option input[type="radio"] {
    display: none;
}

.mode-card {
    border: 2px solid rgba(255, 255, 255, 0.1);
    border-radius: 12px;
    padding: 1.5rem;
    text-align: center;
    transition: all 0.3s ease;
    background: rgba(255, 255, 255, 0.03);
}

.mode-card i {
    font-size: 2rem;
    margin-bottom: 0.5rem;
    display: block;
    color: var(--cyan);
}

.mode-card h4 {
    font-size: 1rem;
    font-weight: 600;
    margin: 0.5rem 0;
    color: var(--text-primary);
}

.mode-card p {
    font-size: 0.875rem;
    color: var(--text-secondary);
    margin: 0;
}

.mode-option input:checked + .mode-card {
    border-color: var(--cyan);
    background: rgba(0, 174, 239, 0.1);
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 174, 239, 0.2);
}

.mode-option:hover .mode-card {
    border-color: rgba(0, 174, 239, 0.5);
}

/* AI Sync Settings */
.ai-sync-settings {
    margin-top: 1.5rem;
    padding: 1.5rem;
    border: 1px solid rgba(0, 174, 239, 0.3);
    border-radius: 12px;
    background: rgba(0, 174, 239, 0.05);
}

.metadata-preview {
    margin-top: 1rem;
}

.preview-card {
    background: rgba(255, 255, 255, 0.05);
    border-radius: 8px;
    padding: 1rem;
}

.preview-card h5 {
    font-size: 0.95rem;
    font-weight: 600;
    margin-bottom: 1rem;
    color: var(--text-primary);
}

.preview-card h5 i {
    color: var(--cyan);
    margin-right: 0.5rem;
}

.preview-stats {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 1rem;
}

.stat-item {
    display: flex;
    flex-direction: column;
}

.stat-item label {
    font-size: 0.75rem;
    color: var(--text-secondary);
    margin-bottom: 0.25rem;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.stat-item span {
    font-size: 1.1rem;
    font-weight: 600;
    color: var(--cyan);
}

.checkbox-label {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    cursor: pointer;
    color: var(--text-primary);
}

.checkbox-label input[type="checkbox"] {
    width: 18px;
    height: 18px;
    cursor: pointer;
}
```

### Step 2: Add JavaScript Handlers
**File**: `app/static/js/multi-vertical-management.js`

Add these functions (search for where terminals are managed):

```javascript
// Transaction mode selection handler
function initTransactionModeSelector() {
    const modeRadios = document.querySelectorAll('input[name="transaction_mode"]');
    const aiSyncSettings = document.querySelector('.ai-sync-settings');
    
    modeRadios.forEach(radio => {
        radio.addEventListener('change', (e) => {
            if (e.target.value === 'ai_sync') {
                aiSyncSettings.style.display = 'block';
                loadProcessedVideos();
            } else {
                aiSyncSettings.style.display = 'none';
            }
        });
    });
}

// Load processed videos from AI Analytics
async function loadProcessedVideos() {
    try {
        const response = await fetch('/api/analytics/videos?status=completed');
        const videos = await response.json();
        
        const select = document.getElementById('ai-sync-video-select');
        select.innerHTML = '<option value="">-- Select a video --</option>';
        
        videos.forEach(video => {
            const option = document.createElement('option');
            option.value = video.id;
            option.textContent = `${video.filename} (${video.vertical_type})`;
            option.dataset.videoData = JSON.stringify(video);
            select.appendChild(option);
        });
        
        if (videos.length === 0) {
            select.innerHTML = '<option value="">No processed videos found</option>';
        }
    } catch (error) {
        console.error('Failed to load processed videos:', error);
        showToast('Failed to load processed videos', 'error');
    }
}

// Video selection handler - load metadata preview
async function initVideoSelector() {
    const videoSelect = document.getElementById('ai-sync-video-select');
    const metadataPreview = document.getElementById('metadata-preview');
    
    if (!videoSelect) return;
    
    videoSelect.addEventListener('change', async (e) => {
        const videoId = e.target.value;
        
        if (!videoId) {
            metadataPreview.style.display = 'none';
            return;
        }
        
        try {
            const response = await fetch(`/api/analytics/videos/${videoId}/metadata`);
            const data = await response.json();
            
            if (!data.success) {
                throw new Error(data.error || 'Failed to load metadata');
            }
            
            // Update preview
            document.getElementById('preview-duration').textContent = 
                `${data.video_file.duration.toFixed(1)}s`;
            document.getElementById('preview-transactions').textContent = 
                data.transactions.length;
            document.getElementById('preview-zones').textContent = 
                data.zones?.length || data.statistics.total_zones;
            document.getElementById('preview-vertical').textContent = 
                data.video_file.vertical_type.toUpperCase();
            
            metadataPreview.style.display = 'block';
            
        } catch (error) {
            console.error('Failed to load metadata:', error);
            showToast('Failed to load video metadata', 'error');
            metadataPreview.style.display = 'none';
        }
    });
}

// Initialize handlers when modal opens
function openAddTerminalModal() {
    // ... existing modal open code ...
    
    // Initialize transaction mode handlers
    initTransactionModeSelector();
    initVideoSelector();
}
```

### Step 3: Update Terminal Save Logic
**File**: `app/static/js/multi-vertical-management.js`

Modify the `saveTerminal()` function to include AI sync settings:

```javascript
async function saveTerminal() {
    const transactionMode = document.querySelector('input[name="transaction_mode"]:checked')?.value || 'random';
    
    const terminalData = {
        terminal_id: document.getElementById('terminal-id').value,
        rtsp_url: document.getElementById('rtsp-url').value,
        transaction_host: document.getElementById('transaction-host').value,
        transaction_port: parseInt(document.getElementById('transaction-port').value),
        transaction_mode: transactionMode
    };
    
    // If AI Sync mode, validate and add settings
    if (transactionMode === 'ai_sync') {
        const videoId = document.getElementById('ai-sync-video-select').value;
        if (!videoId) {
            showToast('Please select a processed video for AI Sync mode', 'error');
            return;
        }
        
        terminalData.ai_sync_settings = {
            video_file_id: parseInt(videoId),
            loop_video: document.getElementById('loop-video').checked
        };
    }
    
    // Save terminal with transaction mode config
    // ... rest of save logic ...
}
```

### Step 4: Display AI Sync Status on Terminal Cards
**File**: `app/static/js/multi-vertical-management.js`

Update the `renderTerminalCard()` function to show transaction mode:

```javascript
function renderTerminalCard(terminal) {
    // ... existing card HTML ...
    
    // Add transaction mode badge
    const modeBadge = terminal.transaction_mode === 'ai_sync' 
        ? `<span class="mode-badge ai-sync">
             <i class="bi bi-robot"></i> AI Sync
           </span>`
        : `<span class="mode-badge random">
             <i class="bi bi-dice-5"></i> Random
           </span>`;
    
    // Insert badge in terminal header
    // ... rest of rendering logic ...
}
```

Add badge styles:

```css
.mode-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.3rem 0.8rem;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.mode-badge.random {
    background: rgba(108, 117, 125, 0.2);
    color: #6c757d;
    border: 1px solid rgba(108, 117, 125, 0.3);
}

.mode-badge.ai-sync {
    background: rgba(0, 174, 239, 0.2);
    color: var(--cyan);
    border: 1px solid rgba(0, 174, 239, 0.3);
}

body:not(.dark-theme) .mode-badge.random {
    background: rgba(108, 117, 125, 0.1);
    color: #495057;
}

body:not(.dark-theme) .mode-badge.ai-sync {
    background: rgba(0, 103, 171, 0.1);
    color: var(--masitee-blue);
}
```

---

## Testing Workflow

### End-to-End Test:
1. **✅ Process Video in AI Analytics**
   - Go to `/analytics`
   - Register video
   - Click "Process with AI"
   - Wait for completion
   - Verify metadata JSON is generated

2. **❌ Configure Terminal with AI Sync** (Needs UI)
   - Go to `/multi-vertical-management`
   - Click "Add Terminal" or edit existing
   - Select "AI Sync" mode
   - Choose processed video from dropdown
   - Preview metadata (transactions, duration, zones)
   - Save terminal

3. **✅ Start Vertical** (Backend Ready)
   - Click "Start Vertical"
   - System detects AI Sync mode
   - Loads metadata
   - Creates AI Sync Transaction Player
   - Starts RTSP stream + synchronized transactions

4. **✅ Verify Operation** (Backend Ready)
   - Video streams to Searchlight recorder
   - Transactions sent at correct video timestamps
   - Transactions loop when video loops
   - Can stop/start without issues

---

## Current System Capabilities

### ✅ What Already Works:
- AI video processing with YOLOv8
- Transaction detection and metadata generation
- JSON metadata export
- Metadata loading in backend
- AI Sync Transaction Player
- Vertical Feed Manager mode detection
- Transaction sending in Searchlight format

### ❌ What's Missing (UI Only):
- Transaction mode selector in terminal modal
- Processed video dropdown
- Metadata preview display
- AI Sync status badges on terminal cards

---

## Why This is Fast to Implement

The ENTIRE backend infrastructure already exists. We only need:
- ~200 lines of HTML (modal UI elements)
- ~100 lines of CSS (styling)
- ~150 lines of JavaScript (event handlers)
- **Total: ~450 lines of frontend code**

**Estimated Time: 3-4 hours**

---

## Next Action

**Start implementing Step 1**: Add the transaction mode selector UI to the Multi-Vertical Management terminal modal.

Once that's done, the rest flows naturally:
- Step 2: Wire up JavaScript (1 hour)
- Step 3: Update save logic (30 min)
- Step 4: Add status badges (30 min)
- Testing: (1 hour)

**Total remaining: ~3 hours of work**

---

## Benefits of This Approach

### For Users:
✅ Keep using Random mode for quick testing
✅ Switch to AI Sync for realistic, reproducible scenarios  
✅ Mix modes across different terminals
✅ Visual feedback on which mode is active
✅ No learning curve - simple radio button toggle

### For System:
✅ Zero breaking changes
✅ Clean separation of concerns
✅ All backend infrastructure reused
✅ Scales to unlimited terminals
✅ Easy to extend with new modes later

---

**Status**: Backend Complete ✅ | UI Integration In Progress ⏳

