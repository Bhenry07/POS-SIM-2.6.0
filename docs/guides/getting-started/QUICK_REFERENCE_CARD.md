# Quick Reference Card 📋

## Starting AI Sync Streams - 3 Clicks

```
1. ⚙️  Configure      2. ▶️  Play         3. ✅  Done
   AI Sync mode          Start stream        Auto-synced!
```

---

## Button Guide

| Icon/Button | What It Does |
|------------|--------------|
| ⚙️ | **Settings** - Configure transaction mode (AI Sync or Random) |
| ▶️ | **Play** - Start RTSP stream (and auto-start transactions if AI Sync) |
| ⏹️ | **Stop** - Stop stream and transactions |
| 🤖 | **Indicator** - AI Sync mode is active |
| 🔀 | **Indicator** - Random mode is active |
| ● (green) | **Status** - Stream is running |
| ○ (gray) | **Status** - Stream is stopped |

---

## Terminal Settings Modal

```
┌─────────────────────────────────────┐
│  Terminal Transaction Settings  [✕]│
├─────────────────────────────────────┤
│  Terminal ID: BA001_Register1       │
│                                     │
│  Transaction Mode:                  │
│  ┌───────────────────────────────┐ │
│  │ AI Sync ▼                     │ │ ← SELECT THIS
│  └───────────────────────────────┘ │
│                                     │
│  AI Metadata File:                  │
│  ┌───────────────────────────────┐ │
│  │ banking_video_metadata.json ▼ │ │ ← CHOOSE FILE
│  └───────────────────────────────┘ │
│                                     │
│          [Cancel]  [Save Changes]   │ ← CLICK SAVE
└─────────────────────────────────────┘
```

---

## Status Indicators

| What You See | Meaning |
|--------------|---------|
| 🤖 + ● (green) | **Perfect!** - AI Sync enabled and streaming |
| 🤖 + ○ (gray) | **Configured** - AI Sync enabled but not streaming yet |
| 🔀 + ● (green) | **Working** - Random mode and streaming |
| 🔀 + ○ (gray) | **Ready** - Random mode but not streaming |

---

## RTSP URLs

**Format**: `rtsp://localhost:8554/{stream_name}`

**Examples**:
- `rtsp://localhost:8554/banking_stream001`
- `rtsp://localhost:8554/banking_stream002`
- `rtsp://localhost:8554/retail_stream001`

**Test in VLC**: Media → Open Network Stream → Paste URL → Play

---

## File Locations

| What | Path |
|------|------|
| Videos | `data/verticals/{vertical}/videos/` |
| Metadata | `data/analytics_output/metadata/` |
| Config | `data/verticals/{vertical}/config.json` |

---

## Common Commands

```bash
# Start server
python run_app.py

# Check if server is running
curl http://localhost:8090

# Check MediaMTX
http://localhost:8889

# View logs
# (shown in console where you ran python run_app.py)
```

---

## API Quick Reference

```bash
# Set AI Sync mode
POST /api/verticals/{vertical}/terminals/{terminal}/set-transaction-mode
{"mode": "ai_sync", "metadata_file": "filename.json"}

# Start stream
POST /api/rtsp/start
{"rtsp_url": "stream001", "file_path": "video.mp4"}

# Stop stream
POST /api/rtsp/stop
{"rtsp_url": "stream001"}
```

---

## Troubleshooting in 3 Steps

### Problem: Not Working?

**Step 1**: Check the icon
- No 🤖? → Configure AI Sync mode first (⚙️)
- Has 🤖? → Good, AI Sync is configured

**Step 2**: Check the status
- Gray ○? → Click ▶️ to start stream
- Green ●? → Good, streaming

**Step 3**: Check the logs
- No "AI sync" messages? → Check metadata file exists
- See "AI sync" messages? → Good, transactions sending

---

## 5-Second Checklist

- [ ] 🤖 icon visible?
- [ ] ● green dot?
- [ ] RTSP URL shown?
- [ ] Server logs show transactions?
- [ ] Video plays in VLC?

**All yes?** = ✅ **Working perfectly!**

---

## Video + Transaction Sync

```
Video Time:    00:05  00:15  00:32  01:08
               │     │     │     │
Transaction:   TXN1  TXN2  TXN3  TXN12
               │     │     │     │
               └─────┴─────┴─────┴─→ Loops back to 00:00
```

Both video and transactions loop together!

---

## Mode Comparison

| Feature | Random Mode 🔀 | AI Sync Mode 🤖 |
|---------|---------------|-----------------|
| Transaction timing | Random intervals | Synced to video |
| Transaction data | Random from catalog | From AI analysis |
| Video required | Yes | Yes |
| Metadata required | No | Yes |
| Loop behavior | Continuous | Syncs with video loop |
| Best for | Stress testing | Realistic demos |

---

## Configuration Template

```json
{
  "terminal_id": "BA001_Register1",
  "terminal_name": "Register 1",
  "video_file": "banking_video.mp4",
  "rtsp_url": "stream001",
  "transaction_mode": "ai_sync",
  "ai_metadata_file": "banking_video_metadata.json",
  "transaction_control": {
    "target_host": "192.168.1.100",
    "target_port": 8080,
    "protocol": "tcp"
  }
}
```

---

## Error Messages

| Error | Solution |
|-------|----------|
| "No metadata files available" | Process video in Analytics first |
| "Stream failed to start" | Check MediaMTX is running |
| "Failed to load terminal settings" | Check config.json exists |
| "Metadata file not found" | Verify file in analytics_output/metadata/ |

---

## Multi-Terminal Setup Example

```
Register 1: 🤖 AI Sync  → 12 txns in 68s → Loops
Register 2: 🔀 Random   → Random every 5min
ATM 1:      🤖 AI Sync  → 8 txns in 45s → Loops
```

All running simultaneously! Mix and match as needed.

---

## Success Pattern

```
Analytics Page → Process Video → Generate Metadata
                                      ↓
Multi-Vertical → Configure Terminal (⚙️) → AI Sync + Metadata
                                      ↓
                  Start Stream (▶️) → Video + Transactions
                                      ↓
                  Monitor Status → Verify Sync
                                      ↓
                  Deliver to Recorder → Test Complete
```

---

## Support Resources

- **Detailed Guide**: `HOW_TO_START_STREAMS_AND_TRANSACTIONS.md`
- **Quick Start**: `QUICK_START_AI_SYNC.md`
- **Visual Guide**: `VISUAL_WALKTHROUGH.md`
- **Full Documentation**: `AI_SYNC_MULTI_VERTICAL_COMPLETE.md`

---

## Contact/Help

1. Check server console logs
2. Check browser console (F12)
3. Review documentation files
4. Verify all files exist in correct locations

---

**Last Updated**: November 1, 2025  
**Version**: AI Sync v1.0  
**Status**: ✅ Production Ready

---

## Print This Card!

Keep this reference card handy for quick lookups while working with the system.
