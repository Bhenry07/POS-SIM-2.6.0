"""
Video Converter for Edit-Safe Formats
Production utility for converting surveillance footage to editor-friendly formats
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import queue
import subprocess
import json
import os
import sys
import re
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Tuple
import time

# ============================================================================
# CONVERSION PRESETS
# ============================================================================

PRESETS = {
    "ProRes LT (Editing)": {
        "codec": "prores_ks",
        "profile": "1",  # LT
        "pix_fmt": "yuv422p10le",
        "container": ".mov",
        "threads": "0",  # Auto-detect all CPU cores
        "description": "ProRes LT - Large files, maximum reliability for NLEs (MOV format)"
    },
    "High Quality H.264 (RTSP Optimized)": {
        "codec": "libx264",
        "profile": "high",
        "level": "4.1",
        "pix_fmt": "yuv420p",
        "crf": "18",  # High quality (lower = better, 18 is visually lossless)
        "preset": "faster",  # Changed from "slow" to "faster" for speed
        "gop": "30",  # 1 second at 30fps - good for seeking
        "keyint": "30",
        "bf": "2",  # Minimal B-frames
        "refs": "3",  # Reference frames
        "threads": "0",  # Auto-detect all CPU cores
        "container": ".mp4",
        "description": "High quality H.264 optimized for smooth RTSP streaming (MP4 format)"
    },
    "Fast H.264 (Compact)": {
        "codec": "libx264",
        "profile": "main",
        "level": "4.0",
        "pix_fmt": "yuv420p",
        "crf": "23",  # Standard quality
        "preset": "veryfast",  # Changed from "medium" to "veryfast"
        "gop": "60",  # 2 seconds at 30fps
        "keyint": "60",
        "bf": "0",  # No B-frames for max compatibility
        "threads": "0",  # Auto-detect all CPU cores
        "container": ".mp4",
        "description": "Balanced quality and file size for general use (MP4 format)"
    },
    "NVIDIA GPU H.264 (Fastest)": {
        "codec": "h264_nvenc",
        "profile": "high",
        "pix_fmt": "yuv420p",
        "crf": "18",
        "preset": "p4",  # p1=fastest to p7=slowest
        "gop": "30",
        "bf": "2",
        "container": ".mp4",
        "hwaccel": "cuda",
        "description": "GPU-accelerated H.264 encoding (requires NVIDIA GPU) - FASTEST!"
    }
}

VIDEO_EXTENSIONS = {'.mp4', '.mov', '.mkv', '.avi', '.m4v', '.ts', '.MP4', '.MOV', '.MKV', '.AVI', '.M4V', '.TS'}

# ============================================================================
# JOB DATA STRUCTURE
# ============================================================================

class ConversionJob:
    """Represents a single video conversion job"""
    
    STATUS_QUEUED = "Queued"
    STATUS_RUNNING = "Running"
    STATUS_DONE = "Done"
    STATUS_FAILED = "Failed"
    STATUS_CANCELED = "Canceled"
    
    def __init__(self, input_path: str, output_path: str, preset: str, fps: Optional[float] = None):
        self.input_path = input_path
        self.output_path = output_path
        self.preset = preset
        self.fps = fps
        self.status = self.STATUS_QUEUED
        self.progress = 0.0
        self.duration = 0.0
        self.error_message = ""
        self.start_time = None
        self.end_time = None
        self.process = None
        
    def get_estimated_time_remaining(self, current_time: float) -> Optional[float]:
        """Calculate ETA for this job based on current progress"""
        if not self.start_time or self.progress <= 0:
            return None
        
        elapsed = current_time - self.start_time
        if self.progress >= 99.9:
            return 0.0
        
        rate = self.progress / elapsed
        if rate <= 0:
            return None
        
        remaining_progress = 100.0 - self.progress
        return remaining_progress / rate

# ============================================================================
# FFMPEG WRAPPER
# ============================================================================

class FFmpegWrapper:
    """Handles FFmpeg and FFprobe operations"""
    
    def __init__(self, ffmpeg_path: str, ffprobe_path: str):
        self.ffmpeg_path = ffmpeg_path
        self.ffprobe_path = ffprobe_path
        
    def validate_paths(self) -> Tuple[bool, str]:
        """Validate FFmpeg and FFprobe executables exist"""
        if not os.path.isfile(self.ffmpeg_path):
            return False, f"FFmpeg not found at: {self.ffmpeg_path}"
        
        if not os.path.isfile(self.ffprobe_path):
            return False, f"FFprobe not found at: {self.ffprobe_path}"
        
        return True, "Paths validated"
    
    def get_video_info(self, video_path: str) -> Dict:
        """Extract video duration and FPS using FFprobe"""
        try:
            cmd = [
                self.ffprobe_path,
                '-v', 'error',
                '-select_streams', 'v:0',
                '-show_entries', 'stream=duration,r_frame_rate,width,height',
                '-show_entries', 'format=duration',
                '-of', 'json',
                video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, creationflags=subprocess.CREATE_NO_WINDOW)
            
            if result.returncode != 0:
                return {"error": result.stderr}
            
            data = json.loads(result.stdout)
            
            info = {}
            
            # Get duration (try stream first, then format)
            if 'streams' in data and len(data['streams']) > 0:
                stream = data['streams'][0]
                if 'duration' in stream:
                    info['duration'] = float(stream['duration'])
                
                # Parse frame rate
                if 'r_frame_rate' in stream:
                    fps_parts = stream['r_frame_rate'].split('/')
                    if len(fps_parts) == 2:
                        num, den = float(fps_parts[0]), float(fps_parts[1])
                        if den > 0:
                            info['fps'] = num / den
                
                if 'width' in stream:
                    info['width'] = stream['width']
                if 'height' in stream:
                    info['height'] = stream['height']
            
            # Fallback to format duration
            if 'duration' not in info and 'format' in data and 'duration' in data['format']:
                info['duration'] = float(data['format']['duration'])
            
            return info
            
        except Exception as e:
            return {"error": str(e)}
    
    def build_conversion_command(self, job: ConversionJob) -> List[str]:
        """Build FFmpeg command for conversion"""
        preset_config = PRESETS[job.preset]
        
        cmd = [
            self.ffmpeg_path,
        ]
        
        # Hardware acceleration (if specified)
        if 'hwaccel' in preset_config:
            cmd.extend(['-hwaccel', preset_config['hwaccel']])
        
        cmd.extend([
            '-i', job.input_path,
            '-y',  # Overwrite output
            '-hide_banner',
            '-stats',
            '-loglevel', 'info'
        ])
        
        # Multi-threading
        if 'threads' in preset_config:
            cmd.extend(['-threads', preset_config['threads']])
        
        # Video codec
        cmd.extend(['-c:v', preset_config['codec']])
        
        # Codec-specific settings
        if preset_config['codec'] == 'prores_ks':
            cmd.extend(['-profile:v', preset_config['profile']])
            cmd.extend(['-pix_fmt', preset_config['pix_fmt']])
            cmd.extend(['-vendor', 'apl0'])
        elif preset_config['codec'] == 'h264_nvenc':
            # NVIDIA GPU encoding
            cmd.extend(['-preset', preset_config['preset']])
            cmd.extend(['-profile:v', preset_config['profile']])
            cmd.extend(['-cq', preset_config['crf']])  # nvenc uses -cq instead of -crf
            cmd.extend(['-g', preset_config['gop']])
            cmd.extend(['-bf', preset_config['bf']])
            cmd.extend(['-pix_fmt', preset_config['pix_fmt']])
            cmd.extend(['-movflags', '+faststart'])
        elif preset_config['codec'] == 'libx264':
            cmd.extend(['-profile:v', preset_config['profile']])
            cmd.extend(['-level', preset_config['level']])
            cmd.extend(['-pix_fmt', preset_config['pix_fmt']])
            cmd.extend(['-g', preset_config['gop']])
            cmd.extend(['-keyint_min', preset_config['keyint']])
            cmd.extend(['-bf', preset_config['bf']])
            if 'refs' in preset_config:
                cmd.extend(['-refs', preset_config['refs']])
            cmd.extend(['-preset', preset_config['preset']])
            cmd.extend(['-crf', preset_config['crf']])
            cmd.extend(['-movflags', '+faststart'])  # Enable fast start for streaming
            cmd.extend(['-x264-params', 'nal-hrd=cbr'])  # Constant bitrate mode for smooth streaming
        
        # Frame rate
        if job.fps:
            cmd.extend(['-r', str(job.fps)])
        
        # Audio: copy if possible
        cmd.extend(['-c:a', 'aac', '-b:a', '192k'])
        
        # Output
        cmd.append(job.output_path)
        
        return cmd

# ============================================================================
# CONVERSION WORKER
# ============================================================================

class ConversionWorker:
    """Background worker that processes conversion jobs"""
    
    def __init__(self, ffmpeg: FFmpegWrapper, job_queue: queue.Queue, callback_queue: queue.Queue):
        self.ffmpeg = ffmpeg
        self.job_queue = job_queue
        self.callback_queue = callback_queue
        self.running = False
        self.paused = False
        self.current_job = None
        self.thread = None
        
    def start(self):
        """Start the worker thread"""
        if self.thread and self.thread.is_alive():
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._worker_loop, daemon=True)
        self.thread.start()
    
    def pause(self):
        """Pause processing"""
        self.paused = True
        self._send_callback("worker_paused", {})
    
    def resume(self):
        """Resume processing"""
        self.paused = False
        self._send_callback("worker_resumed", {})
    
    def stop(self):
        """Stop the worker"""
        self.running = False
        self.cancel_current()
    
    def cancel_current(self):
        """Cancel the currently running job"""
        if self.current_job and self.current_job.process:
            try:
                self.current_job.process.terminate()
                self.current_job.status = ConversionJob.STATUS_CANCELED
                self._send_callback("job_canceled", {"job": self.current_job})
            except:
                pass
    
    def _worker_loop(self):
        """Main worker loop"""
        while self.running:
            # Wait if paused
            if self.paused:
                time.sleep(0.5)
                continue
            
            # Get next job
            try:
                job = self.job_queue.get(timeout=0.5)
            except queue.Empty:
                continue
            
            # Process job
            self.current_job = job
            self._process_job(job)
            self.current_job = None
            
            self.job_queue.task_done()
    
    def _process_job(self, job: ConversionJob):
        """Process a single conversion job"""
        job.status = ConversionJob.STATUS_RUNNING
        job.start_time = time.time()
        self._send_callback("job_started", {"job": job})
        
        # Get video info
        info = self.ffmpeg.get_video_info(job.input_path)
        if 'error' in info:
            job.status = ConversionJob.STATUS_FAILED
            job.error_message = f"FFprobe error: {info['error']}"
            self._send_callback("job_failed", {"job": job})
            return
        
        job.duration = info.get('duration', 0.0)
        
        # If auto FPS, use source FPS
        if job.fps is None and 'fps' in info:
            job.fps = info['fps']
        
        # Build command
        cmd = self.ffmpeg.build_conversion_command(job)
        
        # Log command
        self._send_callback("log", {"message": f"Starting: {job.input_path}"})
        self._send_callback("log", {"message": f"Command: {' '.join(cmd)}"})
        
        # Execute FFmpeg
        try:
            job.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            
            # Parse output for progress
            for line in job.process.stdout:
                if not self.running or job.status == ConversionJob.STATUS_CANCELED:
                    job.process.terminate()
                    break
                
                # Parse time= line for progress
                time_match = re.search(r'time=(\d{2}):(\d{2}):(\d{2}\.\d{2})', line)
                if time_match and job.duration > 0:
                    hours, mins, secs = time_match.groups()
                    current_time = int(hours) * 3600 + int(mins) * 60 + float(secs)
                    job.progress = min(99.9, (current_time / job.duration) * 100.0)
                    self._send_callback("job_progress", {"job": job})
                
                # Log FFmpeg output
                self._send_callback("log", {"message": line.rstrip(), "level": "ffmpeg"})
            
            job.process.wait()
            
            # Check result
            if job.process.returncode == 0 and job.status != ConversionJob.STATUS_CANCELED:
                job.status = ConversionJob.STATUS_DONE
                job.progress = 100.0
                job.end_time = time.time()
                self._send_callback("job_completed", {"job": job})
            elif job.status != ConversionJob.STATUS_CANCELED:
                job.status = ConversionJob.STATUS_FAILED
                job.error_message = f"FFmpeg exited with code {job.process.returncode}"
                self._send_callback("job_failed", {"job": job})
                
        except Exception as e:
            job.status = ConversionJob.STATUS_FAILED
            job.error_message = str(e)
            self._send_callback("job_failed", {"job": job})
    
    def _send_callback(self, event: str, data: Dict):
        """Send callback to main thread"""
        self.callback_queue.put({"event": event, "data": data})

# ============================================================================
# MAIN APPLICATION GUI
# ============================================================================

class VideoConverterApp:
    """Main application window"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Video Converter - Edit-Safe Formats")
        self.root.geometry("1200x800")
        
        # State
        self.jobs: List[ConversionJob] = []
        self.ffmpeg_path = self._find_ffmpeg()
        self.ffprobe_path = self._find_ffprobe()
        self.output_dir = str(Path.home() / "Desktop")  # Default to Desktop
        self.suffix = "_EDIT"
        
        # Threading
        self.job_queue = queue.Queue()
        self.callback_queue = queue.Queue()
        self.worker = None
        
        # Build UI
        self._build_ui()
        
        # Enable drag and drop
        self._setup_drag_drop()
        
        # Start callback processor
        self._process_callbacks()
    
    def _find_ffmpeg(self) -> str:
        """Try to find FFmpeg in common locations"""
        # Determine base directory (2 levels up from scripts/utilities)
        base_dir = Path(__file__).parent.parent.parent
        
        # Check app/services/bin/RTSP Helpers (primary location)
        app_ffmpeg = base_dir / "app" / "services" / "bin" / "RTSP Helpers" / "ffmpeg.exe"
        if app_ffmpeg.exists():
            return str(app_ffmpeg.absolute())
        
        # Check mediamtx folder
        mediamtx_ffmpeg = base_dir / "mediamtx" / "ffmpeg.exe"
        if mediamtx_ffmpeg.exists():
            return str(mediamtx_ffmpeg.absolute())
        
        # Check current directory (when run from root)
        local_ffmpeg = Path("mediamtx/ffmpeg.exe")
        if local_ffmpeg.exists():
            return str(local_ffmpeg.absolute())
        
        # Check PATH
        try:
            result = subprocess.run(['where', 'ffmpeg.exe'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                return result.stdout.strip().split('\n')[0]
        except:
            pass
        
        return ""
    
    def _find_ffprobe(self) -> str:
        """Try to find FFprobe in common locations"""
        # Determine base directory (2 levels up from scripts/utilities)
        base_dir = Path(__file__).parent.parent.parent
        
        # Check app/services/bin/RTSP Helpers (primary location)
        app_ffprobe = base_dir / "app" / "services" / "bin" / "RTSP Helpers" / "ffprobe.exe"
        if app_ffprobe.exists():
            return str(app_ffprobe.absolute())
        
        # Check mediamtx folder
        mediamtx_ffprobe = base_dir / "mediamtx" / "ffprobe.exe"
        if mediamtx_ffprobe.exists():
            return str(mediamtx_ffprobe.absolute())
        
        # Check current directory (when run from root)
        local_ffprobe = Path("mediamtx/ffprobe.exe")
        if local_ffprobe.exists():
            return str(local_ffprobe.absolute())
        
        # Check PATH
        try:
            result = subprocess.run(['where', 'ffprobe.exe'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                return result.stdout.strip().split('\n')[0]
        except:
            pass
        
        return ""
    
    def _build_ui(self):
        """Build the main UI"""
        # Top frame - Configuration
        top_frame = ttk.LabelFrame(self.root, text="Configuration", padding=10)
        top_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # FFmpeg path
        ttk.Label(top_frame, text="FFmpeg:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.ffmpeg_entry = ttk.Entry(top_frame, width=60)
        self.ffmpeg_entry.insert(0, self.ffmpeg_path)
        self.ffmpeg_entry.grid(row=0, column=1, padx=5, pady=2)
        ttk.Button(top_frame, text="Browse", command=self._browse_ffmpeg).grid(row=0, column=2, pady=2)
        
        # FFprobe path
        ttk.Label(top_frame, text="FFprobe:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.ffprobe_entry = ttk.Entry(top_frame, width=60)
        self.ffprobe_entry.insert(0, self.ffprobe_path)
        self.ffprobe_entry.grid(row=1, column=1, padx=5, pady=2)
        ttk.Button(top_frame, text="Browse", command=self._browse_ffprobe).grid(row=1, column=2, pady=2)
        
        # Output directory
        ttk.Label(top_frame, text="Output Dir:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.output_entry = ttk.Entry(top_frame, width=60)
        self.output_entry.insert(0, self.output_dir)
        self.output_entry.grid(row=2, column=1, padx=5, pady=2)
        ttk.Button(top_frame, text="Browse", command=self._browse_output).grid(row=2, column=2, pady=2)
        
        # Preset selection
        ttk.Label(top_frame, text="Preset:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.preset_var = tk.StringVar(value=list(PRESETS.keys())[0])
        preset_combo = ttk.Combobox(top_frame, textvariable=self.preset_var, values=list(PRESETS.keys()), state='readonly', width=57)
        preset_combo.grid(row=3, column=1, padx=5, pady=2, sticky=tk.W)
        preset_combo.bind('<<ComboboxSelected>>', self._on_preset_change)
        
        self.preset_desc_label = ttk.Label(top_frame, text=PRESETS[self.preset_var.get()]['description'], foreground='gray')
        self.preset_desc_label.grid(row=4, column=1, sticky=tk.W, padx=5)
        
        # FPS setting
        ttk.Label(top_frame, text="Target FPS:").grid(row=5, column=0, sticky=tk.W, pady=2)
        fps_frame = ttk.Frame(top_frame)
        fps_frame.grid(row=5, column=1, sticky=tk.W, padx=5, pady=2)
        
        self.fps_var = tk.StringVar(value="30")
        self.fps_entry = ttk.Entry(fps_frame, textvariable=self.fps_var, width=10)
        self.fps_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        self.auto_fps_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(fps_frame, text="Auto-detect from source", variable=self.auto_fps_var).pack(side=tk.LEFT)
        
        # Suffix
        ttk.Label(top_frame, text="Filename Suffix:").grid(row=6, column=0, sticky=tk.W, pady=2)
        self.suffix_var = tk.StringVar(value=self.suffix)
        ttk.Entry(top_frame, textvariable=self.suffix_var, width=20).grid(row=6, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Middle frame - Add files
        add_frame = ttk.Frame(self.root)
        add_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(add_frame, text="Add Files", command=self._add_files).pack(side=tk.LEFT, padx=2)
        ttk.Button(add_frame, text="Add Folder", command=self._add_folder).pack(side=tk.LEFT, padx=2)
        ttk.Button(add_frame, text="Clear Queue", command=self._clear_queue).pack(side=tk.LEFT, padx=2)
        ttk.Button(add_frame, text="Remove Selected", command=self._remove_selected).pack(side=tk.LEFT, padx=2)
        
        # Queue table
        queue_frame = ttk.LabelFrame(self.root, text="Conversion Queue", padding=10)
        queue_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Create treeview
        columns = ("status", "input", "output", "progress")
        self.tree = ttk.Treeview(queue_frame, columns=columns, show="headings", height=15)
        
        self.tree.heading("status", text="Status")
        self.tree.heading("input", text="Input File")
        self.tree.heading("output", text="Output File")
        self.tree.heading("progress", text="Progress")
        
        self.tree.column("status", width=100)
        self.tree.column("input", width=350)
        self.tree.column("output", width=350)
        self.tree.column("progress", width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(queue_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Progress bars
        progress_frame = ttk.Frame(self.root)
        progress_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(progress_frame, text="Current File:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.current_progress = ttk.Progressbar(progress_frame, mode='determinate')
        self.current_progress.grid(row=0, column=1, sticky=tk.EW, padx=5, pady=2)
        self.current_label = ttk.Label(progress_frame, text="0%")
        self.current_label.grid(row=0, column=2, sticky=tk.W, pady=2)
        
        ttk.Label(progress_frame, text="Overall:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.overall_progress = ttk.Progressbar(progress_frame, mode='determinate')
        self.overall_progress.grid(row=1, column=1, sticky=tk.EW, padx=5, pady=2)
        self.overall_label = ttk.Label(progress_frame, text="0 / 0 files")
        self.overall_label.grid(row=1, column=2, sticky=tk.W, pady=2)
        
        progress_frame.columnconfigure(1, weight=1)
        
        # Control buttons
        control_frame = ttk.Frame(self.root)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.start_btn = ttk.Button(control_frame, text="Start Conversion", command=self._start_conversion)
        self.start_btn.pack(side=tk.LEFT, padx=2)
        
        self.pause_btn = ttk.Button(control_frame, text="Pause", command=self._pause_conversion, state=tk.DISABLED)
        self.pause_btn.pack(side=tk.LEFT, padx=2)
        
        self.resume_btn = ttk.Button(control_frame, text="Resume", command=self._resume_conversion, state=tk.DISABLED)
        self.resume_btn.pack(side=tk.LEFT, padx=2)
        
        self.cancel_btn = ttk.Button(control_frame, text="Cancel Current", command=self._cancel_current, state=tk.DISABLED)
        self.cancel_btn.pack(side=tk.LEFT, padx=2)
        
        self.stop_btn = ttk.Button(control_frame, text="Stop All", command=self._stop_all, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=2)
        
        # Log window
        log_frame = ttk.LabelFrame(self.root, text="Log", padding=5)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)
    
    def _setup_drag_drop(self):
        """Setup drag and drop for files and folders"""
        try:
            from tkinterdnd2 import DND_FILES, TkinterDnD
            
            # Enable drop on the tree widget
            self.tree.drop_target_register(DND_FILES)
            self.tree.dnd_bind('<<Drop>>', self._on_drop)
            
            # Enable drop on the root window
            self.root.drop_target_register(DND_FILES)
            self.root.dnd_bind('<<Drop>>', self._on_drop)
            
            self._log("Drag-and-drop enabled (drop files or folders onto the window)")
            
        except ImportError:
            # tkinterdnd2 not available - use standard tkinter DnD
            self._log("Note: Install tkinterdnd2 for drag-and-drop support: pip install tkinterdnd2")
    
    def _on_drop(self, event):
        """Handle drag and drop events"""
        # Parse dropped files - handles both single and multiple files
        files = self._parse_drop_data(event.data)
        
        for file_path in files:
            path = Path(file_path)
            
            if path.is_file():
                # Single file
                if path.suffix in VIDEO_EXTENSIONS:
                    self._add_job(str(path))
            elif path.is_dir():
                # Folder - add all videos recursively
                count = 0
                for root, dirs, files in os.walk(path):
                    for file in files:
                        if Path(file).suffix in VIDEO_EXTENSIONS:
                            full_path = os.path.join(root, file)
                            self._add_job(full_path)
                            count += 1
                self._log(f"Added {count} video files from {path.name}")
        
        return event.action
    
    def _parse_drop_data(self, data):
        """Parse dropped file paths from various formats"""
        files = []
        
        # Handle Windows-style paths with curly braces
        if data.startswith('{'):
            # Multiple files: {file1} {file2} {file3}
            current = ""
            in_braces = False
            for char in data:
                if char == '{':
                    in_braces = True
                elif char == '}':
                    in_braces = False
                    if current:
                        files.append(current.strip())
                        current = ""
                elif in_braces:
                    current += char
        else:
            # Single file or space-separated (less common)
            files = [data.strip()]
        
        return files
    
    def _on_preset_change(self, event=None):
        """Update preset description and update all queued jobs"""
        preset = self.preset_var.get()
        self.preset_desc_label.config(text=PRESETS[preset]['description'])
        
        # Update all queued (not yet running) jobs with new preset
        updated = 0
        preset_config = PRESETS[preset]
        for job in self.jobs:
            if job.status == ConversionJob.STATUS_QUEUED:
                # Update job preset
                job.preset = preset
                
                # Update output path with correct container extension
                old_path = Path(job.output_path)
                new_extension = preset_config.get('container', old_path.suffix)
                job.output_path = str(old_path.with_suffix(new_extension))
                updated += 1
        
        if updated > 0:
            self._refresh_tree()
            self._log(f"Updated {updated} queued job(s) to use '{preset}' preset")
    
    def _browse_ffmpeg(self):
        path = filedialog.askopenfilename(title="Select FFmpeg Executable", filetypes=[("Executable", "*.exe"), ("All Files", "*.*")])
        if path:
            self.ffmpeg_entry.delete(0, tk.END)
            self.ffmpeg_entry.insert(0, path)
    
    def _browse_ffprobe(self):
        path = filedialog.askopenfilename(title="Select FFprobe Executable", filetypes=[("Executable", "*.exe"), ("All Files", "*.*")])
        if path:
            self.ffprobe_entry.delete(0, tk.END)
            self.ffprobe_entry.insert(0, path)
    
    def _browse_output(self):
        path = filedialog.askdirectory(title="Select Output Directory")
        if path:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, path)
    
    def _add_files(self):
        """Add individual video files"""
        files = filedialog.askopenfilenames(
            title="Select Video Files",
            filetypes=[
                ("Video Files", "*.mp4 *.mov *.mkv *.avi *.m4v *.ts"),
                ("All Files", "*.*")
            ]
        )
        
        for file in files:
            self._add_job(file)
    
    def _add_folder(self):
        """Add all videos from a folder recursively"""
        folder = filedialog.askdirectory(title="Select Folder")
        if not folder:
            return
        
        count = 0
        for root, dirs, files in os.walk(folder):
            for file in files:
                if Path(file).suffix in VIDEO_EXTENSIONS:
                    full_path = os.path.join(root, file)
                    self._add_job(full_path)
                    count += 1
        
        self._log(f"Added {count} video files from folder")
    
    def _add_job(self, input_path: str):
        """Add a conversion job to the queue"""
        # Validate output directory
        output_dir = self.output_entry.get().strip()
        if not output_dir:
            messagebox.showerror("Error", "Please select an output directory")
            return
        
        # Build output path with correct container extension
        input_file = Path(input_path)
        suffix = self.suffix_var.get()
        preset_config = PRESETS[self.preset_var.get()]
        output_extension = preset_config.get('container', input_file.suffix)
        output_name = f"{input_file.stem}{suffix}{output_extension}"
        output_path = os.path.join(output_dir, output_name)
        
        # Get FPS
        fps = None if self.auto_fps_var.get() else float(self.fps_var.get())
        
        # Create job
        job = ConversionJob(input_path, output_path, self.preset_var.get(), fps)
        self.jobs.append(job)
        
        # Add to tree
        self.tree.insert("", tk.END, values=(
            job.status,
            input_file.name,
            output_name,
            "0%"
        ))
        
        self._update_overall_progress()
    
    def _clear_queue(self):
        """Clear all non-running jobs"""
        # Remove all jobs except currently running ones
        self.jobs = [j for j in self.jobs if j.status == ConversionJob.STATUS_RUNNING]
        self._refresh_tree()
        self._update_overall_progress()
        self._log("Cleared queue (kept running job)")
    
    def _remove_selected(self):
        """Remove selected jobs from queue"""
        selection = self.tree.selection()
        if not selection:
            return
        
        indices = [self.tree.index(item) for item in selection]
        
        # Remove from jobs list (in reverse to maintain indices)
        # Can't remove running jobs
        removed_count = 0
        for idx in sorted(indices, reverse=True):
            if idx < len(self.jobs):
                job = self.jobs[idx]
                if job.status != ConversionJob.STATUS_RUNNING:
                    del self.jobs[idx]
                    removed_count += 1
                else:
                    self._log("Cannot remove currently running job", level="WARNING")
        
        self._refresh_tree()
        self._update_overall_progress()
        
        if removed_count > 0:
            self._log(f"Removed {removed_count} job(s) from queue")
    
    def _start_conversion(self):
        """Start the conversion process"""
        # Validate paths
        ffmpeg = self.ffmpeg_entry.get().strip()
        ffprobe = self.ffprobe_entry.get().strip()
        
        if not ffmpeg or not ffprobe:
            messagebox.showerror("Error", "Please set FFmpeg and FFprobe paths")
            return
        
        wrapper = FFmpegWrapper(ffmpeg, ffprobe)
        valid, msg = wrapper.validate_paths()
        if not valid:
            messagebox.showerror("Error", msg)
            return
        
        # Check if there are queued jobs
        queued = [j for j in self.jobs if j.status == ConversionJob.STATUS_QUEUED]
        if not queued:
            messagebox.showinfo("Info", "No jobs in queue")
            return
        
        # Create worker
        self.worker = ConversionWorker(wrapper, self.job_queue, self.callback_queue)
        
        # Add queued jobs to queue
        for job in queued:
            self.job_queue.put(job)
        
        # Start worker
        self.worker.start()
        
        # Update UI
        self.start_btn.config(state=tk.DISABLED)
        self.pause_btn.config(state=tk.NORMAL)
        self.cancel_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.NORMAL)
        
        self._log("Conversion started")
    
    def _pause_conversion(self):
        """Pause conversion"""
        if self.worker:
            self.worker.pause()
            self.pause_btn.config(state=tk.DISABLED)
            self.resume_btn.config(state=tk.NORMAL)
    
    def _resume_conversion(self):
        """Resume conversion"""
        if self.worker:
            self.worker.resume()
            self.resume_btn.config(state=tk.DISABLED)
            self.pause_btn.config(state=tk.NORMAL)
    
    def _cancel_current(self):
        """Cancel current job"""
        if self.worker:
            self.worker.cancel_current()
            self._log("Canceled current job")
    
    def _stop_all(self):
        """Stop all conversion"""
        if self.worker:
            self.worker.stop()
            self.start_btn.config(state=tk.NORMAL)
            self.pause_btn.config(state=tk.DISABLED)
            self.resume_btn.config(state=tk.DISABLED)
            self.cancel_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.DISABLED)
            self._log("Stopped all conversions")
    
    def _refresh_tree(self):
        """Refresh the tree view"""
        self.tree.delete(*self.tree.get_children())
        
        for job in self.jobs:
            input_name = Path(job.input_path).name
            output_name = Path(job.output_path).name
            progress_str = f"{job.progress:.1f}%" if job.progress > 0 else "0%"
            
            self.tree.insert("", tk.END, values=(
                job.status,
                input_name,
                output_name,
                progress_str
            ))
    
    def _update_job_in_tree(self, job: ConversionJob):
        """Update a specific job in the tree"""
        idx = self.jobs.index(job)
        item_id = self.tree.get_children()[idx]
        
        input_name = Path(job.input_path).name
        output_name = Path(job.output_path).name
        progress_str = f"{job.progress:.1f}%"
        
        self.tree.item(item_id, values=(
            job.status,
            input_name,
            output_name,
            progress_str
        ))
    
    def _update_overall_progress(self):
        """Update overall progress indicators"""
        total = len(self.jobs)
        completed = len([j for j in self.jobs if j.status == ConversionJob.STATUS_DONE])
        
        self.overall_label.config(text=f"{completed} / {total} files")
        
        if total > 0:
            overall_pct = (completed / total) * 100
            self.overall_progress['value'] = overall_pct
    
    def _process_callbacks(self):
        """Process callbacks from worker thread"""
        try:
            while True:
                callback = self.callback_queue.get_nowait()
                event = callback['event']
                data = callback['data']
                
                if event == "job_started":
                    job = data['job']
                    self._update_job_in_tree(job)
                    self._log(f"Started: {Path(job.input_path).name}")
                
                elif event == "job_progress":
                    job = data['job']
                    self._update_job_in_tree(job)
                    self.current_progress['value'] = job.progress
                    self.current_label.config(text=f"{job.progress:.1f}%")
                    
                    # Calculate ETA
                    eta = job.get_estimated_time_remaining(time.time())
                    if eta:
                        eta_str = str(timedelta(seconds=int(eta)))
                        self.current_label.config(text=f"{job.progress:.1f}% - ETA: {eta_str}")
                
                elif event == "job_completed":
                    job = data['job']
                    self._update_job_in_tree(job)
                    self._update_overall_progress()
                    elapsed = job.end_time - job.start_time
                    self._log(f"Completed: {Path(job.input_path).name} in {timedelta(seconds=int(elapsed))}")
                    self.current_progress['value'] = 0
                    self.current_label.config(text="0%")
                
                elif event == "job_failed":
                    job = data['job']
                    self._update_job_in_tree(job)
                    self._update_overall_progress()
                    self._log(f"Failed: {Path(job.input_path).name} - {job.error_message}", level="ERROR")
                    self.current_progress['value'] = 0
                    self.current_label.config(text="0%")
                
                elif event == "job_canceled":
                    job = data['job']
                    self._update_job_in_tree(job)
                    self._update_overall_progress()
                    self._log(f"Canceled: {Path(job.input_path).name}")
                    self.current_progress['value'] = 0
                    self.current_label.config(text="0%")
                
                elif event == "log":
                    message = data['message']
                    level = data.get('level', 'INFO')
                    self._log(message, level)
                
                elif event == "worker_paused":
                    self._log("Worker paused")
                
                elif event == "worker_resumed":
                    self._log("Worker resumed")
                
        except queue.Empty:
            pass
        
        # Schedule next check
        self.root.after(100, self._process_callbacks)
    
    def _log(self, message: str, level: str = "INFO"):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Skip verbose FFmpeg lines
        if level == "ffmpeg" and not any(x in message.lower() for x in ['error', 'warning', 'time=']):
            return
        
        formatted = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, formatted)
        self.log_text.see(tk.END)

# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    try:
        # Try to use tkinterdnd2 for drag and drop support
        from tkinterdnd2 import TkinterDnD
        root = TkinterDnD.Tk()
    except ImportError:
        # Fall back to standard tkinter
        root = tk.Tk()
    
    app = VideoConverterApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
