// Video Analytics JavaScript
console.log('🎬 Video Analytics JS Loading...');

// Configuration
const API_BASE_URL = window.location.origin;
const WS_PORT = 8765;

// Global state
let detectionSocket = null;
let currentVideoId = null;
let isProcessing = false;
let zones = [];
let isDrawingZone = false;
let currentZone = null;

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    console.log('🎬 Video Analytics Initializing...');
    initializeVideoAnalytics();
});

function initializeVideoAnalytics() {
    console.log('Setting up video analytics...');
    
    // Setup video upload
    const uploadBtn = document.getElementById('uploadVideoBtn');
    const videoInput = document.getElementById('videoInput');
    
    if (uploadBtn && videoInput) {
        console.log('Upload button and input found');
        
        uploadBtn.addEventListener('click', function(e) {
            e.preventDefault();
            console.log('Upload button clicked');
            videoInput.click();
        });
        
        videoInput.addEventListener('change', function(e) {
            console.log('File selected:', e.target.files);
            if (e.target.files.length > 0) {
                handleVideoUpload(e.target.files[0]);
            }
        });
    } else {
        console.error('Upload button or input not found');
    }
    
    // Setup detection controls
    const startDetectionBtn = document.getElementById('startDetection');
    if (startDetectionBtn) {
        startDetectionBtn.addEventListener('click', startDetection);
    }
    
    const stopDetectionBtn = document.getElementById('stopDetection');
    if (stopDetectionBtn) {
        stopDetectionBtn.addEventListener('click', stopDetection);
    }
    
    // Setup zone drawing
    const addZoneBtn = document.getElementById('addZoneBtn');
    if (addZoneBtn) {
        addZoneBtn.addEventListener('click', startZoneDrawing);
    }
    
    // Setup canvas for zone drawing
    const canvas = document.getElementById('zoneCanvas');
    if (canvas) {
        canvas.addEventListener('mousedown', handleCanvasMouseDown);
        canvas.addEventListener('mousemove', handleCanvasMouseMove);
        canvas.addEventListener('mouseup', handleCanvasMouseUp);
    }
    
    // Load recent videos
    loadRecentVideos();
    
    // Check AI model status
    checkModelStatus();
    
    console.log('✅ Video Analytics Initialized');
}

async function handleVideoUpload(file) {
    console.log('Starting upload for:', file.name);
    
    if (!file.type.startsWith('video/')) {
        showNotification('Please select a video file', 'error');
        return;
    }
    
    const formData = new FormData();
    formData.append('video', file);
    
    const uploadProgress = document.getElementById('uploadProgress');
    const progressBar = uploadProgress?.querySelector('.progress-bar');
    
    try {
        if (uploadProgress) uploadProgress.style.display = 'block';
        
        showNotification('Uploading video...', 'info');
        
        const response = await fetch(`${API_BASE_URL}/api/video-analytics/upload`, {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        console.log('Upload response:', result);
        
        if (response.ok && result.video_id) {
            showNotification('Video uploaded successfully!', 'success');
            currentVideoId = result.video_id;
            
            // Load the video in the player
            loadVideoInPlayer(result.video_id);
            
            // Refresh recent videos list
            loadRecentVideos();
        } else {
            throw new Error(result.detail || 'Upload failed');
        }
        
    } catch (error) {
        console.error('Upload error:', error);
        showNotification(`Upload failed: ${error.message}`, 'error');
    } finally {
        if (uploadProgress) uploadProgress.style.display = 'none';
        if (progressBar) progressBar.style.width = '0%';
    }
}

function loadVideoInPlayer(videoId) {
    console.log('Loading video in player:', videoId);
    
    const videoPlayer = document.getElementById('videoPlayer');
    const videoContainer = document.getElementById('videoContainer');
    
    if (!videoPlayer || !videoContainer) {
        console.error('Video player elements not found');
        return;
    }
    
    videoPlayer.src = `${API_BASE_URL}/api/video-analytics/video/${videoId}`;
    videoContainer.style.display = 'block';
    
    videoPlayer.onloadedmetadata = function() {
        console.log('Video loaded, dimensions:', videoPlayer.videoWidth, 'x', videoPlayer.videoHeight);
        setupCanvas();
    };
    
    currentVideoId = videoId;
}

function setupCanvas() {
    const videoPlayer = document.getElementById('videoPlayer');
    const canvas = document.getElementById('zoneCanvas');
    
    if (!videoPlayer || !canvas) return;
    
    canvas.width = videoPlayer.videoWidth;
    canvas.height = videoPlayer.videoHeight;
    
    redrawZones();
}

async function loadRecentVideos() {
    console.log('Loading recent videos...');
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/video-analytics/videos`);
        const videos = await response.json();
        
        console.log('Recent videos:', videos);
        
        const container = document.getElementById('recentVideosList');
        if (!container) return;
        
        if (videos.length === 0) {
            container.innerHTML = '<p class="text-muted">No videos uploaded yet</p>';
            return;
        }
        
        container.innerHTML = videos.map(video => `
            <div class="video-item" data-video-id="${video.id}">
                <div class="video-info">
                    <i class="fas fa-video"></i>
                    <span class="video-name">${video.filename}</span>
                    <small class="video-date">${new Date(video.created_at).toLocaleString()}</small>
                </div>
                <div class="video-actions">
                    <button class="btn btn-sm btn-primary load-video-btn" data-video-id="${video.id}">
                        <i class="fas fa-play"></i> Load
                    </button>
                    <button class="btn btn-sm btn-danger delete-video-btn" data-video-id="${video.id}">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `).join('');
        
        // Attach event listeners
        container.querySelectorAll('.load-video-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const videoId = this.dataset.videoId;
                loadVideoInPlayer(videoId);
            });
        });
        
        container.querySelectorAll('.delete-video-btn').forEach(btn => {
            btn.addEventListener('click', async function() {
                const videoId = this.dataset.videoId;
                if (confirm('Are you sure you want to delete this video?')) {
                    await deleteVideo(videoId);
                }
            });
        });
        
    } catch (error) {
        console.error('Error loading recent videos:', error);
    }
}

async function deleteVideo(videoId) {
    try {
        const response = await fetch(`${API_BASE_URL}/api/video-analytics/video/${videoId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            showNotification('Video deleted successfully', 'success');
            loadRecentVideos();
            
            if (currentVideoId === videoId) {
                const videoPlayer = document.getElementById('videoPlayer');
                const videoContainer = document.getElementById('videoContainer');
                if (videoPlayer) videoPlayer.src = '';
                if (videoContainer) videoContainer.style.display = 'none';
                currentVideoId = null;
            }
        } else {
            throw new Error('Delete failed');
        }
    } catch (error) {
        console.error('Error deleting video:', error);
        showNotification('Failed to delete video', 'error');
    }
}

async function checkModelStatus() {
    console.log('Checking AI model status...');
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/video-analytics/model-status`);
        const status = await response.json();
        
        console.log('Model status:', status);
        
        const statusIndicator = document.getElementById('modelStatus');
        if (statusIndicator) {
            if (status.loaded) {
                statusIndicator.innerHTML = '<i class="fas fa-check-circle text-success"></i> AI Model Ready';
            } else {
                statusIndicator.innerHTML = '<i class="fas fa-exclamation-circle text-warning"></i> AI Model Loading...';
            }
        }
        
    } catch (error) {
        console.error('Error checking model status:', error);
    }
}

async function startDetection() {
    if (!currentVideoId) {
        showNotification('Please load a video first', 'warning');
        return;
    }
    
    if (isProcessing) {
        showNotification('Detection already in progress', 'warning');
        return;
    }
    
    console.log('Starting detection for video:', currentVideoId);
    
    try {
        isProcessing = true;
        updateDetectionUI(true);
        
        // Connect to WebSocket for real-time updates
        connectWebSocket();
        
        // Start detection
        const response = await fetch(`${API_BASE_URL}/api/video-analytics/detect/${currentVideoId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                zones: zones
            })
        });
        
        const result = await response.json();
        console.log('Detection started:', result);
        
        showNotification('Detection started', 'success');
        
    } catch (error) {
        console.error('Error starting detection:', error);
        showNotification('Failed to start detection', 'error');
        isProcessing = false;
        updateDetectionUI(false);
    }
}

function stopDetection() {
    console.log('Stopping detection');
    
    if (detectionSocket) {
        detectionSocket.close();
        detectionSocket = null;
    }
    
    isProcessing = false;
    updateDetectionUI(false);
    showNotification('Detection stopped', 'info');
}

function connectWebSocket() {
    const wsUrl = `ws://${window.location.hostname}:${WS_PORT}`;
    console.log('Connecting to WebSocket:', wsUrl);
    
    detectionSocket = new WebSocket(wsUrl);
    
    detectionSocket.onopen = function() {
        console.log('WebSocket connected');
    };
    
    detectionSocket.onmessage = function(event) {
        const data = JSON.parse(event.data);
        handleDetectionUpdate(data);
    };
    
    detectionSocket.onerror = function(error) {
        console.error('WebSocket error:', error);
    };
    
    detectionSocket.onclose = function() {
        console.log('WebSocket closed');
        isProcessing = false;
        updateDetectionUI(false);
    };
}

function handleDetectionUpdate(data) {
    console.log('Detection update:', data);
    
    // Update detection overlay
    const canvas = document.getElementById('detectionCanvas');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const videoPlayer = document.getElementById('videoPlayer');
    
    if (!videoPlayer) return;
    
    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Draw detections
    if (data.detections) {
        data.detections.forEach(detection => {
            drawDetection(ctx, detection);
        });
    }
    
    // Update statistics
    updateStatistics(data);
}

function drawDetection(ctx, detection) {
    const { bbox, class_name, confidence } = detection;
    const [x, y, w, h] = bbox;
    
    // Draw bounding box
    ctx.strokeStyle = '#00ff00';
    ctx.lineWidth = 2;
    ctx.strokeRect(x, y, w, h);
    
    // Draw label
    ctx.fillStyle = '#00ff00';
    ctx.font = '14px Arial';
    const label = `${class_name} ${(confidence * 100).toFixed(1)}%`;
    ctx.fillText(label, x, y - 5);
}

function updateStatistics(data) {
    const statsContainer = document.getElementById('detectionStats');
    if (!statsContainer) return;
    
    // Update stats display
    // This will be populated based on your analytics requirements
}

function updateDetectionUI(isRunning) {
    const startBtn = document.getElementById('startDetection');
    const stopBtn = document.getElementById('stopDetection');
    
    if (startBtn) startBtn.disabled = isRunning;
    if (stopBtn) stopBtn.disabled = !isRunning;
}

// Zone drawing functions
function startZoneDrawing() {
    if (!currentVideoId) {
        showNotification('Please load a video first', 'warning');
        return;
    }
    
    isDrawingZone = true;
    showNotification('Click on the video to draw a zone', 'info');
}

function handleCanvasMouseDown(e) {
    if (!isDrawingZone) return;
    
    const rect = e.target.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    
    currentZone = {
        points: [{x, y}],
        name: `Zone ${zones.length + 1}`
    };
}

function handleCanvasMouseMove(e) {
    if (!isDrawingZone || !currentZone) return;
    
    const rect = e.target.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    
    // Update preview
    redrawZones();
    
    const canvas = document.getElementById('zoneCanvas');
    const ctx = canvas.getContext('2d');
    
    ctx.strokeStyle = '#ff0';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(currentZone.points[0].x, currentZone.points[0].y);
    ctx.lineTo(x, y);
    ctx.stroke();
}

function handleCanvasMouseUp(e) {
    if (!isDrawingZone || !currentZone) return;
    
    const rect = e.target.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    
    currentZone.points.push({x, y});
    
    // If right click or more than 4 points, finish zone
    if (e.button === 2 || currentZone.points.length >= 4) {
        zones.push(currentZone);
        currentZone = null;
        isDrawingZone = false;
        redrawZones();
        updateZonesList();
        showNotification('Zone created', 'success');
    }
}

function redrawZones() {
    const canvas = document.getElementById('zoneCanvas');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    zones.forEach((zone, index) => {
        ctx.strokeStyle = '#00ff00';
        ctx.fillStyle = 'rgba(0, 255, 0, 0.1)';
        ctx.lineWidth = 2;
        
        ctx.beginPath();
        ctx.moveTo(zone.points[0].x, zone.points[0].y);
        
        for (let i = 1; i < zone.points.length; i++) {
            ctx.lineTo(zone.points[i].x, zone.points[i].y);
        }
        
        ctx.closePath();
        ctx.stroke();
        ctx.fill();
        
        // Draw zone label
        ctx.fillStyle = '#00ff00';
        ctx.font = '14px Arial';
        ctx.fillText(zone.name, zone.points[0].x, zone.points[0].y - 5);
    });
}

function updateZonesList() {
    const container = document.getElementById('zonesList');
    if (!container) return;
    
    container.innerHTML = zones.map((zone, index) => `
        <div class="zone-item">
            <span>${zone.name}</span>
            <button class="btn btn-sm btn-danger" onclick="deleteZone(${index})">
                <i class="fas fa-trash"></i>
            </button>
        </div>
    `).join('');
}

function deleteZone(index) {
    zones.splice(index, 1);
    redrawZones();
    updateZonesList();
}

function showNotification(message, type = 'info') {
    console.log(`[${type.toUpperCase()}] ${message}`);
    
    // You can integrate with your existing notification system here
    // For now, just use console
}

console.log('✅ Video Analytics JS Loaded');
