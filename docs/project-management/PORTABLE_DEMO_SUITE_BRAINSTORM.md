# 🎯 Portable Demo Suite - Architecture Brainstorm

**Date**: November 25, 2025  
**Status**: Planning Phase  
**Goal**: Create a compact, portable, one-click demo application for sales teams

---

## 📋 Executive Summary

Transform the existing POS-Sim-UI project into a comprehensive, portable demo platform that includes:

- Command Enterprise Software (CES)
- 2 Simulated Recorders (2 video streams each)
- Transaction Data Integration
- Searchlight Cloud (local simulation)
- Media Archiver (video/transaction tagging)

**Target Users**: Sales teams running offline demos on laptops  
**Key Requirement**: One-click deployment, zero network dependency

---

## 🏗️ Proposed Architecture: "March Command Demo Suite"

### High-Level Design

```
┌─────────────────────────────────────────────────────────┐
│         Desktop Launcher (Electron/PyQt)                │
│  "One-Click Deploy" - Orchestrates Everything Below     │
└────────────────────┬────────────────────────────────────┘
                     │
    ┌────────────────┼────────────────┐
    │                │                │
┌───▼────┐    ┌─────▼──────┐   ┌────▼─────┐
│ Docker │    │   Existing  │   │  Local   │
│Compose │    │  POS-Sim-UI │   │  Mock    │
│ Stack  │    │   (Core)    │   │ Services │
└────────┘    └─────────────┘   └──────────┘
```

### Component Overview

```
March Demo Suite/
├── CES Server (Docker)
│   ├── Auto-generated demo licenses
│   ├── Pre-configured settings
│   └── API for recorder registration and site setup
├── Simulated Recorders (2x Docker can be done with CRS)
│   ├── Recorder 1: 2 RTSP streams
│   ├── Recorder 2: 2 RTSP streams
│   └── Auto-register to CES
├── POS-Sim-UI (Existing, the portable version should only contain 1x Banking and 1X Retail enviroment)
│   ├── Transaction generation
│   ├── Multi-vertical support (Supports Banking, QSR & Retail out of the box. Additional verticals will need to be manually configured)
│   └── Video streaming (MediaMTX, 4 cameras in total 2 for each vertical)
├── Searchlight Cloud Local Mock
│   ├── Transaction search API
│   ├── Video clip retrieval
│   └── AI analytics simulation
└── Media Archiver (Can this be dockerized?)
    ├── Video tagging
    ├── Transaction linking
    └── Archive management
```

---

## 🐳 Docker Compose Stack

### docker-compose.yml

```yaml
version: "3.8"

services:
  # Command Enterprise Software (CES)
  ces-server:
    image: march-ces:demo
    container_name: ces-server
    hostname: ces-server
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./ces-config:/config
      - ./ces-licenses:/licenses
      - ./ces-data:/data
    environment:
      - DEMO_MODE=true
      - AUTO_LICENSE=true
      - LICENSE_DURATION=30
      - AUTO_CONFIGURE=true
    networks:
      - march-demo-net
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost/health"]
      interval: 30s
      timeout: 10s
      retries: 5

  # Simulated Recorder 1
  recorder-1:
    image: march-recorder-sim:latest
    container_name: recorder-1
    hostname: recorder-1
    ports:
      - "8554:8554" # RTSP port
      - "8555:8555" # RTSP port (stream 2)
    volumes:
      - ./videos:/videos
      - ./recorder-config:/config
    environment:
      - RECORDER_ID=REC001
      - RECORDER_NAME=Demo Recorder 1
      - STREAMS=2
      - STREAM_1_PATH=/videos/banking_demo_1.mp4
      - STREAM_2_PATH=/videos/banking_demo_2.mp4
      - CES_HOST=ces-server
      - CES_PORT=443
      - AUTO_REGISTER=true
      - SITE_NAME=Demo Bank Branch 1
    depends_on:
      ces-server:
        condition: service_healthy
    networks:
      - march-demo-net

  # Simulated Recorder 2
  recorder-2:
    image: march-recorder-sim:latest
    container_name: recorder-2
    hostname: recorder-2
    ports:
      - "8556:8554" # RTSP port
      - "8557:8555" # RTSP port (stream 2)
    volumes:
      - ./videos:/videos
      - ./recorder-config:/config
    environment:
      - RECORDER_ID=REC002
      - RECORDER_NAME=Demo Recorder 2
      - STREAMS=2
      - STREAM_1_PATH=/videos/qsr_demo_1.mp4
      - STREAM_2_PATH=/videos/qsr_demo_2.mp4
      - CES_HOST=ces-server
      - CES_PORT=443
      - AUTO_REGISTER=true
      - SITE_NAME=Demo QSR Location 1
    depends_on:
      ces-server:
        condition: service_healthy
    networks:
      - march-demo-net

  # Searchlight Cloud Local Mock
  searchlight-local:
    build: ./searchlight-mock
    container_name: searchlight-local
    hostname: searchlight-local
    ports:
      - "8001:8001"
    volumes:
      - ./searchlight-data:/data
      - ./videos:/videos:ro
    environment:
      - MODE=local
      - CES_HOST=ces-server
      - POS_HOST=pos-sim
    depends_on:
      - ces-server
      - pos-sim
    networks:
      - march-demo-net

  # Media Archiver
  media-archiver:
    build: ./media-archiver
    container_name: media-archiver
    hostname: media-archiver
    ports:
      - "8002:8002"
    volumes:
      - ./archived-media:/archives
      - ./videos:/videos:ro
    environment:
      - CES_HOST=ces-server
      - SEARCHLIGHT_HOST=searchlight-local
      - POS_HOST=pos-sim
    depends_on:
      - ces-server
      - searchlight-local
    networks:
      - march-demo-net

  # Existing POS-Sim-UI
  pos-sim:
    build: .
    container_name: pos-sim
    hostname: pos-sim
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data
      - ./videos:/app/videos
      - ./pos.db:/app/pos.db
    environment:
      - CES_HOST=ces-server
      - SEARCHLIGHT_HOST=searchlight-local
      - MEDIA_ARCHIVER_HOST=media-archiver
    networks:
      - march-demo-net
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

networks:
  march-demo-net:
    driver: bridge

volumes:
  ces-data:
  searchlight-data:
  archived-media:
```

---

## 💡 Key Components to Develop

### Component 1: Auto-Configuration Orchestrator

**File**: `orchestrator/demo_setup.py`

```python
"""
One-Click Demo Setup Orchestrator
Handles automatic configuration of all demo components
"""

import asyncio
import json
import requests
from typing import Dict, List
from datetime import datetime, timedelta

class DemoOrchestrator:
    """Orchestrates the complete demo environment setup"""

    def __init__(self):
        self.ces_host = "http://ces-server"
        self.config = self.load_config()
        self.status = {}

    async def deploy_demo(self):
        """Main deployment pipeline"""
        steps = [
            ("Generating CES Demo Licenses", self.generate_demo_licenses),
            ("Configuring CES Settings", self.configure_ces),
            ("Registering Recorders", self.register_recorders),
            ("Creating Sites and Zones", self.setup_sites),
            ("Configuring Searchlight", self.setup_searchlight),
            ("Linking POS to Video", self.link_pos_to_video),
            ("Initializing Media Archiver", self.setup_media_archiver),
            ("Validating Deployment", self.validate_deployment)
        ]

        for step_name, step_func in steps:
            print(f"⏳ {step_name}...")
            try:
                await step_func()
                print(f"✅ {step_name} - Complete")
                self.status[step_name] = "success"
            except Exception as e:
                print(f"❌ {step_name} - Failed: {e}")
                self.status[step_name] = f"failed: {e}"
                raise

        print("\n🎉 Demo Environment Ready!")
        return self.status

    async def generate_demo_licenses(self):
        """Generate time-limited demo licenses"""
        expiry = datetime.now() + timedelta(days=30)

        licenses = {
            "ces_core": {
                "type": "enterprise",
                "features": ["all"],
                "expiry": expiry.isoformat(),
                "max_cameras": 50,
                "max_users": 10
            },
            "searchlight": {
                "type": "cloud",
                "features": ["search", "analytics", "ai"],
                "expiry": expiry.isoformat()
            },
            "media_archiver": {
                "type": "standard",
                "features": ["tagging", "export"],
                "expiry": expiry.isoformat()
            }
        }

        # Apply licenses via CES API
        for name, license_data in licenses.items():
            response = requests.post(
                f"{self.ces_host}/api/licenses",
                json=license_data,
                timeout=30
            )
            response.raise_for_status()

    async def configure_ces(self):
        """Apply predefined CES configuration"""
        config = {
            "system": {
                "demo_mode": True,
                "auto_configure": True,
                "branding": "March Networks Demo"
            },
            "recording": {
                "retention_days": 30,
                "quality": "high",
                "pre_event_buffer": 10,
                "post_event_buffer": 20
            },
            "users": [
                {
                    "username": "demo_admin",
                    "password": "Demo2025!",
                    "role": "admin"
                },
                {
                    "username": "demo_viewer",
                    "password": "Demo2025!",
                    "role": "viewer"
                }
            ]
        }

        response = requests.post(
            f"{self.ces_host}/api/config",
            json=config,
            timeout=30
        )
        response.raise_for_status()

    async def register_recorders(self):
        """Auto-register simulated recorders to CES"""
        recorders = [
            {
                "id": "REC001",
                "name": "Demo Recorder 1",
                "ip": "recorder-1",
                "port": 8554,
                "streams": [
                    {"id": 1, "name": "Camera 1", "rtsp": "rtsp://recorder-1:8554/stream1"},
                    {"id": 2, "name": "Camera 2", "rtsp": "rtsp://recorder-1:8555/stream2"}
                ]
            },
            {
                "id": "REC002",
                "name": "Demo Recorder 2",
                "ip": "recorder-2",
                "port": 8556,
                "streams": [
                    {"id": 1, "name": "Camera 3", "rtsp": "rtsp://recorder-2:8556/stream1"},
                    {"id": 2, "name": "Camera 4", "rtsp": "rtsp://recorder-2:8557/stream2"}
                ]
            }
        ]

        for recorder in recorders:
            response = requests.post(
                f"{self.ces_host}/api/recorders/register",
                json=recorder,
                timeout=30
            )
            response.raise_for_status()

            # Wait for recorder to come online
            await self.wait_for_recorder(recorder["id"])

    async def setup_sites(self):
        """Create demo sites and zones"""
        sites = [
            {
                "name": "Demo Bank Branch 1",
                "type": "banking",
                "recorders": ["REC001"],
                "zones": [
                    {"name": "Teller Area", "cameras": [1]},
                    {"name": "ATM Lobby", "cameras": [2]}
                ],
                "pos_integration": True
            },
            {
                "name": "Demo QSR Location 1",
                "type": "qsr",
                "recorders": ["REC002"],
                "zones": [
                    {"name": "Front Counter", "cameras": [3]},
                    {"name": "Drive-Thru", "cameras": [4]}
                ],
                "pos_integration": True
            }
        ]

        for site in sites:
            response = requests.post(
                f"{self.ces_host}/api/sites",
                json=site,
                timeout=30
            )
            response.raise_for_status()

    async def setup_searchlight(self):
        """Configure Searchlight local instance"""
        config = {
            "mode": "local",
            "ces_endpoint": self.ces_host,
            "index_interval": 60,
            "ai_features": {
                "face_detection": True,
                "object_detection": True,
                "behavior_analysis": True
            }
        }

        response = requests.post(
            "http://searchlight-local:8001/api/config",
            json=config,
            timeout=30
        )
        response.raise_for_status()

    async def link_pos_to_video(self):
        """Link POS transaction data to video streams"""
        mappings = [
            {
                "site": "Demo Bank Branch 1",
                "terminal_id": "TERM001",
                "camera_id": 1,
                "offset_seconds": 5
            },
            {
                "site": "Demo QSR Location 1",
                "terminal_id": "TERM002",
                "camera_id": 3,
                "offset_seconds": 3
            }
        ]

        for mapping in mappings:
            response = requests.post(
                f"{self.ces_host}/api/pos/link",
                json=mapping,
                timeout=30
            )
            response.raise_for_status()

    async def setup_media_archiver(self):
        """Initialize Media Archiver"""
        config = {
            "ces_endpoint": self.ces_host,
            "searchlight_endpoint": "http://searchlight-local:8001",
            "archive_path": "/archives",
            "auto_tag": True,
            "tag_rules": [
                {"event": "transaction", "auto_tag": ["pos", "transaction"]},
                {"event": "alarm", "auto_tag": ["security", "alarm"]}
            ]
        }

        response = requests.post(
            "http://media-archiver:8002/api/config",
            json=config,
            timeout=30
        )
        response.raise_for_status()

    async def validate_deployment(self):
        """Validate all components are running"""
        endpoints = [
            ("CES", f"{self.ces_host}/health"),
            ("POS-Sim", "http://pos-sim:8000/health"),
            ("Searchlight", "http://searchlight-local:8001/health"),
            ("Media Archiver", "http://media-archiver:8002/health"),
            ("Recorder 1", "http://recorder-1:8554/health"),
            ("Recorder 2", "http://recorder-2:8556/health")
        ]

        for name, url in endpoints:
            try:
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                print(f"  ✅ {name} is healthy")
            except Exception as e:
                raise Exception(f"{name} health check failed: {e}")

    async def wait_for_recorder(self, recorder_id: str, timeout: int = 60):
        """Wait for recorder to come online"""
        start_time = datetime.now()
        while (datetime.now() - start_time).seconds < timeout:
            try:
                response = requests.get(
                    f"{self.ces_host}/api/recorders/{recorder_id}/status",
                    timeout=5
                )
                if response.json().get("status") == "online":
                    return
            except:
                pass
            await asyncio.sleep(2)
        raise Exception(f"Recorder {recorder_id} failed to come online")

    def load_config(self) -> Dict:
        """Load orchestrator configuration"""
        try:
            with open("/config/orchestrator.json") as f:
                return json.load(f)
        except:
            return {}


if __name__ == "__main__":
    orchestrator = DemoOrchestrator()
    asyncio.run(orchestrator.deploy_demo())
```

---

### Component 2: Searchlight Cloud Mock Service

**File**: `searchlight-mock/app.py`

```python
"""
Searchlight Cloud Local Mock Service
Simulates core Searchlight Cloud APIs for offline demos
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import sqlite3

app = FastAPI(title="Searchlight Local Mock")

class TransactionSearch(BaseModel):
    site: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    min_amount: Optional[float] = None
    max_amount: Optional[float] = None
    terminal_id: Optional[str] = None

class VideoClipRequest(BaseModel):
    camera_id: int
    start_time: datetime
    duration: int  # seconds

@app.get("/health")
def health_check():
    return {"status": "healthy", "mode": "local"}

@app.post("/api/config")
def configure(config: dict):
    """Configure Searchlight local instance"""
    # Store configuration
    return {"status": "configured"}

@app.post("/api/search/transactions")
def search_transactions(search: TransactionSearch):
    """Search transactions with video correlation"""
    # Mock implementation - query local database
    results = [
        {
            "transaction_id": "TXN001",
            "timestamp": "2025-11-25T10:30:00",
            "amount": 150.00,
            "terminal_id": "TERM001",
            "video_available": True,
            "camera_id": 1,
            "video_offset": 5
        }
    ]
    return {"results": results, "count": len(results)}

@app.post("/api/video/clip")
def get_video_clip(request: VideoClipRequest):
    """Retrieve video clip with transaction overlay"""
    return {
        "clip_url": f"/api/video/download/{request.camera_id}/{request.start_time}",
        "duration": request.duration,
        "format": "mp4"
    }

@app.get("/api/analytics/summary")
def get_analytics():
    """Get AI analytics summary"""
    return {
        "total_transactions": 1250,
        "suspicious_events": 3,
        "average_transaction": 85.50,
        "busiest_hour": "12:00-13:00"
    }
```

---

### Component 3: Simulated Recorder Service

**File**: `recorder-sim/recorder.py`

```python
"""
March Recorder Simulator
Simulates March Networks recorder behavior with RTSP streaming
"""

import os
import requests
import subprocess
from time import sleep

class RecorderSimulator:
    """Simulates a March Networks recorder"""

    def __init__(self):
        self.recorder_id = os.getenv("RECORDER_ID")
        self.recorder_name = os.getenv("RECORDER_NAME")
        self.streams = int(os.getenv("STREAMS", 2))
        self.ces_host = os.getenv("CES_HOST")
        self.auto_register = os.getenv("AUTO_REGISTER", "true").lower() == "true"

    def start(self):
        """Start recorder simulation"""
        print(f"🎬 Starting {self.recorder_name} ({self.recorder_id})")

        # Start RTSP streams using MediaMTX
        self.start_rtsp_streams()

        # Register with CES if auto-register enabled
        if self.auto_register:
            self.register_to_ces()

        # Start health monitoring
        self.start_health_monitor()

        print(f"✅ {self.recorder_name} is running")

        # Keep alive
        while True:
            sleep(60)

    def start_rtsp_streams(self):
        """Start RTSP streams for each camera"""
        for i in range(1, self.streams + 1):
            video_path = os.getenv(f"STREAM_{i}_PATH")
            port = 8554 + (i - 1)

            # Use FFmpeg to stream video via RTSP
            cmd = [
                "ffmpeg",
                "-re",
                "-stream_loop", "-1",
                "-i", video_path,
                "-c", "copy",
                "-f", "rtsp",
                f"rtsp://0.0.0.0:{port}/stream{i}"
            ]

            subprocess.Popen(cmd)
            print(f"  📹 Stream {i} started on port {port}")

    def register_to_ces(self):
        """Register recorder with CES"""
        max_retries = 10
        for attempt in range(max_retries):
            try:
                response = requests.post(
                    f"http://{self.ces_host}/api/recorders/register",
                    json={
                        "id": self.recorder_id,
                        "name": self.recorder_name,
                        "ip": self.recorder_id.lower(),
                        "streams": self.streams
                    },
                    timeout=10
                )
                response.raise_for_status()
                print(f"  ✅ Registered with CES")
                return
            except Exception as e:
                print(f"  ⏳ Waiting for CES... (attempt {attempt + 1}/{max_retries})")
                sleep(5)

        raise Exception("Failed to register with CES")

    def start_health_monitor(self):
        """Start health monitoring endpoint"""
        # Simple health endpoint
        pass


if __name__ == "__main__":
    recorder = RecorderSimulator()
    recorder.start()
```

---

### Component 4: Desktop Launcher

**Option A: Python/PyQt Launcher**

**File**: `launcher/demo_launcher.py`

```python
"""
March Demo Suite Desktop Launcher
One-click deployment interface
"""

import sys
import subprocess
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QPushButton, QLabel, QTextEdit, QProgressBar
)
from PyQt6.QtCore import QThread, pyqtSignal
import docker

class DeploymentThread(QThread):
    """Background thread for deployment"""
    progress = pyqtSignal(str)
    finished = pyqtSignal(bool)

    def run(self):
        try:
            self.progress.emit("🚀 Starting Docker Compose stack...")
            client = docker.from_env()

            # Start docker-compose
            subprocess.run(
                ["docker-compose", "up", "-d"],
                check=True,
                capture_output=True
            )

            self.progress.emit("⏳ Waiting for services to start...")
            # Wait for services

            self.progress.emit("⚙️ Running auto-configuration...")
            # Run orchestrator

            self.progress.emit("✅ Demo environment ready!")
            self.finished.emit(True)

        except Exception as e:
            self.progress.emit(f"❌ Error: {e}")
            self.finished.emit(False)

class DemoLauncher(QMainWindow):
    """Main launcher window"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("March Demo Suite")
        self.setGeometry(100, 100, 800, 600)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Title
        title = QLabel("🎯 March Command Demo Suite")
        title.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(title)

        # Status
        self.status_label = QLabel("Ready to deploy")
        layout.addWidget(self.status_label)

        # Progress bar
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)

        # Log output
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        layout.addWidget(self.log_output)

        # Buttons
        self.start_button = QPushButton("🚀 Start Demo Environment")
        self.start_button.clicked.connect(self.start_demo)
        layout.addWidget(self.start_button)

        self.stop_button = QPushButton("⏹️ Stop Demo Environment")
        self.stop_button.clicked.connect(self.stop_demo)
        self.stop_button.setEnabled(False)
        layout.addWidget(self.stop_button)

        self.open_button = QPushButton("🌐 Open Demo Dashboard")
        self.open_button.clicked.connect(self.open_dashboard)
        self.open_button.setEnabled(False)
        layout.addWidget(self.open_button)

    def start_demo(self):
        """Start demo environment"""
        self.start_button.setEnabled(False)
        self.progress_bar.setRange(0, 0)  # Indeterminate

        self.deployment_thread = DeploymentThread()
        self.deployment_thread.progress.connect(self.update_log)
        self.deployment_thread.finished.connect(self.deployment_finished)
        self.deployment_thread.start()

    def stop_demo(self):
        """Stop demo environment"""
        subprocess.run(["docker-compose", "down"])
        self.log_output.append("⏹️ Demo environment stopped")
        self.stop_button.setEnabled(False)
        self.start_button.setEnabled(True)
        self.open_button.setEnabled(False)

    def open_dashboard(self):
        """Open demo dashboard in browser"""
        import webbrowser
        webbrowser.open("http://localhost:8000")

    def update_log(self, message):
        """Update log output"""
        self.log_output.append(message)

    def deployment_finished(self, success):
        """Handle deployment completion"""
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(100 if success else 0)

        if success:
            self.stop_button.setEnabled(True)
            self.open_button.setEnabled(True)
            self.status_label.setText("✅ Demo environment running")
        else:
            self.start_button.setEnabled(True)
            self.status_label.setText("❌ Deployment failed")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    launcher = DemoLauncher()
    launcher.show()
    sys.exit(app.exec())
```

---

## 📋 Implementation Roadmap

### Phase 1: Foundation (Weeks 1-2)

**Goal**: Get core infrastructure running

- [ ] **Task 1.1**: Containerize existing POS-Sim-UI
  - Create Dockerfile
  - Test container build
  - Verify all features work in container
- [ ] **Task 1.2**: Create basic docker-compose stack
  - Define service dependencies
  - Configure networking
  - Set up volume mounts
- [ ] **Task 1.3**: Build recorder simulator container
  - Integrate MediaMTX
  - Implement RTSP streaming
  - Test with sample videos
- [ ] **Task 1.4**: Develop auto-configuration orchestrator
  - Create deployment script
  - Implement health checks
  - Add error handling

**Deliverable**: Basic multi-container stack that starts up

---

### Phase 2: CES Integration (Weeks 3-4)

**Goal**: Integrate Command Enterprise Software

- [ ] **Task 2.1**: Obtain CES Docker image from company
  - Request containerized version
  - Document API endpoints
  - Test in isolation
- [ ] **Task 2.2**: Implement license auto-generation
  - Create license generation API
  - Set 30-day expiry
  - Auto-apply on startup
- [ ] **Task 2.3**: Build recorder auto-registration
  - Implement CES registration API calls
  - Handle authentication
  - Verify recorder appears in CES
- [ ] **Task 2.4**: Create site/zone template system
  - Define JSON templates for verticals
  - Implement site creation API
  - Link recorders to sites

**Deliverable**: CES running with auto-registered recorders

---

### Phase 3: Searchlight & Media Archiver (Weeks 5-6)

**Goal**: Add advanced features

- [ ] **Task 3.1**: Design Searchlight API mock
  - Document required endpoints
  - Create database schema
  - Plan data flow
- [ ] **Task 3.2**: Implement core search endpoints
  - Transaction search
  - Video correlation
  - Basic AI analytics
- [ ] **Task 3.3**: Build video playback integration
  - RTSP to HTTP conversion
  - Clip extraction
  - Timeline overlay
- [ ] **Task 3.4**: Develop Media Archiver service
  - Tagging system
  - Export functionality
  - Archive management

**Deliverable**: Working Searchlight mock and Media Archiver

---

### Phase 4: Packaging & Polish (Weeks 7-8)

**Goal**: Create production-ready installer

- [ ] **Task 4.1**: Build desktop launcher
  - Choose technology (PyQt vs Electron)
  - Implement UI
  - Integrate Docker control
- [ ] **Task 4.2**: Create Windows installer
  - Package all components
  - Include dependencies
  - Test installation process
- [ ] **Task 4.3**: Write documentation
  - User manual
  - Sales demo guide
  - Troubleshooting guide
- [ ] **Task 4.4**: Performance optimization
  - Reduce startup time
  - Minimize resource usage
  - Test on target hardware

**Deliverable**: Packaged, tested, production-ready demo suite

---

## 🎯 What to Ask from Your Company

### Critical Requirements

#### 1. **CES Docker Image & APIs**

**Request**:

> "We need a containerized version of Command Enterprise Software for offline demos. Requirements:
>
> - Pre-configured demo mode
> - API documentation for:
>   - License management
>   - Recorder registration
>   - Site/zone configuration
>   - User management
> - Ability to run without external dependencies
> - Resource requirements for laptop deployment"

**Justification**: Core component, cannot proceed without this

---

#### 2. **Demo License Generation**

**Request**:

> "We need the ability to auto-generate time-limited demo licenses (30-day). Options:
>
> - API endpoint for license generation
> - Pre-generated license pool
> - License generation script we can integrate
> - Legal approval for demo license distribution"

**Justification**: Required for one-click deployment

---

#### 3. **Recorder Simulation Specifications**

**Request**:

> "Documentation needed for simulating March Networks recorders:
>
> - CES registration API (endpoints, auth, payloads)
> - Required metadata format
> - Stream configuration specifications
> - Health check/heartbeat requirements
> - Minimum viable recorder simulator spec"

**Justification**: Need to ensure realistic simulation

---

#### 4. **Searchlight Cloud - Local Option**

**Request**:

> "For offline demos, we need one of the following:
>
> **Option A** (Preferred): Containerized Searchlight Cloud core
>
> - Basic search functionality
> - Video playback
> - No external dependencies
>
> **Option B**: Mock API specification
>
> - Detailed API documentation
> - Sample data formats
> - Expected behavior for key endpoints
>
> **Option C**: Limited cloud connectivity
>
> - Cached query results
> - Offline fallback mode
> - Minimal data sync"

**Justification**: Critical for demo value proposition

---

#### 5. **Media Archiver Integration**

**Request**:

> "Media Archiver integration requirements:
>
> - API documentation (tagging, search, export)
> - Database schema for metadata
> - Video storage format specifications
> - Integration points with CES and Searchlight"

**Justification**: Needed for complete feature demonstration

---

#### 6. **Legal & Licensing Approvals**

**Request**:

> "Legal approval needed for:
>
> - Bundling CES in portable demo package
> - Time-limited demo license distribution
> - Using company branding in launcher
> - Redistribution permissions for dependencies
> - Demo data retention policies"

**Justification**: Compliance and risk management

---

#### 7. **Sample Demo Data**

**Request**:

> "Curated demo data sets:
>
> - Sample video footage (4 cameras, 30+ minutes each)
> - Realistic transaction data
> - Pre-configured site templates
> - User personas and workflows
> - Demo script documentation"

**Justification**: Professional, consistent demos

---

#### 8. **Hardware Specifications**

**Request**:

> "Target hardware requirements:
>
> - Typical sales laptop specifications
> - Minimum RAM/CPU/Storage requirements
> - Performance benchmarks
> - Recommended hardware for optimal experience"

**Justification**: Ensure demos run smoothly

---

## 🚀 Alternative Approaches

### Hybrid Approach (If Full Local Stack Unavailable)

```yaml
# Hybrid mode with minimal internet dependency
services:
  searchlight-proxy:
    # Smart proxy that:
    # - Caches common queries
    # - Falls back to cloud when online
    # - Provides demo data when offline
    # - Minimal bandwidth usage
    image: searchlight-proxy:latest
    environment:
      - MODE=hybrid
      - CACHE_SIZE=1GB
      - FALLBACK_MODE=demo_data
```

**Benefits**:

- Graceful degradation when offline
- Real cloud features when online
- Easier approval from company
- Faster initial development

---

### Progressive Feature Rollout

**Phase 1**: Core Features Only

- CES + Recorders + POS-Sim
- Basic video playback
- Simple transaction search

**Phase 2**: Add Advanced Features

- Searchlight Cloud mock
- Media Archiver
- AI analytics

**Phase 3**: Polish & Optimization

- Desktop launcher
- One-click installer
- Documentation

**Benefits**:

- Faster time to market
- Incremental value delivery
- Lower initial risk

---

## 📦 Distribution Strategy

### Option 1: Portable Package (Recommended)

```
MarchDemoSuite-v1.0.zip (8-12GB)
├── installer.exe              # Windows installer
├── docker-images/             # Pre-pulled Docker images
│   ├── ces-server.tar
│   ├── recorder-sim.tar
│   ├── pos-sim.tar
│   ├── searchlight-mock.tar
│   └── media-archiver.tar
├── data/
│   ├── sample-videos/         # Demo video files
│   ├── transaction-data/      # Sample transactions
│   └── config-templates/      # Site configurations
├── launcher/
│   └── MarchDemoLauncher.exe  # Desktop launcher
├── docs/
│   ├── QuickStart.pdf
│   ├── DemoScript.pdf
│   └── Troubleshooting.pdf
└── README.txt
```

**Installation Process**:

1. Extract ZIP to local drive
2. Run `installer.exe`
3. Installer checks Docker Desktop
4. Loads pre-pulled images
5. Launches demo launcher
6. User clicks "Start Demo"

**Benefits**:

- Fully offline capable
- Fast deployment (images pre-loaded)
- No internet required
- Predictable installation

---

### Option 2: Online Installer (Lighter Initial Download)

```
MarchDemoInstaller-v1.0.exe (100MB)
```

**Installation Process**:

1. Run installer
2. Check system requirements
3. Install Docker Desktop (if needed)
4. Download Docker images (first run only)
5. Download sample data
6. Configure environment
7. Launch demo

**Benefits**:

- Smaller initial download
- Always latest versions
- Easier updates
- Lower storage requirements

---

## 💻 System Requirements

### Minimum Requirements

- **OS**: Windows 10/11 Pro (64-bit)
- **CPU**: Intel Core i5 or equivalent (4 cores)
- **RAM**: 16GB
- **Storage**: 50GB free disk space (SSD recommended)
- **Software**: Docker Desktop 4.0+
- **Network**: None required (offline capable)

### Recommended Requirements

- **OS**: Windows 11 Pro (64-bit)
- **CPU**: Intel Core i7/i9 (8+ cores)
- **RAM**: 32GB
- **Storage**: 100GB free SSD
- **GPU**: Dedicated GPU (for AI features)
- **Network**: Optional (for cloud features)

### Performance Expectations

| Configuration | Startup Time | Video Streams | Responsiveness |
| ------------- | ------------ | ------------- | -------------- |
| Minimum       | 3-5 minutes  | 4 streams     | Good           |
| Recommended   | 1-2 minutes  | 10+ streams   | Excellent      |

---

## 🔧 Technical Considerations

### Resource Management

**Docker Resource Limits**:

```yaml
services:
  ces-server:
    deploy:
      resources:
        limits:
          cpus: "2"
          memory: 4G
        reservations:
          cpus: "1"
          memory: 2G
```

**Total Resource Budget**:

- CES: 4GB RAM, 2 CPUs
- Recorders (2x): 1GB RAM each, 1 CPU each
- POS-Sim: 1GB RAM, 1 CPU
- Searchlight: 2GB RAM, 1 CPU
- Media Archiver: 1GB RAM, 1 CPU
- **Total**: ~10GB RAM, 6 CPUs

---

### Data Persistence

**Volume Strategy**:

```
volumes/
├── ces-data/           # CES configuration & recordings
├── pos-data/           # Transaction database
├── searchlight-index/  # Search indices
└── media-archives/     # Tagged video exports
```

**Backup/Reset**:

- Quick reset: Clear volumes, restart
- Full reset: Delete volumes, reinitialize
- Export demo: Backup volumes for sharing

---

### Network Configuration

**Port Mapping**:

```
Host → Container Ports
8000 → pos-sim:8000      (POS-Sim UI)
80   → ces-server:80     (CES Web UI)
8001 → searchlight:8001  (Searchlight API)
8002 → archiver:8002     (Media Archiver UI)
8554-8557 → recorders    (RTSP streams)
```

**Internal Network**:

- Bridge network: `march-demo-net`
- DNS resolution: Service names
- No external exposure required

---

## 📊 Success Metrics

### Deployment Success

- ✅ One-click deployment < 5 minutes
- ✅ All services healthy on startup
- ✅ Zero configuration errors
- ✅ Automated license application

### Demo Quality

- ✅ Realistic video playback (4 streams)
- ✅ Responsive UI (< 2s page loads)
- ✅ Transaction-video correlation working
- ✅ Search functionality operational

### Usability

- ✅ Sales can deploy without IT support
- ✅ Works offline (no network required)
- ✅ Clear error messages
- ✅ Easy reset/restart

### Reliability

- ✅ 99% successful deployments
- ✅ < 5% support tickets
- ✅ Handles laptop sleep/resume
- ✅ Clean shutdown/restart

---

## 🎓 Training & Documentation

### Required Documentation

1. **Quick Start Guide** (1 page)

   - System requirements
   - Installation steps
   - First demo walkthrough

2. **Demo Script** (5 pages)

   - Use case scenarios
   - Feature highlights
   - Common questions & answers

3. **Troubleshooting Guide** (3 pages)

   - Common issues
   - Error messages
   - Reset procedures

4. **Technical Architecture** (10 pages)
   - System design
   - Component details
   - API documentation

### Sales Team Training

**Training Session** (2 hours):

1. System overview (30 min)
2. Installation walkthrough (30 min)
3. Demo scenarios (45 min)
4. Q&A and troubleshooting (15 min)

**Certification**:

- Complete installation independently
- Execute 3 demo scenarios
- Handle 2 troubleshooting situations

---

## 🚦 Next Steps

### Immediate Actions (This Week)

1. **Validate Approach** ✅

   - Share this document with stakeholders
   - Get technical feasibility confirmation
   - Obtain company resource commitments

2. **Request Company Assets** 🔄

   - Submit formal requests (see "What to Ask" section)
   - Schedule meetings with CES team
   - Identify technical contacts for each component

3. **Prototype Phase 1** 🔄
   - Containerize existing POS-Sim-UI
   - Create basic docker-compose
   - Test on target hardware

### Short-Term (Next 2 Weeks)

4. **Build Core Infrastructure**

   - Complete Phase 1 roadmap
   - Set up development environment
   - Create CI/CD pipeline

5. **CES Integration Planning**
   - Review CES API documentation
   - Design integration architecture
   - Plan testing strategy

### Medium-Term (Next 4-8 Weeks)

6. **Full Implementation**

   - Complete Phases 2-4
   - Internal testing
   - Beta deployment with sales team

7. **Production Release**
   - Final testing and QA
   - Documentation finalization
   - Sales team training
   - Official launch

---

## 📞 Contact & Escalation

### Project Stakeholders

- **Project Lead**: [Your Name]
- **CES Team Contact**: [TBD]
- **Searchlight Team Contact**: [TBD]
- **Sales Leadership**: [TBD]

### Decision Points Requiring Approval

1. CES containerization approach
2. Searchlight local vs. mock decision
3. License generation method
4. Distribution strategy
5. Budget allocation

---

## 📝 Notes & Open Questions

### Open Questions

1. Can CES run fully offline without phone-home checks?
2. What's the legal approval process for demo licenses?
3. Is Searchlight source code available for local deployment?
4. What are the performance benchmarks for CES in containers?
5. How often do demo assets need updating?

### Risks & Mitigations

| Risk                            | Impact | Mitigation                         |
| ------------------------------- | ------ | ---------------------------------- |
| CES not available in container  | HIGH   | Request early, have fallback plan  |
| Laptop performance insufficient | MEDIUM | Set clear minimum requirements     |
| Searchlight can't run locally   | HIGH   | Build comprehensive mock           |
| License generation not approved | HIGH   | Manual license process fallback    |
| Docker Desktop licensing cost   | MEDIUM | Document TCO, explore alternatives |

---

## 🎉 Expected Outcomes

### For Sales Team

- ✅ Deploy complete demo in < 5 minutes
- ✅ Run demos anywhere, no network needed
- ✅ Professional, consistent demonstrations
- ✅ Reduced IT dependency
- ✅ Increased demo volume

### For Prospects

- ✅ Comprehensive feature showcase
- ✅ Realistic environment simulation
- ✅ Interactive hands-on experience
- ✅ Clear understanding of value
- ✅ Accelerated buying decision

### For Company

- ✅ Standardized demo experience
- ✅ Reduced demo setup costs
- ✅ Faster sales cycles
- ✅ Higher win rates
- ✅ Better brand impression

---

**Document Version**: 1.0  
**Last Updated**: November 25, 2025  
**Next Review**: December 2, 2025  
**Status**: Planning Phase - Awaiting Company Approval
