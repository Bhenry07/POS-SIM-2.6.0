# RTSP Stream + Transaction Sync Troubleshooting Guide

## Problem Summary

Your RTSP stream (`rtsp://192.168.1.10:8554/banking/fnb001_tel1`) is working, but no transaction data is flowing because the **AI Sync Transaction Player** is not started.

## Root Cause

The system has **two independent components** that must both be running:

1. **RTSP Streamer** (ffmpeg) - ✅ Working

   - Streams video to `rtsp://192.168.1.10:8554/banking/fnb001_tel1`
   - Managed by `rtsp_manager.start_stream()`

2. **AI Sync Transaction Player** - ❌ Not Started
   - Reads AI-generated metadata (JSON)
   - Sends transactions synchronized with video timestamps
   - Managed by `ai_sync_manager.start_terminal()`

**You started only the RTSP stream, not the transaction sync!**

## Solution: Start Both Components

### Quick Fix (API Call)

Add this endpoint call when starting a terminal:

```python
# 1. Start RTSP Stream (you're already doing this)
POST /api/rtsp/streams/start
{
  "video": "your_video.mp4",
  "url": "rtsp://192.168.1.10:8554/banking/fnb001_tel1"
}

# 2. Start AI Sync (YOU'RE MISSING THIS!)
POST /api/ai-sync/start
{
  "terminal_id": "fnb001_tel1",
  "metadata_path": "data/verticals/banking/video_metadata/your_video_metadata.json",
  "target_host": "localhost",
  "target_port": 8080,
  "protocol": "tcp",
  "loop_video": true
}
```

### Verify Both Are Running

```python
# Check RTSP status
GET /api/rtsp/streams

# Check AI Sync status
GET /api/ai-sync/status
```

## Common Issues

### Issue 1: Metadata File Not Found

**Error**: `Metadata file not found: data/verticals/banking/video_metadata/...`

**Solution**:

1. Go to **Enhanced Analysis v3** page
2. Select `banking` vertical
3. Select your video file
4. Click **Start Analysis**
5. Wait for AI processing to complete
6. Metadata JSON will be generated in `data/verticals/banking/video_metadata/`

### Issue 2: Wrong Target Host/Port

**Error**: Transactions not reaching Searchlight recorder

**Solution**: Check your recorder configuration:

- **Searchlight Recorder**: Usually `localhost:8080` (TCP)
- **DVR/NVR**: Check device IP and port
- **Test Connection**: `telnet <host> <port>`

### Issue 3: Video File Path Mismatch

**Error**: `Video file not found`

**Solution**: RTSP streamer and AI metadata must reference the **same video file**:

```json
// In metadata JSON, check:
{
  "video_file": {
    "file_path": "H:\\path\\to\\your_video.mp4",
    "filename": "your_video.mp4"
  }
}
```

## Diagnostic Commands

### 1. Check what's running

```powershell
# In terminal at project root
python test_terminal_sync.py
```

### 2. Check metadata exists

```powershell
Get-ChildItem "data\verticals\banking\video_metadata" -Filter "*.json"
```

### 3. Check RTSP stream

```powershell
# Test with VLC or ffplay
ffplay rtsp://192.168.1.10:8554/banking/fnb001_tel1
```

### 4. Check transaction port is listening

```powershell
Test-NetConnection -ComputerName localhost -Port 8080
```

## Expected Log Messages When Working

### RTSP Stream Started

```
[rtsp_manager] Starting RTSP stream: rtsp://192.168.1.10:8554/banking/fnb001_tel1
[ffmpeg][rtsp://...] Input #0, mov,mp4,m4a,3gp,3g2,mj2
[ffmpeg][rtsp://...] Stream #0:0: Video: h264
```

### AI Sync Started

```
[ai_sync_manager] Creating AI sync player for terminal fnb001_tel1
[ai_sync_manager] Metadata: data/verticals/banking/video_metadata/your_video.json
[ai_sync_manager] Target: tcp://localhost:8080
[ai_sync_transaction_player] Loaded metadata: 42 transactions, duration: 120.5s
[ai_sync_transaction_player] Starting AI-Sync playback to localhost:8080
```

### Transactions Flowing

```
[ai_sync_transaction_player] ✅ Sent transaction TXN_001 at timestamp 5.2s
[ai_sync_transaction_player] ✅ Sent transaction TXN_002 at timestamp 12.8s
[ai_sync_transaction_player] ✅ Sent transaction TXN_003 at timestamp 25.1s
```

## Automatic Fix (Recommended)

### Use the Orchestrator API

The system has an orchestrator that starts **both** components automatically:

```python
POST /api/analytics-feeds/
{
  "feed_name": "Banking Terminal 1",
  "video_file_id": 123,  # Get from database
  "vertical_type": "banking",
  "terminal_config": {
    "terminal_id": "fnb001_tel1",
    "site_id": "fnb001",
    "rtsp_url": "rtsp://192.168.1.10:8554/banking/fnb001_tel1",
    "transaction_host": "localhost",
    "transaction_port": 8080,
    "transaction_protocol": "tcp"
  }
}

# Then start it:
POST /api/analytics-feeds/{feed_id}/start
{
  "loop_video": true
}
```

This automatically:

1. Loads AI metadata
2. Starts RTSP stream
3. Starts transaction sync
4. Coordinates timing

## Multi-Vertical Management Page Integration

The Multi-Vertical Management page needs to call **BOTH** APIs:

```javascript
async function startTerminal(terminalId, config) {
  // 1. Start RTSP
  await fetch("/api/rtsp/streams/start", {
    method: "POST",
    body: JSON.stringify({
      video: config.video_file,
      url: config.rtsp_url,
    }),
  });

  // 2. Start AI Sync (ADD THIS!)
  await fetch("/api/ai-sync/start", {
    method: "POST",
    body: JSON.stringify({
      terminal_id: terminalId,
      metadata_path: config.metadata_path,
      target_host: config.transaction_host,
      target_port: config.transaction_port,
      protocol: "tcp",
      loop_video: true,
    }),
  });
}
```

## Next Steps

1. **Verify metadata exists** for your video
2. **Update the frontend** to call AI sync API
3. **Test with orchestrator** API for easier management
4. **Monitor logs** for transaction flow

## Contact Points

- RTSP Issues: Check `app/services/rtsp_streamer.py`
- AI Sync Issues: Check `app/services/ai_sync_manager.py`
- Orchestrator: Check `app/services/analytics_feed_orchestrator.py`
- Frontend: Check `multi-vertical-management.html`
