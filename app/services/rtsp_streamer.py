import os
import subprocess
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

class RTSPStreamManager:
    def __init__(self):
        self.streams: Dict[str, Dict] = {}  # {url: {process, video, ffmpeg_cmd}}
        self.lock = Lock()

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
            
            # Simple copy of streams without re-encoding
            ffmpeg_cmd = [
                FFMPEG_PATH,
                '-re',  # Read input at native frame rate
                '-stream_loop', '-1',  # Loop forever
                '-i', video_path,
                '-c', 'copy',  # Copy both video and audio without re-encoding
                '-f', 'rtsp',
                '-rtsp_transport', 'tcp',
                publish_url
            ]  # Re-encode for better RTSP compatibility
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

rtsp_manager = RTSPStreamManager()
