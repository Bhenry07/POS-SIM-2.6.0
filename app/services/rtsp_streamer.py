import os
import subprocess
import json
from typing import Dict, List, Optional
from threading import Lock


def get_base_dir():
    """Get the base directory for the application"""
    import sys
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        base = os.getcwd()
        if '_internal' in os.listdir():
            # PyInstaller puts files under _internal
            return os.path.join(base, '_internal')
        return base
    else:
        # Running as script
        return os.path.abspath(os.path.join(os.path.dirname(__file__), '../..',))

# Use internal path for bundled ffmpeg.exe
FFMPEG_PATH = os.path.join(get_base_dir(), 'app/services/bin/RTSP Helpers/ffmpeg.exe')
VIDEO_DIR = os.path.join(get_base_dir(), 'videos')

# Ensure video directory exists
os.makedirs(VIDEO_DIR, exist_ok=True)

# Settings file path
SETTINGS_FILE = os.path.join(get_base_dir(), 'data', 'rtsp_settings.json')
PRESETS_FILE = os.path.join(get_base_dir(), 'data', 'rtsp_presets.json')

# Default settings - Balanced preset (8-10 streams on i7-12700K)
DEFAULT_SETTINGS = {
    'preset': 'fast',
    'bitrate': 1500,
    'crf': 23,
    'tune': 'film',
    'profile': 'high',
    'gop': 60,
    'maxrate': 1800,
    'bufsize': 3000,
    'muxdelay': 0.1,
    'rtsp_transport': 'tcp',
    'audio_codec': 'aac',
    'audio_bitrate': 128,
    'sample_rate': 44100
}

class RTSPStreamManager:
    def __init__(self):
        self.streams: Dict[str, Dict] = {}  # {url: {process, video, ffmpeg_cmd}}
        self.lock = Lock()
        self.settings = self.load_settings()
        self.presets = self.load_presets()
        self.hwaccel_support = self.detect_hardware_acceleration()

    def list_videos(self) -> List[str]:
        return [f for f in os.listdir(VIDEO_DIR) if os.path.isfile(os.path.join(VIDEO_DIR, f))]

    def list_streams(self) -> List[Dict]:
        # Get a copy of streams with lock held briefly
        with self.lock:
            streams_items = list(self.streams.items())
        
        # Check process status outside the lock
        streams = []
        dead_streams = []
        
        for url, info in streams_items:
            running = info['process'].poll() is None
            if not running:
                dead_streams.append(url)
            else:
                streams.append({
                    'url': url,
                    'video': info['video'],
                    'running': True
                })
        
        # Clean up dead streams (lock only during deletion)
        if dead_streams:
            with self.lock:
                for url in dead_streams:
                    if url in self.streams:
                        del self.streams[url]
                    
        return streams

    def start_stream(self, video: str, url: str) -> Dict:
        print(f"\n[START_STREAM] Called for URL: {url}")
        
        # Check if already running (quick check with lock)
        with self.lock:
            print(f"[START_STREAM] Current stream count: {len(self.streams)}")
            if url in self.streams and self.streams[url]['process'].poll() is None:
                print(f"[START_STREAM] {url} already running")
                return {'status': 'already_running', 'url': url}
        
        # Kill any orphaned ffmpeg processes publishing to this URL (outside lock)
        self._kill_orphaned_streams(url)
        
        # Validate video path (outside lock)
        video_path = video
        if not os.path.isabs(video_path):
            video_path = os.path.join(VIDEO_DIR, video)
        if not os.path.isfile(video_path):
            return {'status': 'video_not_found', 'video': video}
        
        # Detect video codec to apply appropriate filters
        import subprocess
        try:
            probe_cmd = [
                str(FFPROBE_PATH),
                '-v', 'error',
                '-select_streams', 'v:0',
                '-show_entries', 'stream=codec_name',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                str(video_path)
            ]
            result = subprocess.run(probe_cmd, capture_output=True, text=True, timeout=10, creationflags=subprocess.CREATE_NO_WINDOW)
            video_codec = result.stdout.strip().lower()
        except:
            video_codec = 'unknown'
        
        # Use provided URL as-is - can be localhost or machine IP
        publish_url = url
        
        # Stream copy with network optimization - no re-encoding, optimized for smooth streaming
        ffmpeg_cmd = [
            str(FFMPEG_PATH),
            # Input optimization - enhanced for looping
            '-fflags', '+genpts+igndts+discardcorrupt',  # Generate PTS, ignore DTS, discard corrupt packets
            '-analyzeduration', '5000000',  # 5 seconds to analyze input
            '-probesize', '10000000',  # 10MB probe size (better GOP detection)
            '-avoid_negative_ts', 'make_zero',  # Fix negative timestamps at loop point
            '-re',  # Read input at native frame rate
            '-stream_loop', '-1',  # Loop indefinitely
            '-i', str(video_path),
            
            # Video codec (stream copy with codec-specific filters)
            '-c:v', 'copy',
        ]
        
        # Add H.264-specific bitstream filter only for H.264
        if video_codec == 'h264':
            ffmpeg_cmd.extend(['-bsf:v', 'h264_mp4toannexb'])
        
        # Continue with common flags
        ffmpeg_cmd.extend([
            '-copyts',  # Copy timestamps
            '-start_at_zero',  # Start timestamps at zero
            '-vsync', 'cfr',  # Constant frame rate output
            
            # Audio handling (copy if exists, don't fail if missing)
            '-c:a', 'copy',
            '-ignore_unknown',  # Don't fail on unknown streams
            
            # RTSP output optimization
            '-f', 'rtsp',
            '-rtsp_transport', 'tcp',  # TCP is more reliable than UDP
            '-tcp_nodelay', '1',  # Disable Nagle's algorithm for lower latency
            '-max_delay', '500000',  # Max 500ms muxing delay
            '-max_interleave_delta', '0',  # Minimize interleaving delay
            
            # Network buffering
            '-buffer_size', '2097152',  # 2MB buffer for network smoothing
            '-pkt_size', '1316',  # Optimal packet size for most networks (MTU - headers)
            
            # Flags for smooth streaming
            '-flags', 'low_delay',  # Low latency mode
            '-fflags', 'nobuffer',  # Reduce internal buffering
            '-strict', '-2',  # Allow experimental features if needed
            
            publish_url
        ])
        
        # Debug: Print the command (outside lock)
        print(f"\n{'='*80}")
        print(f"Starting RTSP stream: {url}")
        print(f"Video: {video_path}")
        print(f"Command: {' '.join(ffmpeg_cmd)}")
        print(f"{'='*80}\n")
        
        # Start ffmpeg process WITHOUT PIPES to avoid Windows handle limits (outside lock)
        from pathlib import Path
        log_dir = Path("Logs/RTSP Logs")
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # Create unique log file for this stream
        stream_name = url.split('/')[-1]
        stream_log = log_dir / f"{stream_name}.log"
        
        try:
            # Use CREATE_NO_WINDOW flag on Windows and redirect output to files
            import sys
            if sys.platform == 'win32':
                import subprocess
                CREATE_NO_WINDOW = 0x08000000
                with open(stream_log, 'w', encoding='utf-8') as log_f:
                    proc = subprocess.Popen(
                        ffmpeg_cmd,
                        stdout=log_f,
                        stderr=subprocess.STDOUT,  # Redirect stderr to stdout
                        text=True,
                        creationflags=CREATE_NO_WINDOW
                    )
            else:
                with open(stream_log, 'w', encoding='utf-8') as log_f:
                    proc = subprocess.Popen(
                        ffmpeg_cmd,
                        stdout=log_f,
                        stderr=subprocess.STDOUT,
                        text=True
                    )
            print(f"Started ffmpeg for {url}, logging to {stream_log}")
        except Exception as e:
            print(f"ERROR: Failed to start ffmpeg process: {e}")
            import traceback
            traceback.print_exc()
            return {'status': 'failed_to_start', 'error': str(e), 'video': video}
        
        # Only hold lock when updating the streams dictionary
        with self.lock:
            self.streams[url] = {'process': proc, 'video': video, 'ffmpeg_cmd': ffmpeg_cmd}
            stream_count = len(self.streams)
        
        print(f"✓ Stream started successfully: {url}")
        print(f"[START_STREAM] Total active streams: {stream_count}")
        return {'status': 'started', 'url': url, 'video': video}
    
    def _kill_orphaned_streams(self, url: str):
        """Kill any ffmpeg processes that might be streaming to this URL but aren't tracked"""
        import psutil
        try:
            # Only kill if we have a process tracked for this URL but it's dead
            if url in self.streams:
                tracked_proc = self.streams[url]['process']
                if tracked_proc.poll() is not None:
                    # Our tracked process is dead, safe to clean up any orphans
                    print(f"Tracked process for {url} is dead, cleaning up orphans")
                    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                        try:
                            if proc.info['name'] and 'ffmpeg' in proc.info['name'].lower():
                                cmdline = proc.info.get('cmdline', [])
                                if cmdline and url in ' '.join(cmdline):
                                    print(f"Killing orphaned ffmpeg process {proc.info['pid']} for {url}")
                                    proc.kill()
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                else:
                    # Tracked process is still running, don't kill anything
                    print(f"Tracked process for {url} is still running, skipping orphan cleanup")
            # If no tracked process exists for this URL, skip cleanup entirely
            # This prevents killing legitimate processes when starting many streams in parallel
        except Exception as e:
            print(f"Error killing orphaned streams: {e}")

    def stop_stream(self, url: str) -> Dict:
        with self.lock:
            if url not in self.streams:
                return {'status': 'not_found', 'url': url}
            proc = self.streams[url]['process']
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
            del self.streams[url]
            return {'status': 'stopped', 'url': url}

    def load_settings(self) -> Dict:
        """Load settings from file or return defaults"""
        try:
            if os.path.exists(SETTINGS_FILE):
                with open(SETTINGS_FILE, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Failed to load settings: {e}")
        return DEFAULT_SETTINGS.copy()

    def save_settings(self, settings: Dict) -> None:
        """Save settings to file"""
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        with open(SETTINGS_FILE, 'w') as f:
            json.dump(settings, f, indent=2)
        self.settings = settings

    def get_settings(self) -> Dict:
        """Get current settings"""
        return self.settings.copy()

    def load_presets(self) -> Dict:
        """Load preset configurations"""
        try:
            if os.path.exists(PRESETS_FILE):
                with open(PRESETS_FILE, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Failed to load presets: {e}")
        return {}

    def get_presets(self) -> Dict:
        """Get available preset configurations"""
        return self.presets.copy()

    def apply_preset(self, preset_name: str) -> Dict:
        """Apply a preset configuration"""
        if preset_name not in self.presets:
            return {'status': 'error', 'message': f'Preset "{preset_name}" not found'}
        
        preset = self.presets[preset_name].copy()
        # Remove documentation fields
        for key in ['name', 'description', 'expected_cpu_per_stream', 'expected_bandwidth_per_stream', 
                    'total_32_streams', 'total_24_streams', 'total_16_streams', 'expected_gpu_usage']:
            preset.pop(key, None)
        
        self.save_settings(preset)
        return {'status': 'success', 'preset': preset_name, 'settings': preset}

    def detect_hardware_acceleration(self) -> Dict:
        """Detect available hardware acceleration methods"""
        support = {
            'nvenc': False,
            'qsv': False,
            'amf': False,
            'cuda': False
        }
        
        try:
            # Check for NVENC (NVIDIA)
            result = subprocess.run(
                [FFMPEG_PATH, '-encoders'],
                capture_output=True,
                text=True,
                timeout=5
            )
            encoders = result.stdout
            support['nvenc'] = 'h264_nvenc' in encoders
            support['qsv'] = 'h264_qsv' in encoders
            support['amf'] = 'h264_amf' in encoders
            
            # Check for CUDA hwaccel
            result = subprocess.run(
                [FFMPEG_PATH, '-hwaccels'],
                capture_output=True,
                text=True,
                timeout=5
            )
            hwaccels = result.stdout
            support['cuda'] = 'cuda' in hwaccels
            
        except Exception as e:
            print(f"Failed to detect hardware acceleration: {e}")
        
        return support

    def get_hardware_info(self) -> Dict:
        """Get hardware acceleration capabilities"""
        return {
            'support': self.hwaccel_support,
            'recommended_preset': self.get_recommended_preset()
        }

    def get_recommended_preset(self) -> str:
        """Get recommended preset based on hardware"""
        if self.hwaccel_support.get('nvenc') and self.hwaccel_support.get('cuda'):
            return 'nvenc_32streams'
        elif self.hwaccel_support.get('qsv'):
            return 'qsv_32streams'
        else:
            return 'ultra_low_32streams'

    def build_ffmpeg_cmd(self, video_path: str, publish_url: str) -> List[str]:
        """Build ffmpeg command with current settings and hardware acceleration"""
        s = self.settings
        cmd = [FFMPEG_PATH]
        
        # Hardware acceleration input (if configured)
        if 'hwaccel' in s:
            cmd.extend(['-hwaccel', s['hwaccel']])
            if 'hwaccel_device' in s:
                cmd.extend(['-hwaccel_device', s['hwaccel_device']])
        
        # Input settings
        cmd.extend([
            '-re',  # Read input at native frame rate
            '-stream_loop', '-1',  # Loop forever
            '-fflags', '+genpts',  # Generate presentation timestamps
            '-i', video_path
        ])
        
        # Video codec and encoding settings
        codec = s.get('codec', 'libx264')
        cmd.extend(['-c:v', codec])
        
        # NVENC-specific settings
        if codec == 'h264_nvenc':
            if 'nvenc_preset' in s:
                cmd.extend(['-preset', s['nvenc_preset']])
            if 'rc_mode' in s:
                cmd.extend(['-rc', s['rc_mode']])
            if 'cq' in s:
                cmd.extend(['-cq', str(s['cq'])])
        # QSV-specific settings
        elif codec == 'h264_qsv':
            if 'qsv_preset' in s:
                cmd.extend(['-preset', s['qsv_preset']])
            if 'global_quality' in s:
                cmd.extend(['-global_quality', str(s['global_quality'])])
        # Software encoding (libx264)
        else:
            if 'preset' in s:
                cmd.extend(['-preset', s['preset']])
            if 'crf' in s:
                cmd.extend(['-crf', str(s['crf'])])
            if 'tune' in s:
                cmd.extend(['-tune', s['tune']])
        
        # Common video settings
        cmd.extend([
            '-g', str(s.get('gop', 60)),
            '-keyint_min', '30',
            '-sc_threshold', '0',
            '-b:v', f"{s.get('bitrate', 1500)}k",
            '-maxrate', f"{s.get('maxrate', 1800)}k",
            '-bufsize', f"{s.get('bufsize', 3000)}k",
            '-pix_fmt', 'yuv420p'
        ])
        
        # Profile and level (if specified)
        if 'profile' in s:
            cmd.extend(['-profile:v', s['profile']])
        if 'level' in s:
            cmd.extend(['-level', str(s['level'])])
        
        # Video filters (resolution, FPS)
        vf_parts = []
        if 'resolution' in s:
            vf_parts.append(f"scale={s['resolution']}")
        else:
            vf_parts.append('scale=trunc(iw/2)*2:trunc(ih/2)*2')
        
        if 'fps' in s:
            vf_parts.append(f"fps={s['fps']}")
        
        if vf_parts:
            cmd.extend(['-vf', ','.join(vf_parts)])
        
        cmd.append('-movflags')
        cmd.append('+faststart')
        
        # Audio encoding settings
        cmd.extend([
            '-c:a', s.get('audio_codec', 'aac'),
            '-b:a', f"{s.get('audio_bitrate', 128)}k",
            '-ar', str(s.get('sample_rate', 44100))
        ])
        
        # RTSP output settings
        cmd.extend([
            '-f', 'rtsp',
            '-rtsp_transport', s.get('rtsp_transport', 'tcp'),
            '-muxdelay', str(s.get('muxdelay', 0.1)),
            publish_url
        ])
        
        return cmd

rtsp_manager = RTSPStreamManager()
