"""
Video Cue Review Interface

HTML interface for reviewing and editing auto-generated transaction cues
"""

video_cue_review_html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Video Cue Review</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
        }
        
        .header h1 {
            margin: 0;
            font-size: 24px;
        }
        
        .header p {
            margin: 5px 0 0 0;
            opacity: 0.9;
        }
        
        .controls {
            padding: 20px;
            border-bottom: 1px solid #eee;
            display: flex;
            gap: 10px;
            align-items: center;
        }
        
        .video-section {
            display: flex;
            height: 600px;
        }
        
        .video-container {
            flex: 1;
            background: #000;
            position: relative;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .video-player {
            max-width: 100%;
            max-height: 100%;
        }
        
        .video-placeholder {
            color: #666;
            font-size: 18px;
        }
        
        .cues-panel {
            width: 400px;
            border-left: 1px solid #eee;
            display: flex;
            flex-direction: column;
        }
        
        .cues-header {
            padding: 15px;
            background: #f8f9fa;
            border-bottom: 1px solid #eee;
            font-weight: bold;
        }
        
        .cues-list {
            flex: 1;
            overflow-y: auto;
            padding: 10px;
        }
        
        .cue-item {
            background: #fff;
            border: 1px solid #ddd;
            border-radius: 6px;
            margin-bottom: 10px;
            padding: 12px;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .cue-item:hover {
            border-color: #667eea;
            box-shadow: 0 2px 8px rgba(102, 126, 234, 0.15);
        }
        
        .cue-item.selected {
            border-color: #667eea;
            background: #f8f9ff;
        }
        
        .cue-item.editing {
            border-color: #28a745;
            background: #f8fff8;
        }
        
        .cue-timestamp {
            font-weight: bold;
            color: #667eea;
            font-size: 14px;
        }
        
        .cue-type {
            margin: 5px 0;
        }
        
        .cue-description {
            font-size: 12px;
            color: #666;
            margin-top: 5px;
        }
        
        .cue-confidence {
            font-size: 11px;
            color: #999;
            float: right;
        }
        
        .btn {
            padding: 8px 16px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
            transition: background-color 0.2s;
        }
        
        .btn-primary {
            background: #667eea;
            color: white;
        }
        
        .btn-primary:hover {
            background: #5a6fd8;
        }
        
        .btn-success {
            background: #28a745;
            color: white;
        }
        
        .btn-success:hover {
            background: #218838;
        }
        
        .btn-danger {
            background: #dc3545;
            color: white;
        }
        
        .btn-danger:hover {
            background: #c82333;
        }
        
        .btn-secondary {
            background: #6c757d;
            color: white;
        }
        
        .btn-secondary:hover {
            background: #5a6268;
        }
        
        .edit-form {
            background: #f8f9fa;
            border: 1px solid #ddd;
            border-radius: 6px;
            padding: 15px;
            margin-top: 10px;
            display: none;
        }
        
        .edit-form.active {
            display: block;
        }
        
        .form-group {
            margin-bottom: 15px;
        }
        
        .form-label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
            font-size: 12px;
            color: #333;
        }
        
        .form-control {
            width: 100%;
            padding: 8px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 14px;
        }
        
        .form-control:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.15);
        }
        
        .status-bar {
            padding: 15px 20px;
            background: #f8f9fa;
            border-top: 1px solid #eee;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .status-info {
            font-size: 14px;
            color: #666;
        }
        
        .auto-analyze-section {
            padding: 20px;
            border-bottom: 1px solid #eee;
            background: #f8f9fa;
        }
        
        .analyze-controls {
            display: flex;
            gap: 10px;
            align-items: center;
            margin-bottom: 15px;
        }
        
        .progress-bar {
            width: 100%;
            height: 8px;
            background: #e9ecef;
            border-radius: 4px;
            overflow: hidden;
            display: none;
        }
        
        .progress-bar.active {
            display: block;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #667eea, #764ba2);
            width: 0%;
            transition: width 0.3s ease;
        }
        
        .analysis-status {
            margin-top: 10px;
            font-size: 14px;
            color: #666;
            display: none;
        }
        
        .analysis-status.active {
            display: block;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎬 Video Cue Review Interface</h1>
            <p>Review and edit auto-generated transaction cues</p>
        </div>
        
        <div class="auto-analyze-section">
            <div class="analyze-controls">
                <input type="file" id="videoFile" accept="video/*" style="display: none;">
                <button class="btn btn-primary" onclick="selectVideo()">📁 Select Video</button>
                <button class="btn btn-success" id="analyzeBtn" onclick="analyzeVideo()" disabled>🔍 Auto-Analyze</button>
                <span id="videoName" style="margin-left: 15px; font-weight: bold;"></span>
            </div>
            <div class="progress-bar" id="progressBar">
                <div class="progress-fill" id="progressFill"></div>
            </div>
            <div class="analysis-status" id="analysisStatus"></div>
        </div>
        
        <div class="controls">
            <button class="btn btn-primary" onclick="addNewCue()">➕ Add Cue</button>
            <button class="btn btn-success" onclick="saveMetadata()">💾 Save Metadata</button>
            <button class="btn btn-secondary" onclick="exportMetadata()">📤 Export JSON</button>
            <span style="margin-left: auto; font-size: 14px; color: #666;" id="cueCount">0 cues</span>
        </div>
        
        <div class="video-section">
            <div class="video-container">
                <video class="video-player" id="videoPlayer" controls style="display: none;">
                    Your browser does not support the video tag.
                </video>
                <div class="video-placeholder" id="videoPlaceholder">
                    📹 Select a video file to begin analysis
                </div>
            </div>
            
            <div class="cues-panel">
                <div class="cues-header">
                    Transaction Cues
                </div>
                <div class="cues-list" id="cuesList">
                    <div style="text-align: center; color: #999; padding: 20px;">
                        No cues yet. Upload a video and click "Auto-Analyze" to get started.
                    </div>
                </div>
            </div>
        </div>
        
        <div class="edit-form" id="editForm">
            <h4>Edit Transaction Cue</h4>
            <div class="form-group">
                <label class="form-label">Timestamp (seconds)</label>
                <input type="number" class="form-control" id="editTimestamp" step="0.1">
            </div>
            <div class="form-group">
                <label class="form-label">Transaction Type</label>
                <select class="form-control" id="editType">
                    <option value="purchase">Purchase</option>
                    <option value="return">Return</option>
                    <option value="void">Void</option>
                    <option value="refund">Refund</option>
                </select>
            </div>
            <div class="form-group">
                <label class="form-label">Payment Method</label>
                <select class="form-control" id="editPayment">
                    <option value="Cash">Cash</option>
                    <option value="Credit">Credit Card</option>
                    <option value="Debit">Debit Card</option>
                    <option value="Mobile">Mobile Payment</option>
                    <option value="Gift Card">Gift Card</option>
                </select>
            </div>
            <div class="form-group">
                <label class="form-label">Description</label>
                <input type="text" class="form-control" id="editDescription">
            </div>
            <div style="display: flex; gap: 10px;">
                <button class="btn btn-success" onclick="saveEdit()">✅ Save</button>
                <button class="btn btn-secondary" onclick="cancelEdit()">❌ Cancel</button>
                <button class="btn btn-danger" onclick="deleteCue()" style="margin-left: auto;">🗑️ Delete</button>
            </div>
        </div>
        
        <div class="status-bar">
            <div class="status-info" id="statusInfo">
                Ready to analyze video
            </div>
            <div>
                <button class="btn btn-primary" onclick="testSync()">🎯 Test Sync</button>
            </div>
        </div>
    </div>

    <script>
        let currentVideo = null;
        let videoMetadata = null;
        let currentCues = [];
        let editingCueIndex = -1;
        
        function selectVideo() {
            document.getElementById('videoFile').click();
        }
        
        document.getElementById('videoFile').addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                currentVideo = file;
                document.getElementById('videoName').textContent = file.name;
                document.getElementById('analyzeBtn').disabled = false;
                
                // Load video for playback
                const video = document.getElementById('videoPlayer');
                const url = URL.createObjectURL(file);
                video.src = url;
                video.style.display = 'block';
                document.getElementById('videoPlaceholder').style.display = 'none';
                
                updateStatus(`Video loaded: ${file.name}`);
            }
        });
        
        async function analyzeVideo() {
            if (!currentVideo) {
                alert('Please select a video first');
                return;
            }
            
            updateStatus('Starting video analysis...');
            showProgress(true);
            setProgress(10);
            
            try {
                // Simulate analysis process
                const formData = new FormData();
                formData.append('video_file', currentVideo.name);
                formData.append('max_duration', '300'); // 5 minutes max for UI demo
                
                setProgress(30);
                updateStatus('Analyzing video content...');
                
                // This would make actual API call in real implementation
                // For demo, we'll simulate with setTimeout
                setTimeout(() => {
                    setProgress(60);
                    updateStatus('Detecting transaction moments...');
                    
                    setTimeout(() => {
                        setProgress(80);
                        updateStatus('Processing results...');
                        
                        setTimeout(() => {
                            // Simulate successful analysis
                            const mockCues = generateMockCues();
                            currentCues = mockCues;
                            renderCues();
                            
                            setProgress(100);
                            updateStatus(`Analysis complete! Found ${mockCues.length} transaction cues`);
                            
                            setTimeout(() => {
                                showProgress(false);
                            }, 1000);
                        }, 1000);
                    }, 1500);
                }, 2000);
                
            } catch (error) {
                showProgress(false);
                updateStatus(`Analysis failed: ${error.message}`);
                alert('Analysis failed. Please try again.');
            }
        }
        
        function generateMockCues() {
            // Generate mock cues for demonstration
            return [
                {
                    timestamp: 15.5,
                    transaction_type: 'purchase',
                    payment_method: 'Credit',
                    description: 'Customer checkout begins',
                    confidence: 0.85
                },
                {
                    timestamp: 45.2,
                    transaction_type: 'purchase', 
                    payment_method: 'Cash',
                    description: 'Items being scanned',
                    confidence: 0.72
                },
                {
                    timestamp: 78.8,
                    transaction_type: 'return',
                    payment_method: 'Credit',
                    description: 'Customer return process',
                    confidence: 0.68
                },
                {
                    timestamp: 120.3,
                    transaction_type: 'purchase',
                    payment_method: 'Mobile',
                    description: 'Payment processing',
                    confidence: 0.91
                }
            ];
        }
        
        function renderCues() {
            const cuesList = document.getElementById('cuesList');
            
            if (currentCues.length === 0) {
                cuesList.innerHTML = '<div style="text-align: center; color: #999; padding: 20px;">No cues detected</div>';
                document.getElementById('cueCount').textContent = '0 cues';
                return;
            }
            
            cuesList.innerHTML = '';
            
            currentCues.forEach((cue, index) => {
                const cueElement = document.createElement('div');
                cueElement.className = 'cue-item';
                cueElement.onclick = () => selectCue(index);
                
                cueElement.innerHTML = `
                    <div class="cue-timestamp">${formatTime(cue.timestamp)}</div>
                    <div class="cue-type">${cue.transaction_type} - ${cue.payment_method}</div>
                    <div class="cue-description">${cue.description}</div>
                    <div class="cue-confidence">Confidence: ${(cue.confidence * 100).toFixed(0)}%</div>
                `;
                
                cuesList.appendChild(cueElement);
            });
            
            document.getElementById('cueCount').textContent = `${currentCues.length} cues`;
        }
        
        function selectCue(index) {
            // Clear previous selection
            document.querySelectorAll('.cue-item').forEach(item => {
                item.classList.remove('selected');
            });
            
            // Select new cue
            document.querySelectorAll('.cue-item')[index].classList.add('selected');
            
            // Jump video to timestamp
            const video = document.getElementById('videoPlayer');
            video.currentTime = currentCues[index].timestamp;
            
            // Edit cue
            editCue(index);
        }
        
        function editCue(index) {
            editingCueIndex = index;
            const cue = currentCues[index];
            
            document.getElementById('editTimestamp').value = cue.timestamp;
            document.getElementById('editType').value = cue.transaction_type;
            document.getElementById('editPayment').value = cue.payment_method;
            document.getElementById('editDescription').value = cue.description;
            
            document.getElementById('editForm').classList.add('active');
            
            // Highlight editing cue
            document.querySelectorAll('.cue-item')[index].classList.add('editing');
        }
        
        function saveEdit() {
            if (editingCueIndex === -1) return;
            
            const cue = currentCues[editingCueIndex];
            cue.timestamp = parseFloat(document.getElementById('editTimestamp').value);
            cue.transaction_type = document.getElementById('editType').value;
            cue.payment_method = document.getElementById('editPayment').value;
            cue.description = document.getElementById('editDescription').value;
            
            renderCues();
            cancelEdit();
            updateStatus('Cue updated successfully');
        }
        
        function cancelEdit() {
            editingCueIndex = -1;
            document.getElementById('editForm').classList.remove('active');
            
            // Remove editing highlight
            document.querySelectorAll('.cue-item').forEach(item => {
                item.classList.remove('editing', 'selected');
            });
        }
        
        function deleteCue() {
            if (editingCueIndex === -1) return;
            
            if (confirm('Are you sure you want to delete this cue?')) {
                currentCues.splice(editingCueIndex, 1);
                renderCues();
                cancelEdit();
                updateStatus('Cue deleted');
            }
        }
        
        function addNewCue() {
            const video = document.getElementById('videoPlayer');
            const timestamp = video.currentTime || 0;
            
            const newCue = {
                timestamp: timestamp,
                transaction_type: 'purchase',
                payment_method: 'Cash',
                description: 'New transaction cue',
                confidence: 1.0
            };
            
            currentCues.push(newCue);
            currentCues.sort((a, b) => a.timestamp - b.timestamp);
            
            renderCues();
            updateStatus('New cue added');
        }
        
        function saveMetadata() {
            if (currentCues.length === 0) {
                alert('No cues to save');
                return;
            }
            
            const metadata = {
                video_file: currentVideo ? currentVideo.name : 'unknown.mp4',
                duration: document.getElementById('videoPlayer').duration || 120,
                fps: 30,
                sync_mode: 'cues',
                transaction_cues: currentCues,
                description: `Manual review of ${currentCues.length} transaction cues`
            };
            
            // In real implementation, this would save to the server
            updateStatus(`Metadata saved: ${currentCues.length} cues`);
            alert('Metadata saved successfully!');
        }
        
        function exportMetadata() {
            if (currentCues.length === 0) {
                alert('No cues to export');
                return;
            }
            
            const metadata = {
                video_file: currentVideo ? currentVideo.name : 'unknown.mp4',
                duration: document.getElementById('videoPlayer').duration || 120,
                fps: 30,
                sync_mode: 'cues',
                transaction_cues: currentCues,
                description: `Exported from Video Cue Review Interface`
            };
            
            const blob = new Blob([JSON.stringify(metadata, null, 2)], {type: 'application/json'});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `${metadata.video_file.replace(/\\.[^/.]+$/, '')}_metadata.json`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            
            updateStatus('Metadata exported to JSON file');
        }
        
        function testSync() {
            if (currentCues.length === 0) {
                alert('No cues to test');
                return;
            }
            
            const video = document.getElementById('videoPlayer');
            
            // Test sync by jumping through each cue
            let cueIndex = 0;
            const testNextCue = () => {
                if (cueIndex >= currentCues.length) {
                    updateStatus('Sync test completed');
                    return;
                }
                
                const cue = currentCues[cueIndex];
                video.currentTime = cue.timestamp;
                
                updateStatus(`Testing cue ${cueIndex + 1}/${currentCues.length}: ${cue.description}`);
                
                setTimeout(() => {
                    cueIndex++;
                    testNextCue();
                }, 2000);
            };
            
            testNextCue();
        }
        
        function formatTime(seconds) {
            const mins = Math.floor(seconds / 60);
            const secs = (seconds % 60).toFixed(1);
            return `${mins}:${secs.padStart(4, '0')}`;
        }
        
        function updateStatus(message) {
            document.getElementById('statusInfo').textContent = message;
        }
        
        function showProgress(show) {
            const progressBar = document.getElementById('progressBar');
            const status = document.getElementById('analysisStatus');
            
            if (show) {
                progressBar.classList.add('active');
                status.classList.add('active');
            } else {
                progressBar.classList.remove('active');
                status.classList.remove('active');
            }
        }
        
        function setProgress(percent) {
            document.getElementById('progressFill').style.width = percent + '%';
            document.getElementById('analysisStatus').textContent = `Analysis progress: ${percent}%`;
        }
        
        // Initialize
        updateStatus('Ready to analyze video');
    </script>
</body>
</html>
"""

def create_video_cue_review_page():
    """Create the video cue review HTML page"""
    
    from pathlib import Path
    
    # Create templates directory if it doesn't exist
    templates_dir = Path(__file__).parent / "app" / "templates"
    templates_dir.mkdir(parents=True, exist_ok=True)
    
    # Write the HTML file
    review_page_path = templates_dir / "video_cue_review.html"
    
    with open(review_page_path, 'w', encoding='utf-8') as f:
        f.write(video_cue_review_html)
    
    return review_page_path

if __name__ == "__main__":
    page_path = create_video_cue_review_page()
    print(f"Video Cue Review page created: {page_path}")
    print(f"Open this file in a web browser to use the interface")