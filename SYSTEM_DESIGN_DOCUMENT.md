# Video Analytics System - Complete System Design Document

**Version:** 1.0  
**Date:** December 5, 2025  
**Purpose:** Comprehensive design document for recreating and integrating the Video Analytics System

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Technology Stack](#technology-stack)
4. [Backend Implementation](#backend-implementation)
5. [Frontend Implementation](#frontend-implementation)
6. [Module Specifications](#module-specifications)
7. [API Specifications](#api-specifications)
8. [Database Schema](#database-schema)
9. [UI/UX Design](#uiux-design)
10. [Integration Guide](#integration-guide)
11. [Deployment](#deployment)

---

## 1. System Overview

### 1.1 Purpose
An AI-powered video analytics system that provides real-time object detection for people, vehicles, and various objects in video content. The system includes capabilities for:
- Video upload and management
- Real-time AI object detection (COCO-SSD and custom YOLOv8 models)
- Frame extraction for training data collection
- Auto-labeling system for ML training datasets
- Region of Interest (ROI) management
- Detection analytics and data export

### 1.2 Key Features
- ✅ Video upload (up to 5GB per file)
- ✅ AI object detection with configurable parameters
- ✅ Real-time detection overlay with bounding boxes
- ✅ Frame extraction tool (0.1-30 FPS)
- ✅ Auto-labeling engine for training data
- ✅ Custom YOLOv8 model integration
- ✅ ROI zone management (rectangle/polygon zones)
- ✅ Detection analytics dashboard
- ✅ Data export (JSON, CSV, summary reports)
- ✅ Profile management for detection settings

### 1.3 Target Use Cases
- Banking/ATM surveillance
- Traffic monitoring
- Wildlife detection
- Indoor surveillance
- Sports analysis
- Custom object detection scenarios

---

## 2. Architecture

### 2.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Client Browser                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Frontend Application (SPA)              │  │
│  │  ┌────────────┬────────────┬───────────────────┐    │  │
│  │  │ Video.js   │ Chart.js   │ TensorFlow.js     │    │  │
│  │  │ Player     │ Analytics  │ (COCO-SSD/YOLOv8) │    │  │
│  │  └────────────┴────────────┴───────────────────┘    │  │
│  │                                                       │  │
│  │  ┌─────────────────────────────────────────────┐    │  │
│  │  │          ES6 Modules (14 modules)           │    │  │
│  │  │  • DetectionEngine  • FrameExtractor       │    │  │
│  │  │  • AutoLabeling     • ROIManager           │    │  │
│  │  │  • ChartManager     • DataExporter         │    │  │
│  │  │  • UIController     • ProfileManager       │    │  │
│  │  │  • ErrorHandler     • YOLOv8Engine         │    │  │
│  │  └─────────────────────────────────────────────┘    │  │
│  └──────────────────────────────────────────────────────┘  │
└───────────────────────┬─────────────────────────────────────┘
                        │ HTTP/REST API
                        │
┌───────────────────────▼─────────────────────────────────────┐
│                     Backend Server                           │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Node.js + Express Server                     │  │
│  │  ┌────────────────────────────────────────────┐     │  │
│  │  │          API Routes                        │     │  │
│  │  │  POST   /api/upload                       │     │  │
│  │  │  GET    /api/videos                       │     │  │
│  │  │  DELETE /api/videos/:filename             │     │  │
│  │  └────────────────────────────────────────────┘     │  │
│  │                                                       │  │
│  │  ┌────────────────────────────────────────────┐     │  │
│  │  │          Middleware                        │     │  │
│  │  │  • CORS           • JSON Parser           │     │  │
│  │  │  • Multer Upload  • Authentication        │     │  │
│  │  │  • Static Files   • Error Handler         │     │  │
│  │  └────────────────────────────────────────────┘     │  │
│  └──────────────────────────────────────────────────────┘  │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                    File System Storage                       │
│  • /uploads/         (Videos)                               │
│  • /models/          (ONNX/PT model files)                  │
│  • /training/        (Training scripts & datasets)          │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 Modular Design Philosophy

The system follows a **strict modular architecture** with:
- **Separation of Concerns**: Each module has a single, well-defined responsibility
- **Loose Coupling**: Modules communicate through well-defined interfaces
- **High Cohesion**: Related functionality grouped together
- **Reusability**: Modules can be reused in other contexts
- **Testability**: Each module can be tested independently

---

## 3. Technology Stack

### 3.1 Backend Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| Node.js | Latest | Runtime environment |
| Express | 5.1.0 | Web server framework |
| Multer | 2.0.2 | File upload handling |
| CORS | 2.8.5 | Cross-origin resource sharing |

### 3.2 Frontend Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| Vanilla JavaScript | ES6+ | Core application logic |
| HTML5 | - | Markup structure |
| CSS3 | - | Styling and layout |
| Video.js | 8.23.4 | Video player |
| Chart.js | 4.5.1 | Data visualization |
| TensorFlow.js | 4.22.0 | ML framework |
| COCO-SSD | 2.2.3 | Pre-trained object detection |
| ONNX Runtime Web | Latest | Custom model inference |

### 3.3 AI/ML Stack

| Component | Purpose |
|-----------|---------|
| TensorFlow.js | Browser-based ML inference |
| COCO-SSD | 80-class general object detection |
| YOLOv8 | Custom-trained models (ONNX format) |
| Ultralytics | Model training (Python) |

### 3.4 Development Tools

| Tool | Version | Purpose |
|------|---------|---------|
| Jest | 30.2.0 | Testing framework |
| ESLint | 9.39.1 | Code linting |
| Prettier | 3.6.2 | Code formatting |
| Babel | 7.28.5 | JavaScript transpilation |

---

## 4. Backend Implementation

### 4.1 Server Configuration (`server.js`)

```javascript
import express from 'express';
import cors from 'cors';
import multer from 'multer';
import path from 'path';
import fs from 'fs';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = process.env.PORT || 3051;

// Directory structure setup
const uploadsDir = path.join(__dirname, 'uploads');
const modelsDir = path.join(__dirname, 'models');

// Create directories if they don't exist
[uploadsDir, modelsDir].forEach(dir => {
  if (!fs.existsSync(dir)) {
    fs.mkdirSync(dir, { recursive: true });
  }
});
```

### 4.2 CORS Configuration

```javascript
app.use(cors({
  origin: ['http://localhost:8000', 'http://127.0.0.1:8000', 
           'http://localhost:8090', 'http://127.0.0.1:8090'],
  credentials: true,
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
  allowedHeaders: ['Content-Type', 'Authorization', 'X-User-ID', 'X-User-Name']
}));
```

### 4.3 File Upload Configuration (Multer)

```javascript
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, uploadsDir);
  },
  filename: (req, file, cb) => {
    const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1e9);
    cb(null, uniqueSuffix + path.extname(file.originalname));
  }
});

const upload = multer({
  storage: storage,
  fileFilter: (req, file, cb) => {
    const allowedTypes = /mp4|avi|mov|mkv|webm/;
    const extname = allowedTypes.test(
      path.extname(file.originalname).toLowerCase()
    );
    const mimetype = allowedTypes.test(file.mimetype);

    if (mimetype && extname) {
      return cb(null, true);
    } else {
      cb(new Error('Only video files are allowed!'));
    }
  },
  limits: { fileSize: 5 * 1024 * 1024 * 1024 } // 5GB limit
});
```

### 4.4 Authentication Middleware (Optional)

```javascript
app.use((req, res, next) => {
  const userId = req.headers['x-user-id'];
  const userName = req.headers['x-user-name'];
  
  if (userId && userName) {
    req.user = {
      id: userId,
      username: userName
    };
    console.log(`Authenticated request from: ${userName} (ID: ${userId})`);
  }
  
  next();
});
```

### 4.5 Static File Serving

```javascript
app.use(express.static('public'));
app.use('/uploads', express.static(uploadsDir));
app.use('/models', express.static(modelsDir));
app.use('/node_modules', express.static(path.join(__dirname, 'node_modules')));
```

---

## 5. Frontend Implementation

### 5.1 Main HTML Structure (`public/index.html`)

**Key Sections:**
1. **Header** - Title and status
2. **Left Sidebar** - Upload, video list, extraction tools, labeling tools, settings
3. **Main Content** - Video player with detection canvas overlay
4. **Right Panel** - Statistics, charts, detection logs
5. **Bottom Panel** - Analysis controls and export options

**Critical HTML Elements:**

```html
<!-- Video Player Section -->
<video id="videoPlayer" class="video-js"></video>
<canvas id="detectionCanvas"></canvas>

<!-- Model Selector -->
<select id="modelSelector">
  <option value="coco-ssd">COCO-SSD (Generic)</option>
  <option value="yolov8-custom">YOLOv8 (Custom Banking Model)</option>
</select>

<!-- Detection Checkboxes -->
<input type="checkbox" id="detectPeople" checked />
<input type="checkbox" id="detectVehicles" checked />
<input type="checkbox" id="detectAnimals" />
<input type="checkbox" id="detectSports" />
<input type="checkbox" id="detectFurniture" />
<input type="checkbox" id="detectPaymentSystems" />
<input type="checkbox" id="detectObjects" checked />

<!-- Sliders -->
<input type="range" id="confidenceThreshold" min="0" max="100" value="50" />
<input type="range" id="personConfidenceThreshold" min="15" max="80" value="20" />
<input type="range" id="detectionFPS" min="1" max="30" value="10" />

<!-- Frame Extraction Controls -->
<input type="range" id="extractionFps" min="0.1" max="5" step="0.1" value="0.5" />
<input type="range" id="extractionQuality" min="50" max="100" step="5" value="95" />
<input type="checkbox" id="skipSimilarFrames" />
<input type="checkbox" id="autoOrganize" checked />

<!-- ROI Controls -->
<select id="roiShapeType">
  <option value="rectangle">Rectangle</option>
  <option value="polygon">Polygon</option>
</select>
<button id="toggleDrawing">Draw Zone</button>

<!-- Chart Canvas -->
<canvas id="detectionChart"></canvas>
```

### 5.2 Application Entry Point (`public/app.js`)

```javascript
class VideoAnalytics {
  constructor() {
    // Core components
    this.player = null;
    this.canvas = null;
    this.ctx = null;
    
    // Modules
    this.errorHandler = new ErrorHandler();
    this.detectionEngine = new DetectionEngine();
    this.chartManager = new ChartManager('detectionChart');
    this.dataExporter = DataExporter;
    this.uiController = new UIController();
    this.frameExtractor = new FrameExtractor();
    this.autoLabelingEngine = new AutoLabelingEngine(this.detectionEngine);
    this.roiManager = null;
    this.yolov8Engine = new YOLOv8Engine();
    this.profileManager = new ProfileManager();
    
    // State
    this.isAnalyzing = false;
    this.detectionData = [];
    this.detectionInterval = null;
    this.currentModel = 'coco-ssd';
    
    this.init();
  }

  async init() {
    try {
      // Initialize UI
      this.uiController.initialize();
      this.setupEventHandlers();
      
      // Load AI models
      await this.loadModels();
      
      // Setup video player
      this.setupVideoPlayer();
      
      // Setup chart
      this.chartManager.setupChart();
      
      // Load videos
      await this.loadVideos();
      
      // Initialize ROI manager after canvas is ready
      this.setupROIManager();
      
    } catch (error) {
      this.errorHandler.handle(error, 'Application Initialization', true);
    }
  }
}

// Initialize application
const analytics = new VideoAnalytics();
```

---

## 6. Module Specifications

### 6.1 DetectionEngine Module

**File:** `public/modules/detection-engine.js`

**Purpose:** AI model management and object detection

**Key Features:**
- Load and manage COCO-SSD model
- Run detection on video frames
- Filter predictions by confidence and class
- Categorize detections (people, vehicles, animals, etc.)
- Enhanced person detection with low threshold

**Configuration:**

```javascript
config = {
  detectPeople: true,
  detectVehicles: true,
  detectAnimals: false,
  detectSports: false,
  detectFurniture: false,
  detectPaymentSystems: false,
  detectObjects: true,
  confidenceThreshold: 0.5,
  personConfidenceThreshold: 0.2,  // Very low for difficult poses
  maxDetections: 50,
  detectionFPS: 5
}
```

**Class Definitions:**

```javascript
vehicleClasses = ['car', 'truck', 'bus', 'motorcycle', 'bicycle'];
personClass = ['person'];
animalClasses = ['bird', 'cat', 'dog', 'horse', 'sheep', 'cow', 
                 'elephant', 'bear', 'zebra', 'giraffe'];
sportsClasses = ['sports ball', 'baseball bat', 'baseball glove', 
                 'skateboard', 'surfboard', 'tennis racket', 'frisbee', 
                 'skis', 'snowboard', 'kite'];
furnitureClasses = ['chair', 'couch', 'bed', 'dining table', 'toilet', 
                    'tv', 'laptop', 'mouse', 'keyboard', 'cell phone'];
paymentSystemClasses = ['laptop', 'keyboard', 'mouse', 'cell phone', 
                        'tv', 'book', 'bottle', 'cup'];
excludedClasses = ['oven', 'microwave', 'toaster', 'sink'];
```

**Key Methods:**

```javascript
async loadModel()
  // Load TensorFlow.js COCO-SSD model
  // Returns: Promise<boolean>

async detectFrame(videoElement)
  // Run detection on current video frame
  // Parameters: videoElement (HTMLVideoElement)
  // Returns: Promise<Array> predictions

filterPredictions(predictions)
  // Apply confidence threshold and class filters
  // Parameters: predictions (Array)
  // Returns: Array filtered predictions

classifyPrediction(prediction)
  // Categorize detection as person/vehicle/animal/etc
  // Parameters: prediction (Object)
  // Returns: String category

countByCategory(predictions)
  // Count detections by category
  // Returns: Object {people, vehicles, animals, ...}

setConfig(newConfig)
  // Update detection configuration
  // Parameters: newConfig (Object)

drawDetections(canvas, predictions, originalDimensions)
  // Draw bounding boxes on canvas
  // Parameters: canvas, predictions, dimensions
```

### 6.2 FrameExtractor Module

**File:** `public/modules/frame-extractor.js`

**Purpose:** Extract frames from videos for training data collection

**Configuration:**

```javascript
config = {
  fps: 0.5,                    // Frames per second (0.5 = 1 frame every 2 seconds)
  quality: 0.95,               // JPEG quality (0-1)
  maxWidth: 1920,              // Max frame width
  maxHeight: 1080,             // Max frame height
  skipSimilar: false,          // Skip duplicate frames
  similarityThreshold: 0.985,  // 98.5% match required to skip
  format: 'image/jpeg',        // Output format
  autoOrganize: true,          // Organize by time period
  includeMetadata: true        // Include metadata in export
}
```

**Key Methods:**

```javascript
loadVideo(videoElement)
  // Initialize with video element
  // Returns: Promise

async extractFrames(progressCallback)
  // Extract frames from video
  // Parameters: progressCallback (Function)
  // Returns: Promise<Object> extraction stats

getFrames()
  // Get all extracted frames
  // Returns: Array of frame objects

exportAllFrames()
  // Export frames as ZIP file
  // Returns: void

exportManifest()
  // Export metadata JSON
  // Returns: void

clearFrames()
  // Clear extracted frames
  // Returns: void

organizeByTimePeriod(timestamp, videoDuration)
  // Organize frames into time periods
  // Returns: String period name
```

**Frame Object Structure:**

```javascript
frame = {
  id: String,              // Unique identifier
  timestamp: Number,       // Video timestamp in seconds
  dataUrl: String,         // Base64 encoded image
  width: Number,           // Frame width
  height: Number,          // Frame height
  quality: Number,         // Quality setting used
  period: String,          // Time period (morning/midday/etc)
  similarity: Number       // Similarity score (if checked)
}
```

### 6.3 AutoLabelingEngine Module

**File:** `public/modules/auto-labeling-engine.js`

**Purpose:** Automatically label extracted frames for ML training

**Configuration:**

```javascript
config = {
  autoDetectEnabled: true,
  minConfidence: 0.5,
  enableSpatialRules: true,
  autoSave: true
}
```

**Custom Class Definition:**

```javascript
customClasses = [
  { id: 0, name: 'bank-teller', color: '#10b981', icon: '👔' },
  { id: 1, name: 'teller-station', color: '#3b82f6', icon: '🏦' },
  { id: 2, name: 'customer-at-teller', color: '#8b5cf6', icon: '🧑‍💼' },
  { id: 3, name: 'customer-at-atm', color: '#ec4899', icon: '💳' },
  { id: 4, name: 'atm-machine', color: '#f59e0b', icon: '🏧' }
]
```

**Mapping Rules:**

```javascript
mappingRule = {
  id: Number,
  source: String,         // Original COCO class (e.g., 'person')
  target: String,         // Custom class (e.g., 'customer-at-atm')
  condition: String,      // 'near', 'inside', 'touching', 'always'
  reference: String,      // Reference object for spatial rules
  distance: Number,       // Distance threshold in pixels
  minConfidence: Number,
  enabled: Boolean
}
```

**Key Methods:**

```javascript
defineCustomClasses(classes)
  // Define custom classes for domain
  // Parameters: classes (Array)

addMappingRule(rule)
  // Add auto-labeling mapping rule
  // Parameters: rule (Object)

async autoLabelFrame(frameId, frame, detectionResults)
  // Auto-label a single frame
  // Returns: Promise<Object> result

async autoLabelBatch(frames, progressCallback)
  // Auto-label multiple frames
  // Returns: Promise<Object> stats

exportDataset(format)
  // Export in Roboflow, YOLO, or COCO format
  // Parameters: format (String: 'roboflow'|'yolo'|'coco')
  // Returns: Blob

getAnnotations(frameId)
  // Get annotations for frame
  // Returns: Array

updateAnnotation(frameId, annotationId, updates)
  // Update existing annotation
  // Returns: Boolean

deleteAnnotation(frameId, annotationId)
  // Delete annotation
  // Returns: Boolean
```

**Annotation Object Structure:**

```javascript
annotation = {
  id: String,
  classId: Number,
  className: String,
  bbox: [x, y, width, height],  // Normalized 0-1
  confidence: Number,
  source: String,               // 'auto' or 'manual'
  timestamp: String
}
```

### 6.4 YOLOv8Engine Module

**File:** `public/modules/yolov8-engine.js`

**Purpose:** Custom YOLOv8 model integration using ONNX Runtime

**Configuration:**

```javascript
inputShape = [1, 3, 640, 640];  // [batch, channels, height, width]
classes = ['person', 'car', 'truck', 'handbag', 'backpack', 
           'bottle', 'cell phone'];
confidenceThreshold = 0.5;
iouThreshold = 0.45;
```

**Key Methods:**

```javascript
async loadModel(modelPath)
  // Load YOLOv8 ONNX model
  // Parameters: modelPath (String)
  // Returns: Promise<boolean>

async detect(imageElement)
  // Run inference on image
  // Parameters: imageElement (HTMLImageElement|HTMLVideoElement)
  // Returns: Promise<Array> predictions

preprocessImage(imageElement)
  // Preprocess image for model
  // Returns: Float32Array tensor

postprocess(output, originalWidth, originalHeight)
  // Post-process model output
  // Returns: Array of predictions

nonMaxSuppression(boxes)
  // Apply NMS to remove duplicate detections
  // Returns: Array of filtered boxes
```

**ONNX Model Requirements:**
- Input shape: [1, 3, 640, 640]
- Input type: Float32
- Format: RGB, normalized to [0, 1]
- Output format: [batch, num_predictions, 5+num_classes]

### 6.5 ROIManager Module

**File:** `public/modules/roi-manager.js`

**Purpose:** Manage Region of Interest zones

**Zone Object:**

```javascript
zone = {
  id: String,
  name: String,
  type: String,          // 'rectangle' or 'polygon'
  points: Array,         // Array of {x, y} coordinates
  color: String,         // Hex color
  enabled: Boolean
}
```

**Key Methods:**

```javascript
constructor(canvas, callbacks)
  // Initialize ROI manager
  // Parameters: canvas (HTMLCanvasElement), callbacks (Object)

setDrawingMode(enabled)
  // Enable/disable drawing mode
  // Parameters: enabled (Boolean)

setShapeType(type)
  // Set shape type
  // Parameters: type (String: 'rectangle'|'polygon')

addZone(zone)
  // Add new zone
  // Parameters: zone (Object)
  // Returns: String zoneId

removeZone(zoneId)
  // Remove zone
  // Parameters: zoneId (String)

updateZone(zoneId, updates)
  // Update zone properties
  // Parameters: zoneId, updates

clearZones()
  // Clear all zones

drawZones()
  // Draw zones on canvas

isPointInZone(point, zoneId)
  // Check if point is in zone
  // Returns: Boolean

filterDetectionsByZone(detections)
  // Filter detections by active zones
  // Returns: Array filtered detections

saveZones()
  // Save zones to localStorage

loadZones()
  // Load zones from localStorage
```

### 6.6 ChartManager Module

**File:** `public/modules/chart-manager.js`

**Purpose:** Data visualization with Chart.js

**Configuration:**

```javascript
maxDataPoints = 50;  // Maximum points to display
```

**Key Methods:**

```javascript
setupChart()
  // Initialize Chart.js instance
  // Returns: Chart

addDataPoint(timestamp, counts)
  // Add detection data point
  // Parameters: timestamp (Number), counts (Object)

updateChart()
  // Refresh chart visualization

sampleData(data, maxPoints)
  // Sample data for performance
  // Returns: Array sampled data

getStatistics()
  // Calculate statistics
  // Returns: Object {avg, max, total}

clearData()
  // Clear chart data

destroy()
  // Destroy chart instance
```

### 6.7 DataExporter Module

**File:** `public/modules/data-exporter.js`

**Purpose:** Export detection data in multiple formats

**Key Methods:**

```javascript
static exportJSON(detectionData, metadata, filename)
  // Export as JSON
  // Parameters: detectionData, metadata, filename

static exportCSV(detectionData, filename)
  // Export as CSV
  // Parameters: detectionData, filename

static exportSummaryReport(detectionData, metadata)
  // Export text summary report
  // Returns: String

static calculateStatistics(detectionData)
  // Calculate comprehensive statistics
  // Returns: Object stats
```

**Export Data Structure (JSON):**

```javascript
exportData = {
  exportDate: String,          // ISO 8601 timestamp
  totalFrames: Number,
  videoDuration: Number,
  detectionSettings: Object,
  statistics: {
    totalDetections: Number,
    people: {count, avg, max},
    vehicles: {count, avg, max},
    animals: {count, avg, max},
    sports: {count, avg, max},
    furniture: {count, avg, max},
    others: {count, avg, max}
  },
  detections: Array            // Frame-by-frame detections
}
```

### 6.8 ProfileManager Module

**File:** `public/modules/profile-manager.js`

**Purpose:** Save and load detection configuration profiles

**Preset Profiles:**

```javascript
presets = {
  traffic: {
    name: '🚦 Traffic Monitoring',
    config: {detectPeople: true, detectVehicles: true, ...}
  },
  wildlife: {
    name: '🦁 Wildlife Detection',
    config: {detectAnimals: true, ...}
  },
  indoor: {
    name: '🏠 Indoor Surveillance',
    config: {detectPeople: true, detectFurniture: true, ...}
  },
  sports: {
    name: '⚽ Sports Analysis',
    config: {detectPeople: true, detectSports: true, ...}
  }
}
```

**Key Methods:**

```javascript
saveProfile(profileName, config)
  // Save custom profile
  // Returns: Boolean

loadProfile(profileId)
  // Load saved profile
  // Returns: Object profile

loadAllProfiles()
  // Load all saved profiles
  // Returns: Object profiles

deleteProfile(profileId)
  // Delete profile
  // Returns: Boolean

getPreset(presetId)
  // Get preset profile
  // Returns: Object preset
```

### 6.9 UIController Module

**File:** `public/modules/ui-controller.js`

**Purpose:** UI state management and DOM manipulation

**Key Methods:**

```javascript
initialize()
  // Cache DOM references

registerCallbacks(callbacks)
  // Setup event handlers

updateStats(stats)
  // Update statistics display

updateLog(timestamp, predictions, categories)
  // Add detection log entry

updateVideosList(videos)
  // Populate video list

showStatus(message, type)
  // Display status message

showUploadProgress(percent)
  // Update progress bar

toggleLoading(show, message)
  // Show/hide loading overlay

setButtonState(buttonId, enabled)
  // Enable/disable button
```

### 6.10 ErrorHandler Module

**File:** `public/modules/error-handler.js`

**Purpose:** Centralized error handling

**Key Methods:**

```javascript
handle(error, context, showToUser)
  // Process and display errors

showToast(message, type)
  // Display toast notification
  // Types: 'success', 'error', 'warning', 'info'

validate(value, rules, fieldName)
  // Input validation

logError(error, context)
  // Store error logs

getErrorLog()
  // Retrieve error logs

clearErrorLog()
  // Clear error logs
```

---

## 7. API Specifications

### 7.1 Upload Video

**Endpoint:** `POST /api/upload`

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: FormData with 'video' file

**Response (Success):**
```json
{
  "success": true,
  "filename": "1638123456789-123456789.mp4",
  "originalname": "my-video.mp4",
  "size": 12345678,
  "path": "/uploads/1638123456789-123456789.mp4"
}
```

**Response (Error):**
```json
{
  "error": "No video file uploaded"
}
```

**Status Codes:**
- 200: Success
- 400: Bad request (no file or invalid file type)
- 413: File too large (>5GB)

### 7.2 List Videos

**Endpoint:** `GET /api/videos`

**Request:**
- Method: GET
- No parameters

**Response:**
```json
[
  {
    "filename": "1638123456789-123456789.mp4",
    "path": "/uploads/1638123456789-123456789.mp4",
    "size": 12345678,
    "uploadedAt": "2025-12-05T10:30:00.000Z"
  }
]
```

**Status Codes:**
- 200: Success
- 500: Server error

### 7.3 Delete Video

**Endpoint:** `DELETE /api/videos/:filename`

**Request:**
- Method: DELETE
- URL Parameter: filename

**Response (Success):**
```json
{
  "success": true,
  "message": "Video deleted"
}
```

**Response (Error):**
```json
{
  "error": "File not found"
}
```

**Status Codes:**
- 200: Success
- 404: File not found
- 500: Server error

---

## 8. Database Schema

### 8.1 Current Implementation

Currently uses **file system storage** and **localStorage** for:
- Videos: File system (`/uploads/`)
- Models: File system (`/models/`)
- User profiles: localStorage
- ROI zones: localStorage
- Detection logs: In-memory (exported to JSON/CSV)

### 8.2 Recommended Database Schema (for future integration)

**Users Table:**
```sql
CREATE TABLE users (
  id UUID PRIMARY KEY,
  username VARCHAR(255) UNIQUE NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Videos Table:**
```sql
CREATE TABLE videos (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  filename VARCHAR(255) NOT NULL,
  original_name VARCHAR(255),
  file_path TEXT NOT NULL,
  file_size BIGINT,
  duration FLOAT,
  width INTEGER,
  height INTEGER,
  format VARCHAR(50),
  uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  metadata JSONB
);
```

**Detection Sessions Table:**
```sql
CREATE TABLE detection_sessions (
  id UUID PRIMARY KEY,
  video_id UUID REFERENCES videos(id),
  user_id UUID REFERENCES users(id),
  model_type VARCHAR(50),  -- 'coco-ssd' or 'yolov8-custom'
  config JSONB,
  started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  completed_at TIMESTAMP,
  status VARCHAR(50)
);
```

**Detections Table:**
```sql
CREATE TABLE detections (
  id UUID PRIMARY KEY,
  session_id UUID REFERENCES detection_sessions(id),
  timestamp FLOAT NOT NULL,
  frame_number INTEGER,
  predictions JSONB,  -- Array of detection objects
  statistics JSONB,   -- Counts by category
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**ROI Zones Table:**
```sql
CREATE TABLE roi_zones (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  video_id UUID REFERENCES videos(id),
  name VARCHAR(255),
  type VARCHAR(50),  -- 'rectangle' or 'polygon'
  points JSONB,      -- Array of coordinates
  color VARCHAR(7),
  enabled BOOLEAN DEFAULT true,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Profiles Table:**
```sql
CREATE TABLE detection_profiles (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  name VARCHAR(255) NOT NULL,
  config JSONB NOT NULL,
  is_preset BOOLEAN DEFAULT false,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 9. UI/UX Design

### 9.1 Layout Structure

```
┌─────────────────────────────────────────────────────────────┐
│                         Header                               │
│  🎥 Video Analytics System - AI-Powered Object Detection    │
└─────────────────────────────────────────────────────────────┘
┌────────────┬──────────────────────────┬─────────────────────┐
│            │                          │                     │
│  Sidebar   │    Main Video Area       │   Analytics Panel   │
│            │                          │                     │
│ • Upload   │  ┌──────────────────┐   │  Statistics Cards   │
│ • Videos   │  │                  │   │  ┌─────┬─────┬────┐ │
│ • Extract  │  │   Video Player   │   │  │ 👤  │ 🚗  │ 📦 │ │
│ • Label    │  │   + Detection    │   │  │ 24  │ 12  │ 45 │ │
│ • Settings │  │     Overlay      │   │  └─────┴─────┴────┘ │
│            │  │                  │   │                     │
│            │  └──────────────────┘   │  Chart              │
│            │                          │  ┌─────────────────┐│
│            │  Analysis Controls       │  │                 ││
│            │  ┌───────┬─────┬──────┐ │  │   Line Chart    ││
│            │  │ Start │Stop │Export│ │  │                 ││
│            │  └───────┴─────┴──────┘ │  └─────────────────┘│
│            │                          │                     │
│            │                          │  Detection Log      │
│            │                          │  • 00:12 - Person   │
│            │                          │  • 00:14 - Car      │
└────────────┴──────────────────────────┴─────────────────────┘
```

### 9.2 Color Scheme

**Primary Colors:**
- Primary: #667eea (Purple)
- Secondary: #764ba2 (Dark Purple)
- Accent: #10b981 (Green)

**Detection Categories:**
- People: #10b981 (Green)
- Vehicles: #ef4444 (Red)
- Animals: #8b5cf6 (Purple)
- Sports: #06b6d4 (Cyan)
- Furniture: #f97316 (Orange)
- POS/ATM: #ec4899 (Pink)
- Others: #f59e0b (Amber)

**UI Elements:**
- Background: #f9fafb (Light Gray)
- Card: #ffffff (White)
- Border: #e5e7eb (Gray)
- Text: #1f2937 (Dark Gray)
- Success: #10b981 (Green)
- Error: #ef4444 (Red)
- Warning: #f59e0b (Amber)
- Info: #3b82f6 (Blue)

### 9.3 Typography

```css
font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;

h1: 2.5rem, bold, #1f2937
h2: 2rem, bold, #374151
h3: 1.5rem, semibold, #4b5563
h4: 1.25rem, semibold, #6b7280
body: 1rem, normal, #1f2937
small: 0.875rem, normal, #6b7280
```

### 9.4 Responsive Breakpoints

```css
/* Desktop */
@media (min-width: 1024px) { /* 3-column layout */ }

/* Tablet */
@media (max-width: 1023px) { /* 2-column layout */ }

/* Mobile */
@media (max-width: 768px) { /* Single column */ }
```

### 9.5 Key UI Components

**Toast Notifications:**
```css
.toast {
  position: fixed;
  top: 20px;
  right: 20px;
  padding: 16px 24px;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  animation: slideIn 0.3s ease;
}
```

**Progress Bars:**
```css
.progress-bar {
  width: 100%;
  height: 8px;
  background: #e5e7eb;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #667eea, #764ba2);
  transition: width 0.3s ease;
}
```

**Buttons:**
```css
.btn {
  padding: 10px 20px;
  border-radius: 6px;
  font-weight: 600;
  transition: all 0.2s;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
}

.btn-secondary {
  background: #6b7280;
  color: white;
}

.btn:hover { transform: translateY(-2px); }
```

---

## 10. Integration Guide

### 10.1 Integrating into Another Application

**Step 1: Copy Core Files**

```
your-app/
├── modules/
│   └── video-analytics/
│       ├── server.js              (Backend API)
│       ├── public/
│       │   ├── index.html         (UI)
│       │   ├── styles.css         (Styles)
│       │   ├── app.js             (Main app)
│       │   └── modules/           (14 modules)
│       ├── uploads/               (Video storage)
│       ├── models/                (ML models)
│       └── training/              (Training scripts)
```

**Step 2: Install Dependencies**

```bash
npm install express@5.1.0 multer@2.0.2 cors@2.8.5
npm install @tensorflow/tfjs@4.22.0 @tensorflow-models/coco-ssd@2.2.3
npm install chart.js@4.5.1 video.js@8.23.4
```

**Step 3: Mount Express Routes**

```javascript
// your-app/server.js
import express from 'express';
import videoAnalyticsRouter from './modules/video-analytics/server.js';

const app = express();

// Mount video analytics at /video-analytics
app.use('/video-analytics', videoAnalyticsRouter);

app.listen(3000);
```

**Step 4: Update API Endpoints**

Update `public/app.js` to use new base path:

```javascript
const API_BASE = '/video-analytics/api';

// Upload
fetch(`${API_BASE}/upload`, {...})

// List videos
fetch(`${API_BASE}/videos`)

// Delete video
fetch(`${API_BASE}/videos/${filename}`)
```

**Step 5: Add Authentication (if needed)**

```javascript
// Add middleware to video analytics routes
app.use('/video-analytics', authenticateUser, videoAnalyticsRouter);

// Pass user info via headers
fetch('/video-analytics/api/upload', {
  headers: {
    'X-User-ID': currentUser.id,
    'X-User-Name': currentUser.username
  }
})
```

### 10.2 Embedding as Component

**Option 1: IFrame Embed**

```html
<iframe 
  src="/video-analytics" 
  width="100%" 
  height="800px"
  frameborder="0">
</iframe>
```

**Option 2: Component Integration**

```javascript
// Create wrapper component
class VideoAnalyticsComponent {
  constructor(containerId, config) {
    this.container = document.getElementById(containerId);
    this.analytics = new VideoAnalytics(config);
  }
  
  mount() {
    this.container.innerHTML = this.getTemplate();
    this.analytics.init();
  }
  
  unmount() {
    this.analytics.destroy();
    this.container.innerHTML = '';
  }
}

// Usage
const vaComponent = new VideoAnalyticsComponent('va-container', {
  apiBase: '/video-analytics/api',
  userId: currentUser.id
});
vaComponent.mount();
```

### 10.3 Database Integration

**Replace localStorage with database calls:**

```javascript
// Before (localStorage)
localStorage.setItem('profiles', JSON.stringify(profiles));

// After (database)
await fetch('/api/profiles', {
  method: 'POST',
  body: JSON.stringify(profile)
});
```

**Store detection results in database:**

```javascript
async saveDetectionSession(sessionData) {
  const response = await fetch('/api/detection-sessions', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(sessionData)
  });
  return response.json();
}
```

### 10.4 Real-time Integration (WebSocket)

**For live camera feeds:**

```javascript
// Server-side (WebSocket)
const wss = new WebSocketServer({port: 8080});

wss.on('connection', (ws) => {
  ws.on('message', async (data) => {
    // Receive video frame
    const frame = data;
    
    // Run detection
    const predictions = await detectFrame(frame);
    
    // Send back results
    ws.send(JSON.stringify({predictions}));
  });
});

// Client-side
const ws = new WebSocket('ws://localhost:8080');
ws.onmessage = (event) => {
  const {predictions} = JSON.parse(event.data);
  drawDetections(predictions);
};
```

---

## 11. Deployment

### 11.1 Production Build

**Environment Variables:**

```bash
# .env
PORT=3051
NODE_ENV=production
MAX_FILE_SIZE=5368709120  # 5GB
UPLOAD_DIR=./uploads
MODELS_DIR=./models
```

**Build Steps:**

```bash
# Install dependencies
npm install --production

# Run linting
npm run lint

# Run tests
npm test

# Start server
npm start
```

### 11.2 Docker Deployment

**Dockerfile:**

```dockerfile
FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci --production

# Copy application files
COPY . .

# Create upload directories
RUN mkdir -p uploads models

# Expose port
EXPOSE 3051

# Start server
CMD ["node", "server.js"]
```

**docker-compose.yml:**

```yaml
version: '3.8'

services:
  video-analytics:
    build: .
    ports:
      - "3051:3051"
    volumes:
      - ./uploads:/app/uploads
      - ./models:/app/models
    environment:
      - NODE_ENV=production
      - PORT=3051
    restart: unless-stopped
```

**Build and Run:**

```bash
docker-compose up -d
```

### 11.3 Nginx Configuration

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Client max body size (for video uploads)
    client_max_body_size 5G;

    # Proxy to Node.js app
    location /video-analytics {
        proxy_pass http://localhost:3051;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        
        # Timeout for long uploads
        proxy_read_timeout 600s;
        proxy_send_timeout 600s;
    }

    # Serve static files directly
    location /video-analytics/uploads {
        alias /path/to/uploads;
        expires 7d;
    }

    location /video-analytics/models {
        alias /path/to/models;
        expires 30d;
    }
}
```

### 11.4 Performance Optimization

**Server-side:**
- Enable gzip compression
- Use CDN for TensorFlow.js and libraries
- Implement video streaming (instead of full download)
- Add Redis caching for video metadata
- Use load balancer for multiple instances

**Client-side:**
- Lazy load TensorFlow.js models
- Use Web Workers for detection (offload from main thread)
- Implement frame skipping for better performance
- Use OffscreenCanvas for detection overlay
- Debounce UI updates

**Example: Web Worker for Detection**

```javascript
// detection-worker.js
importScripts('https://cdn.jsdelivr.net/npm/@tensorflow/tfjs');
importScripts('https://cdn.jsdelivr.net/npm/@tensorflow-models/coco-ssd');

let model;

self.onmessage = async (e) => {
  const {type, data} = e.data;
  
  if (type === 'load') {
    model = await cocoSsd.load();
    self.postMessage({type: 'loaded'});
  }
  
  if (type === 'detect') {
    const predictions = await model.detect(data.imageData);
    self.postMessage({type: 'results', predictions});
  }
};
```

### 11.5 Monitoring and Logging

**Error Tracking:**

```javascript
// Integrate Sentry or similar
import * as Sentry from '@sentry/node';

Sentry.init({
  dsn: process.env.SENTRY_DSN,
  environment: process.env.NODE_ENV
});

app.use(Sentry.Handlers.errorHandler());
```

**Performance Monitoring:**

```javascript
// Track detection performance
const detectionMetrics = {
  totalFrames: 0,
  avgDetectionTime: 0,
  errors: 0
};

async function detectWithMetrics(frame) {
  const start = Date.now();
  try {
    const result = await detect(frame);
    const duration = Date.now() - start;
    updateMetrics(duration);
    return result;
  } catch (error) {
    detectionMetrics.errors++;
    throw error;
  }
}
```

**Logging:**

```javascript
import winston from 'winston';

const logger = winston.createLogger({
  level: 'info',
  format: winston.format.json(),
  transports: [
    new winston.transports.File({filename: 'error.log', level: 'error'}),
    new winston.transports.File({filename: 'combined.log'})
  ]
});

// Usage
logger.info('Video uploaded', {userId, filename, size});
logger.error('Detection failed', {error, context});
```

---

## 12. Training Custom Models

### 12.1 YOLOv8 Training Pipeline

**Directory Structure:**

```
training/
├── prepare_dataset.py       # Dataset preparation
├── train_model.py           # Training script
├── convert_to_onnx.py       # Model conversion
├── requirements.txt         # Python dependencies
└── training_data/           # Generated training data
    ├── images/
    │   ├── train/
    │   ├── val/
    │   └── test/
    ├── labels/
    │   ├── train/
    │   ├── val/
    │   └── test/
    └── dataset.yaml
```

**Step 1: Prepare Dataset**

```bash
python prepare_dataset.py path/to/dataset.zip
```

**Step 2: Train Model**

```bash
python train_model.py --model s --epochs 200 --batch 16
```

**Step 3: Convert to ONNX**

```bash
python convert_to_onnx.py runs/train/banking_v1/weights/best.pt
```

**Step 4: Deploy Model**

```bash
cp banking_model.onnx ../models/
```

### 12.2 Dataset Format

**Roboflow Export:**

```
dataset/
├── images/
│   ├── frame_001.jpg
│   ├── frame_002.jpg
│   └── ...
├── labels/
│   ├── frame_001.txt
│   ├── frame_002.txt
│   └── ...
└── dataset.yaml
```

**Label Format (YOLO):**

```
# frame_001.txt
# class_id x_center y_center width height (all normalized 0-1)
0 0.5 0.5 0.3 0.4
1 0.2 0.3 0.1 0.2
```

**dataset.yaml:**

```yaml
train: ./images/train
val: ./images/val
test: ./images/test

nc: 5  # Number of classes
names: ['bank-teller', 'teller-station', 'customer-at-teller', 
        'customer-at-atm', 'atm-machine']
```

---

## 13. Testing

### 13.1 Test Structure

```
tests/
├── unit/
│   ├── detection-engine.test.js
│   ├── frame-extractor.test.js
│   ├── auto-labeling-engine.test.js
│   ├── yolov8-engine.test.js
│   ├── roi-manager.test.js
│   ├── chart-manager.test.js
│   ├── data-exporter.test.js
│   ├── ui-controller.test.js
│   ├── error-handler.test.js
│   └── profile-manager.test.js
├── integration/
│   └── system-integration.test.js
└── setup.js
```

### 13.2 Running Tests

```bash
# Run all tests
npm test

# Run with coverage
npm run test:coverage

# Run in watch mode
npm run test:watch

# Run specific test
npm test -- detection-engine.test.js
```

### 13.3 Test Coverage Goals

- Unit tests: >80% coverage
- Integration tests: Critical paths
- E2E tests: Main workflows

---

## 14. Security Considerations

### 14.1 File Upload Security

```javascript
// Validate file type
const allowedMimeTypes = ['video/mp4', 'video/avi', 'video/mov', 
                          'video/mkv', 'video/webm'];

// Validate file size
const maxSize = 5 * 1024 * 1024 * 1024; // 5GB

// Sanitize filename
function sanitizeFilename(filename) {
  return filename.replace(/[^a-z0-9.-]/gi, '_');
}

// Use unique filenames
const uniqueFilename = Date.now() + '-' + crypto.randomUUID() + ext;
```

### 14.2 CORS Configuration

```javascript
// Restrict origins in production
const allowedOrigins = process.env.ALLOWED_ORIGINS.split(',');

app.use(cors({
  origin: (origin, callback) => {
    if (!origin || allowedOrigins.includes(origin)) {
      callback(null, true);
    } else {
      callback(new Error('Not allowed by CORS'));
    }
  }
}));
```

### 14.3 Rate Limiting

```javascript
import rateLimit from 'express-rate-limit';

const uploadLimiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 10, // 10 uploads per window
  message: 'Too many uploads, please try again later'
});

app.post('/api/upload', uploadLimiter, upload.single('video'), ...);
```

### 14.4 Authentication & Authorization

```javascript
// JWT middleware
import jwt from 'jsonwebtoken';

function authenticateToken(req, res, next) {
  const token = req.headers['authorization']?.split(' ')[1];
  
  if (!token) {
    return res.status(401).json({error: 'Unauthorized'});
  }
  
  jwt.verify(token, process.env.JWT_SECRET, (err, user) => {
    if (err) {
      return res.status(403).json({error: 'Forbidden'});
    }
    req.user = user;
    next();
  });
}

app.use('/api', authenticateToken);
```

---

## 15. Troubleshooting Guide

### 15.1 Common Issues

**Issue: Model fails to load**
- Check TensorFlow.js version compatibility
- Verify ONNX Runtime is loaded (for YOLOv8)
- Check browser console for errors
- Ensure model files are accessible

**Issue: Video upload fails**
- Check file size limit (5GB default)
- Verify MIME type is allowed
- Check server disk space
- Review Nginx/Apache upload limits

**Issue: Detection is slow**
- Lower detection FPS (5 FPS recommended)
- Reduce video resolution
- Enable frame skipping
- Use Web Workers
- Consider lighter model (YOLOv8n instead of YOLOv8x)

**Issue: Canvas overlay misaligned**
- Ensure canvas dimensions match video dimensions
- Check for CSS transforms on video element
- Verify Video.js responsive settings

### 15.2 Performance Optimization

**For low-end devices:**
- Use YOLOv8 nano model
- Set detection FPS to 2-3
- Disable chart animations
- Reduce max data points to 25
- Enable frame skipping

**For high-accuracy scenarios:**
- Use YOLOv8 xlarge model
- Increase detection FPS to 15-30
- Lower confidence thresholds
- Disable frame skipping

---

## 16. Future Enhancements

### 16.1 Planned Features

- [ ] Real-time camera feed support (WebRTC)
- [ ] Multi-video batch processing
- [ ] Advanced motion tracking
- [ ] Heat map visualization
- [ ] Alert/notification system
- [ ] Video annotation timeline
- [ ] Advanced search and filtering
- [ ] Mobile app (React Native)
- [ ] Cloud storage integration (S3, Azure Blob)
- [ ] Advanced analytics dashboard
- [ ] User management and roles
- [ ] API key management
- [ ] Webhook integrations
- [ ] Export to video with overlay

### 16.2 Architecture Improvements

- [ ] Migrate to TypeScript
- [ ] Implement state management (Redux/MobX)
- [ ] Add GraphQL API
- [ ] Implement microservices architecture
- [ ] Add message queue (RabbitMQ/Redis)
- [ ] Implement caching layer (Redis)
- [ ] Add database (PostgreSQL/MongoDB)
- [ ] Implement CDN for models and assets

---

## 17. License and Credits

### 17.1 Dependencies

- **TensorFlow.js**: Apache 2.0 License
- **COCO-SSD**: Apache 2.0 License
- **YOLOv8 (Ultralytics)**: AGPL-3.0 License
- **Video.js**: Apache 2.0 License
- **Chart.js**: MIT License
- **Express**: MIT License

### 17.2 Credits

- COCO Dataset: Microsoft
- YOLOv8: Ultralytics
- Icons: Unicode Emoji

---

## 18. Contact and Support

For questions or issues related to recreating this system:

1. Review this documentation thoroughly
2. Check the inline code comments (JSDoc)
3. Refer to module README files
4. Review test files for usage examples
5. Check troubleshooting guide

---

## Appendix A: Quick Start Checklist

- [ ] Install Node.js 18+
- [ ] Clone/copy project files
- [ ] Run `npm install`
- [ ] Create `uploads/` and `models/` directories
- [ ] Download ONNX model (if using YOLOv8)
- [ ] Configure environment variables
- [ ] Run `npm start`
- [ ] Open http://localhost:3051
- [ ] Upload a test video
- [ ] Start detection analysis

## Appendix B: File Structure Summary

```
video-analytics-system/
├── server.js                          # Express server (143 lines)
├── package.json                       # Dependencies
├── public/
│   ├── index.html                     # Main UI (735 lines)
│   ├── styles.css                     # Styling (1800+ lines)
│   ├── app.js                         # Main application (542 lines)
│   └── modules/
│       ├── detection-engine.js        # AI detection (616 lines)
│       ├── frame-extractor.js         # Frame extraction (575 lines)
│       ├── auto-labeling-engine.js    # Auto-labeling (567 lines)
│       ├── yolov8-engine.js           # YOLOv8 integration (313 lines)
│       ├── roi-manager.js             # ROI zones (633 lines)
│       ├── chart-manager.js           # Charts (354 lines)
│       ├── data-exporter.js           # Export (407 lines)
│       ├── ui-controller.js           # UI management (400+ lines)
│       ├── error-handler.js           # Error handling (250+ lines)
│       ├── profile-manager.js         # Profiles (174 lines)
│       ├── heat-map.js                # Heat maps
│       ├── labeling-interface.js      # Labeling UI
│       ├── pos-metadata-converter.js  # Metadata conversion
│       └── README.md                  # Module documentation
├── training/
│   ├── train_model.py                 # YOLOv8 training (206 lines)
│   ├── prepare_dataset.py             # Dataset prep
│   ├── convert_to_onnx.py             # Model conversion
│   └── requirements.txt               # Python dependencies
├── tests/
│   ├── unit/                          # Unit tests (10 files)
│   ├── integration/                   # Integration tests
│   └── setup.js                       # Test setup
└── uploads/                           # Video storage (gitignored)
```

---

**Document Version:** 1.0  
**Last Updated:** December 5, 2025  
**Total Lines:** ~10,000+ lines of code across all modules  
**Status:** Production-ready, actively maintained
