# RTSP 32-Channel Optimization - Quick Start Guide

## Current Status

- ✅ **5 Preset Configurations** created in `data/rtsp_presets.json`
- ✅ **Hardware Acceleration Support** added to `rtsp_streamer.py`
- ✅ **API Endpoints** added for preset management
- ✅ **Detection Script** created: `check_rtsp_hardware.py`

## Quick Start (3 Steps)

### Step 1: Check Hardware Capabilities

```powershell
python check_rtsp_hardware.py
```

This will detect:

- NVENC (NVIDIA GPU)
- QSV (Intel Quick Sync)
- AMF (AMD GPU)
- Recommend optimal preset

### Step 2: Test NVENC (if available)

```powershell
python check_rtsp_hardware.py --test-nvenc
```

### Step 3: Apply Recommended Preset

```powershell
# Auto-apply recommended preset
python check_rtsp_hardware.py --apply

# OR manually via API
curl -X POST "http://127.0.0.1:8000/api/rtsp/presets/apply?preset_name=nvenc_32streams"
```

## Available Presets

### 1. nvenc_32streams (RECOMMENDED for NVIDIA GPUs)

- **Target**: 32 concurrent streams
- **Hardware**: NVIDIA GPU with NVENC encoder
- **Bitrate**: 500 kbps per stream (16 Mbps total)
- **Resolution**: 640x480 @ 15fps
- **Expected CPU**: 10-20% total (0.5-1% per stream)
- **Expected GPU**: 30-50%

### 2. qsv_32streams (RECOMMENDED for Intel CPUs)

- **Target**: 32 concurrent streams
- **Hardware**: Intel CPU with Quick Sync Video (iGPU)
- **Bitrate**: 500 kbps per stream (16 Mbps total)
- **Resolution**: 640x480 @ 15fps
- **Expected CPU**: 15-25% total

### 3. ultra_low_32streams (CPU-only fallback)

- **Target**: 32 concurrent streams
- **Hardware**: Software encoding only
- **Bitrate**: 400 kbps per stream (12.8 Mbps total)
- **Resolution**: 640x360 @ 12fps
- **Expected CPU**: 60-80% total (2-3% per stream)
- ⚠️ **WARNING**: High CPU usage, may struggle with 32 streams

### 4. balanced_24streams

- **Target**: 16-24 concurrent streams
- **Bitrate**: 800 kbps per stream
- **Resolution**: 854x480 @ 20fps
- **Expected CPU**: 3-5% per stream

### 5. quality_16streams

- **Target**: 8-16 concurrent streams
- **Bitrate**: 1500 kbps per stream
- **Resolution**: 1280x720 @ 30fps
- **Expected CPU**: 5-8% per stream

## API Endpoints

### Get Hardware Info

```bash
GET http://127.0.0.1:8000/api/rtsp/hardware
```

Returns:

```json
{
  "support": {
    "nvenc": true,
    "qsv": false,
    "amf": false,
    "cuda": true
  },
  "recommended_preset": "nvenc_32streams"
}
```

### List Available Presets

```bash
GET http://127.0.0.1:8000/api/rtsp/presets
```

### Apply Preset

```bash
POST http://127.0.0.1:8000/api/rtsp/presets/apply?preset_name=nvenc_32streams
```

### Get Current Settings

```bash
GET http://127.0.0.1:8000/api/rtsp/settings
```

### Save Custom Settings

```bash
POST http://127.0.0.1:8000/api/rtsp/settings
Content-Type: application/json

{
  "hwaccel": "cuda",
  "codec": "h264_nvenc",
  "nvenc_preset": "p4",
  "bitrate": 500,
  "resolution": "640x480",
  "fps": 15
}
```

## Testing 32 Concurrent Streams

### Start Multiple Streams

```python
import requests

for i in range(1, 33):
    requests.post(
        'http://127.0.0.1:8000/api/rtsp/streams/start',
        params={
            'video': 'your_video.mp4',
            'url': f'rtsp://127.0.0.1:8554/stream{i}'
        }
    )
```

### Monitor Resource Usage

```powershell
# CPU and Memory
Get-Process -Name ffmpeg | Select-Object CPU, WorkingSet64

# GPU (NVIDIA)
nvidia-smi dmon -c 10 -s u

# Network bandwidth
Get-NetAdapterStatistics
```

## Performance Expectations

### With NVENC (nvenc_32streams)

- **32 streams**: 10-20% CPU, 30-50% GPU, 16 Mbps network
- **Per stream**: 0.5-1% CPU, ~1% GPU, 500 kbps

### With QSV (qsv_32streams)

- **32 streams**: 15-25% CPU, 40-60% iGPU, 16 Mbps network
- **Per stream**: 0.5-1% CPU, ~1.5% iGPU, 500 kbps

### Software Only (ultra_low_32streams)

- **32 streams**: 60-80% CPU, 12.8 Mbps network
- **Per stream**: 2-3% CPU, 400 kbps
- ⚠️ May cause stuttering/frame drops at 32 streams

## Troubleshooting

### NVENC Error: "Cannot load nvcuda.dll"

- Install latest NVIDIA drivers
- Restart system after driver installation

### NVENC Error: "No capable devices found"

- GPU doesn't support NVENC (check GPU specs)
- Try QSV if Intel CPU with iGPU

### High CPU Usage Even with NVENC

- Check FFmpeg command includes `-hwaccel cuda` and `-c:v h264_nvenc`
- Verify preset applied: `GET /api/rtsp/settings`
- Test NVENC: `python check_rtsp_hardware.py --test-nvenc`

### Streams Stuttering/Frame Drops

- Reduce concurrent stream count
- Lower bitrate (300-400 kbps)
- Reduce FPS (10-12 fps)
- Check network bandwidth

### Out of Memory Error

- Reduce buffer sizes: `bufsize: 800` (from 1000)
- Lower resolution: 480x360 (from 640x480)
- Restart streams in batches

## MediaMTX Optimization (Optional)

Edit `app/services/bin/RTSP Helpers/mediamtx.yml`:

```yaml
# Increase buffer sizes for 32 streams
writeQueueSize: 4096
rtspUDPReadBufferSize: 16777216 # 16MB

# Enable on-demand streaming to reduce idle resource usage
paths:
  all:
    sourceOnDemand: yes
    sourceOnDemandStartTimeout: 10s
    sourceOnDemandCloseAfter: 10s

# HLS optimization
hlsAlwaysRemux: yes
hlsSegmentCount: 5
hlsSegmentDuration: 1s
```

Restart MediaMTX after changes.

## Next Steps

1. ✅ **Run hardware detection**: `python check_rtsp_hardware.py`
2. ✅ **Apply recommended preset**: `python check_rtsp_hardware.py --apply`
3. ⏳ **Test with 4 streams first**, monitor resources
4. ⏳ **Scale to 8, 16, 24, 32 streams** gradually
5. ⏳ **Optimize MediaMTX config** if needed
6. ⏳ **Monitor and tune** based on actual performance

## Files Modified/Created

- ✅ `data/rtsp_presets.json` - 5 preset configurations
- ✅ `app/services/rtsp_streamer.py` - Hardware acceleration support
- ✅ `app/routers/rtsp.py` - New API endpoints
- ✅ `check_rtsp_hardware.py` - Detection and testing script
- ✅ `RTSP_32_CHANNEL_QUICKSTART.md` - This guide
- ✅ `RTSP_OPTIMIZATION_32_CHANNELS.md` - Detailed technical guide

## Support

If you encounter issues:

1. Check `check_rtsp_hardware.py` output for hardware support
2. Test NVENC: `python check_rtsp_hardware.py --test-nvenc`
3. Review FFmpeg stderr logs (printed during stream start)
4. Monitor resource usage during gradual scaling
5. Consult `RTSP_OPTIMIZATION_32_CHANNELS.md` for detailed troubleshooting
