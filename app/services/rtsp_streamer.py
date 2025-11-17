import os
import subprocess
import json
from typing import Dict, List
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

    def list_videos(self) -> List[str]:
        return [f for f in os.listdir(VIDEO_DIR) if os.path.isfile(os.path.join(VIDEO_DIR, f))]

    def list_streams(self) -> List[Dict]:
        with self.lock:
            # Create a copy of items to avoid modification during iteration
            streams_items = list(self.streams.items())
            streams = []
            dead_streams = []
            
            # First pass: check all streams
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
            
            # Second pass: clean up dead streams
            for url in dead_streams:
                if url in self.streams:
                    del self.streams[url]
                    
            return streams

    def start_stream(self, video: str, url: str) -> Dict:
        with self.lock:
            if url in self.streams and self.streams[url]['process'].poll() is None:
                return {'status': 'already_running', 'url': url}
            # Accept absolute paths or filenames inside VIDEO_DIR
            video_path = video
            if not os.path.isabs(video_path):
                video_path = os.path.join(VIDEO_DIR, video)
            if not os.path.isfile(video_path):
                return {'status': 'video_not_found', 'video': video}
            # Debug: print ffmpeg path and existence
            print("FFMPEG_PATH:", FFMPEG_PATH)
            print("Exists:", os.path.isfile(FFMPEG_PATH))
            
            # Use provided URL as-is - can be localhost or machine IP
            publish_url = url
            
            # Build ffmpeg command with current settings
            ffmpeg_cmd = self.build_ffmpeg_cmd(video_path, publish_url)
            
            proc = subprocess.Popen(ffmpeg_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            # Print ffmpeg stderr in real time
            import threading
            def log_ffmpeg():
                for line in proc.stderr:
                    print(f"[ffmpeg][{url}]", line.rstrip())
            threading.Thread(target=log_ffmpeg, daemon=True).start()
            self.streams[url] = {'process': proc, 'video': video, 'ffmpeg_cmd': ffmpeg_cmd}
            return {'status': 'started', 'url': url, 'video': video}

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

    def build_ffmpeg_cmd(self, video_path: str, publish_url: str) -> List[str]:
        """Build ffmpeg command with current settings"""
        s = self.settings
        
        return [
            FFMPEG_PATH,
            '-re',  # Read input at native frame rate
            '-stream_loop', '-1',  # Loop forever
            '-fflags', '+genpts',  # Generate presentation timestamps
            '-i', video_path,
            # Video encoding settings
            '-c:v', 'libx264',
            '-preset', s.get('preset', 'fast'),
            '-crf', str(s.get('crf', 23)),
            '-tune', s.get('tune', 'film'),
            '-g', str(s.get('gop', 60)),
            '-keyint_min', '30',
            '-sc_threshold', '0',
            '-b:v', f"{s.get('bitrate', 4000)}k",
            '-maxrate', f"{s.get('maxrate', 4500)}k",
            '-bufsize', f"{s.get('bufsize', 8000)}k",
            '-pix_fmt', 'yuv420p',
            '-profile:v', s.get('profile', 'high'),
            '-level', '4.1',
            '-movflags', '+faststart',
            '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2',
            # Audio encoding settings
            '-c:a', s.get('audio_codec', 'aac'),
            '-b:a', f"{s.get('audio_bitrate', 128)}k",
            '-ar', str(s.get('sample_rate', 44100)),
            # RTSP output settings
            '-f', 'rtsp',
            '-rtsp_transport', s.get('rtsp_transport', 'tcp'),
            '-muxdelay', str(s.get('muxdelay', 0.1)),
            publish_url
        ]

rtsp_manager = RTSPStreamManager()
