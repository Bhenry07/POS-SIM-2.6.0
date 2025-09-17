import os
import subprocess
from typing import Dict, Optional, List
from threading import Lock


FFMPEG_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), 'bin/RTSP Helpers/ffmpeg.exe'))
VIDEO_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../videos'))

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
            return [
                {
                    'url': url,
                    'video': info['video'],
                    'running': info['process'].poll() is None
                }
                for url, info in self.streams.items()
            ]

    def start_stream(self, video: str, url: str) -> Dict:
        with self.lock:
            if url in self.streams and self.streams[url]['process'].poll() is None:
                return {'status': 'already_running', 'url': url}
            video_path = os.path.join(VIDEO_DIR, video)
            if not os.path.isfile(video_path):
                return {'status': 'video_not_found', 'video': video}
            # Debug: print ffmpeg path and existence
            print("FFMPEG_PATH:", FFMPEG_PATH)
            print("Exists:", os.path.isfile(FFMPEG_PATH))
            # Use bundled ffmpeg.exe
            ffmpeg_cmd = [
                FFMPEG_PATH, '-stream_loop', '-1', '-re', '-i', video_path,
                '-c', 'copy', '-f', 'rtsp', '-rtsp_flags', 'listen', url
            ]  # '-stream_loop -1' means repeat forever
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
