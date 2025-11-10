# 🔍 DIAGNOSIS: RTSP Stream Working But No Transaction Data

## ✅ What's Working

- RTSP video stream: `rtsp://192.168.1.10:8554/banking/fnb001_tel1`
- ffmpeg is streaming video correctly
- Video playback is visible on clients

## ❌ What's Not Working

- Transaction data not flowing to Searchlight/recorder
- AI-synced transactions not being sent
- No transaction logs appearing

## 🎯 Root Cause

Your terminal is configured to use **AI Sync mode** (`transaction_mode: "ai_sync"`), which requires:

1. ✅ RTSP stream (working)
2. ❌ AI metadata file (missing or path issue)
3. ❌ AI sync player started (not started)

The system tried to start AI sync but **failed silently** due to one of these issues:

### Issue #1: Metadata File Not Found

The code looks for metadata at:

```
data/analytics_output/metadata/{video_name}_metadata.json
```

But your metadata might be at:

```
data/verticals/banking/video_metadata/{video_name}.json
```

### Issue #2: Terminal Config Missing `ai_metadata_file`

Your terminal config needs:

```json
{
  "terminal_id": "fnb001_tel1",
  "video_file": "your_video.mp4",
  "rtsp_url": "rtsp://192.168.1.10:8554/banking/fnb001_tel1",
  "transaction_mode": "ai_sync",
  "ai_metadata_file": "your_video_metadata.json" // ADD THIS!
}
```

### Issue #3: Transaction Target Not Configured

Check your vertical config has:

```json
{
  "transaction_control": {
    "target_host": "localhost",
    "target_port": 8080,
    "protocol": "tcp"
  }
}
```

## 🔧 Quick Fix Steps

### Step 1: Verify Metadata Exists

```powershell
# Check both possible locations
Get-ChildItem "data\verticals\banking\video_metadata" -Filter "*.json"
Get-ChildItem "data\analytics_output\metadata" -Filter "*.json"
```

### Step 2: Update Terminal Configuration

Open Multi-Vertical Management page and edit your terminal settings:

```javascript
// Terminal Settings for fnb001_tel1
{
  "terminal_id": "fnb001_tel1",
  "name": "Teller Window 1",
  "video_file": "your_video.mp4",
  "rtsp_url": "banking/fnb001_tel1",  // Path after rtsp://host:port/
  "rtsp_port": 8554,
  "transaction_mode": "ai_sync",
  "ai_metadata_file": "your_video_metadata.json"  // CRITICAL!
}
```

### Step 3: Set Transaction Target

In your vertical configuration (`data/verticals/banking/config.json`):

```json
{
  "vertical_type": "banking",
  "transaction_control": {
    "enabled": true,
    "target_host": "localhost", // Your Searchlight recorder IP
    "target_port": 8080, // Your Searchlight recorder port
    "protocol": "tcp"
  }
}
```

### Step 4: Restart Terminal

Stop and start the terminal through the UI or API:

```bash
# Stop terminal
POST /api/verticals/banking/terminals/fnb001_tel1/stop

# Start terminal (will start both RTSP + AI sync)
POST /api/verticals/banking/terminals/fnb001_tel1/start
```

## 🧪 Testing & Verification

### 1. Check Logs for AI Sync Startup

Look for these messages in your console/logs:

```
✅ SUCCESS Messages:
[ai_sync_manager] Creating AI sync player for terminal fnb001_tel1
[ai_sync_manager] Metadata: data/analytics_output/metadata/your_video_metadata.json
[ai_sync_manager] Target: tcp://localhost:8080
[ai_sync_transaction_player] Loaded metadata: 42 transactions, duration: 120.5s
[ai_sync_transaction_player] Starting AI-Sync playback to localhost:8080

❌ ERROR Messages to Watch For:
[ai_sync_manager] Failed to start AI sync: Metadata file not found
[ai_sync_manager] Terminal fnb001_tel1 is set to AI sync mode but no metadata file is configured
[ai_sync_transaction_player] Error loading metadata: [Errno 2] No such file or directory
```

### 2. Verify Both Components Running

```bash
# Check RTSP streams
GET /api/rtsp/streams
# Should show: banking/fnb001_tel1 stream running

# Check AI sync status
GET /api/ai-sync/status
# Should show: fnb001_tel1 with status "running"
```

### 3. Monitor Transaction Flow

Check your Searchlight recorder or target system logs for incoming transactions.

Expected pattern:

```
[Timestamp] Received transaction from fnb001_tel1
[Timestamp] Transaction: TXN_20251107_001
[Timestamp] Items: 1, Total: $125.00
```

## 🚨 Common Problems & Solutions

### Problem: "No metadata file configured"

**Solution**: Add `ai_metadata_file` to terminal config

### Problem: "Metadata file not found"

**Solution**:

1. Generate metadata via Enhanced Analysis v3
2. Or move existing metadata to correct path
3. Or update path in code to match your setup

### Problem: "Failed to send transaction"

**Solution**:

1. Verify `target_host` and `target_port` are correct
2. Check firewall allows connections
3. Test connection: `Test-NetConnection -ComputerName localhost -Port 8080`

### Problem: Transactions sent but not appearing in recorder

**Solution**:

1. Check transaction format matches recorder expectations
2. Verify recorder is listening on specified port
3. Check recorder logs for parsing errors

## 🔬 Deep Diagnostic

Run the test script:

```powershell
# Edit test_terminal_sync.py with your terminal details
python test_terminal_sync.py
```

This will show you exactly which component is failing.

## 📞 Next Steps

1. ✅ Verify metadata file exists and path is correct
2. ✅ Update terminal config with `ai_metadata_file`
3. ✅ Set transaction control target host/port
4. ✅ Restart terminal
5. ✅ Monitor logs for AI sync startup
6. ✅ Verify transactions are flowing

If still not working after these steps, share:

- Terminal configuration JSON
- Vertical configuration JSON
- Metadata file location/name
- Target recorder IP/port
- Any error messages from logs
