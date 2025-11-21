# RTSP Optimization for 32 Concurrent Channels

## Current Bottlenecks

1. **FFmpeg encoding overhead** - Each stream runs separate FFmpeg instance
2. **High bitrate** - Current: 1500-4000kbps per stream = 48-128 Mbps total for 32 streams
3. **CPU-intensive H.264 encoding** - No hardware acceleration enabled
4. **No resource pooling** - Each stream spawns independent process

## Recommended Optimizations

### 1. **Enable Hardware Acceleration (CRITICAL)**

**NVIDIA GPUs (NVENC):**

```python
# Add to ffmpeg command:
'-hwaccel', 'cuda',
'-c:v', 'h264_nvenc',  # Instead of libx264
'-preset', 'p4',  # NVENC preset (p1-p7)
'-rc', 'vbr',
'-cq', '28',
```

**Intel Quick Sync (QSV):**

```python
'-hwaccel', 'qsv',
'-c:v', 'h264_qsv',
'-preset', 'fast',
'-global_quality', '28',
```

**AMD GPUs (AMF):**

```python
'-hwaccel', 'auto',
'-c:v', 'h264_amf',
'-quality', 'balanced',
```

### 2. **Reduce Bitrate & Resolution**

**For 32 streams:**

```python
# Optimal settings per stream
bitrate = 500  # 500kbps = 16 Mbps total
resolution = '640x480'  # Or 854x480
fps = 15  # Half normal framerate
keyframe_interval = 60  # 4-second GOP at 15fps
```

### 3. **MediaMTX Server Optimization**

Update `mediamtx.yml`:

```yaml
# Increase buffer sizes
rtspUDPReadBufferSize: 8388608 # 8MB
writeQueueSize: 4096 # Double default

# Use UDP transport (more efficient)
rtspTransports: [udp, tcp]

# HLS with low latency for web viewing
hls: yes
hlsVariant: lowLatency
hlsPartDuration: 200ms
hlsSegmentDuration: 1s
hlsAlwaysRemux: yes # Keep streams ready

# Enable WebRTC for efficient browser viewing
webrtc: yes
webrtcVariant: lowLatency
```

### 4. **Process Pooling Strategy**

Create stream groups to reduce overhead:

```python
# Group streams by video file
# Share FFmpeg instances when possible
# Use FFmpeg filter_complex for multi-output
```

### 5. **Network Optimization**

```yaml
# MediaMTX config
# Use multicast for same-building viewers
rtspTransports: [multicast, udp, tcp]
multicastIPRange: 239.255.0.0/16

# Enable on-demand streaming
sourceOnDemand: yes
sourceOnDemandCloseAfter: 30s
```

### 6. **CPU Optimization**

**FFmpeg threading:**

```python
'-threads', '2',  # Limit per stream
'-thread_type', 'slice',
```

**OS-level:**

```powershell
# Set process priority
$process.PriorityClass = "BelowNormal"
```

## Recommended Configuration Presets

### Ultra-Low Resource (32+ streams)

```python
PRESET_ULTRA_LOW = {
    'preset': 'ultrafast',
    'bitrate': 400,
    'crf': 30,
    'resolution': '640x360',
    'fps': 12,
    'gop': 48,
    'profile': 'baseline',
    'tune': 'zerolatency',
    'threads': 1,
}
```

### Hardware Accelerated (32 streams)

```python
PRESET_NVENC_32 = {
    'hwaccel': 'cuda',
    'codec': 'h264_nvenc',
    'preset': 'p4',
    'bitrate': 500,
    'rc': 'vbr',
    'cq': 28,
    'resolution': '640x480',
    'fps': 15,
    'gop': 60,
}
```

### Balanced Quality (16-24 streams)

```python
PRESET_BALANCED = {
    'preset': 'veryfast',
    'bitrate': 800,
    'crf': 26,
    'resolution': '854x480',
    'fps': 20,
    'gop': 60,
    'profile': 'main',
    'tune': 'zerolatency',
}
```

## Implementation Priority

1. **Immediate (Must Do):**

   - Enable hardware acceleration
   - Reduce bitrate to 400-600kbps
   - Lower resolution to 640x480 or 854x480
   - Reduce FPS to 15-20

2. **Short Term:**

   - Implement stream presets
   - Add on-demand streaming
   - Optimize MediaMTX buffers

3. **Long Term:**
   - Process pooling
   - Multicast support
   - Load balancing across multiple MediaMTX instances

## Expected Resource Usage

**With Hardware Acceleration:**

- **CPU**: 10-20% (encoding offloaded to GPU)
- **GPU**: 30-50% (shared across all streams)
- **RAM**: 4-6 GB (32 streams × 150MB each)
- **Network**: 16-19 Mbps (32 × 500kbps + overhead)
- **Disk I/O**: Minimal (looping videos from RAM cache)

**Without Hardware Acceleration:**

- **CPU**: 80-100% (bottleneck - won't handle 32 streams)
- **RAM**: 6-8 GB
- **Network**: Same
- Expect dropped frames, stuttering

## Testing Commands

**Check GPU encoding support:**

```powershell
.\ffmpeg.exe -hwaccels
.\ffmpeg.exe -encoders | Select-String "nvenc|qsv|amf"
```

**Test single stream with NVENC:**

```powershell
.\ffmpeg.exe -hwaccel cuda -re -stream_loop -1 -i test.mp4 `
  -c:v h264_nvenc -preset p4 -rc vbr -cq 28 -b:v 500k `
  -c:a aac -b:a 64k -f rtsp rtsp://localhost:8554/test
```

**Monitor resource usage:**

```powershell
Get-Counter '\Process(ffmpeg*)\% Processor Time'
Get-Counter '\GPU Engine(*engtype_3D)\Utilization Percentage'
```
