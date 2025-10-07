/**
 * Vertical Control Center - Advanced Stream & Transaction Management
 * This system provides independent control over Banking, QSR, and Retail verticals
 */

// Configuration for each vertical
const VERTICAL_CONFIG = {
  banking: {
    name: "Banking",
    streamCount: 5,
    baseStreamNum: 1, // streams 1-5
    color: "#1e3c72",
    defaultVideo: "banking_teller.mp4",
    rtspBase: "rtsp://192.168.1.10:8554",
  },
  qsr: {
    name: "QSR",
    streamCount: 5,
    baseStreamNum: 6, // streams 6-10
    color: "#ff6b6b",
    defaultVideo: "qsr_restaurant.mp4",
    rtspBase: "rtsp://192.168.1.10:8554",
  },
  retail: {
    name: "Retail",
    streamCount: 5,
    baseStreamNum: 11, // streams 11-15
    color: "#667eea",
    defaultVideo: "retail_checkout.mp4",
    rtspBase: "rtsp://192.168.1.10:8554",
  },
};

let verticalStatus = {
  banking: {
    active: false,
    streams: {},
    stats: { transactions: 0, uptime: 0 },
  },
  qsr: { active: false, streams: {}, stats: { transactions: 0, uptime: 0 } },
  retail: { active: false, streams: {}, stats: { transactions: 0, uptime: 0 } },
};

let uptimeInterval;

// Initialize the page
document.addEventListener("DOMContentLoaded", function () {
  console.log("🚀 Vertical Control Center Loading...");
  initializeVerticals();
  loadVerticalVideos();
  startUptimeCounter();
  refreshStatus();

  // Auto-refresh every 30 seconds
  setInterval(refreshStatus, 30000);
});

/**
 * Initialize all vertical stream grids
 */
function initializeVerticals() {
  Object.keys(VERTICAL_CONFIG).forEach((verticalType) => {
    createStreamGrid(verticalType);
  });
}

/**
 * Create the stream grid for a vertical
 */
function createStreamGrid(verticalType) {
  const config = VERTICAL_CONFIG[verticalType];
  const container = document.getElementById(`${verticalType}-streams`);

  container.innerHTML = "";

  for (let i = 0; i < config.streamCount; i++) {
    const streamNum = config.baseStreamNum + i;
    const streamId = `${verticalType}_stream_${streamNum}`;

    const streamCard = document.createElement("div");
    streamCard.className = "stream-card";
    streamCard.innerHTML = `
            <div class="d-flex justify-content-between align-items-center mb-2">
                <h6><i class="bi bi-camera-video"></i> Stream ${streamNum}</h6>
                <div>
                    <span class="stream-status status-stopped" id="${streamId}-status"></span>
                    <span class="badge bg-secondary" id="${streamId}-viewers">0 viewers</span>
                </div>
            </div>
            
            <div class="mb-2">
                <label class="form-label">Video File</label>
                <select class="form-select video-selector" id="${streamId}-video">
                    <option value="">Select video...</option>
                </select>
            </div>
            
            <div class="row mb-2">
                <div class="col-6">
                    <label class="form-label">Resolution</label>
                    <select class="form-select" id="${streamId}-resolution">
                        <option value="1920x1080">1920x1080 (1080p)</option>
                        <option value="1280x720" selected>1280x720 (720p)</option>
                        <option value="854x480">854x480 (480p)</option>
                    </select>
                </div>
                <div class="col-6">
                    <label class="form-label">FPS</label>
                    <select class="form-select" id="${streamId}-fps">
                        <option value="60">60 FPS</option>
                        <option value="30" selected>30 FPS</option>
                        <option value="15">15 FPS</option>
                    </select>
                </div>
            </div>
            
            <div class="d-flex gap-2">
                <button class="btn btn-success btn-sm flex-fill" onclick="startStream('${verticalType}', ${streamNum})">
                    <i class="bi bi-play-fill"></i> Start
                </button>
                <button class="btn btn-danger btn-sm flex-fill" onclick="stopStream('${verticalType}', ${streamNum})">
                    <i class="bi bi-stop-fill"></i> Stop
                </button>
                <button class="btn btn-info btn-sm" onclick="testStream('${verticalType}', ${streamNum})" title="Test Stream">
                    <i class="bi bi-eye"></i>
                </button>
            </div>
            
            <div class="mt-2">
                <small class="text-muted">
                    URL: <code>${config.rtspBase}/stream${streamNum}</code>
                </small>
            </div>
        `;

    container.appendChild(streamCard);

    // Initialize stream status
    verticalStatus[verticalType].streams[streamNum] = {
      active: false,
      video: null,
      resolution: "1280x720",
      fps: 30,
      viewers: 0,
    };
  }
}

/**
 * Start all streams for a vertical
 */
async function startVertical(verticalType) {
  console.log(`🎬 Starting all streams for ${verticalType}`);

  try {
    // Update UI to show loading
    const card = document.getElementById(`${verticalType}-card`);
    card.classList.add("active");

    const config = VERTICAL_CONFIG[verticalType];
    const results = [];

    // Start all streams for this vertical
    for (let i = 0; i < config.streamCount; i++) {
      const streamNum = config.baseStreamNum + i;
      const result = await startStream(verticalType, streamNum, false); // false = don't show individual notifications
      results.push(result);
    }

    // Start transaction automation for this vertical
    await startVerticalTransactions(verticalType);

    const successCount = results.filter((r) => r.success).length;
    showNotification(
      `✅ ${config.name} Started: ${successCount}/${config.streamCount} streams active`,
      "success"
    );

    verticalStatus[verticalType].active = true;
    updateStats();
  } catch (error) {
    console.error(`Error starting ${verticalType}:`, error);
    showNotification(
      `❌ Failed to start ${verticalType}: ${error.message}`,
      "error"
    );
  }
}

/**
 * Stop all streams for a vertical
 */
async function stopVertical(verticalType) {
  console.log(`🛑 Stopping all streams for ${verticalType}`);

  try {
    const config = VERTICAL_CONFIG[verticalType];
    const results = [];

    // Stop all streams for this vertical
    for (let i = 0; i < config.streamCount; i++) {
      const streamNum = config.baseStreamNum + i;
      const result = await stopStream(verticalType, streamNum, false);
      results.push(result);
    }

    // Stop transaction automation for this vertical
    await stopVerticalTransactions(verticalType);

    // Update UI
    const card = document.getElementById(`${verticalType}-card`);
    card.classList.remove("active");

    const successCount = results.filter((r) => r.success).length;
    showNotification(
      `🛑 ${config.name} Stopped: ${successCount}/${config.streamCount} streams stopped`,
      "info"
    );

    verticalStatus[verticalType].active = false;
    updateStats();
  } catch (error) {
    console.error(`Error stopping ${verticalType}:`, error);
    showNotification(
      `❌ Failed to stop ${verticalType}: ${error.message}`,
      "error"
    );
  }
}

/**
 * Start individual stream
 */
async function startStream(verticalType, streamNum, showNotification = true) {
  const streamId = `${verticalType}_stream_${streamNum}`;
  const config = VERTICAL_CONFIG[verticalType];

  try {
    // Get stream configuration
    const videoFile = document.getElementById(`${streamId}-video`).value;
    const resolution = document.getElementById(`${streamId}-resolution`).value;
    const fps = document.getElementById(`${streamId}-fps`).value;

    if (!videoFile) {
      throw new Error("Please select a video file");
    }

    // Update status to loading
    const statusElement = document.getElementById(`${streamId}-status`);
    statusElement.className = "stream-status status-loading";

    // Construct RTSP URL
    const rtspUrl = `${config.rtspBase}/stream${streamNum}`;

    // Call your existing RTSP API
    const response = await fetch("/api/rtsp/streams/start", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        video: videoFile,
        url: rtspUrl,
        resolution: resolution,
        fps: parseInt(fps),
      }),
    });

    if (response.ok) {
      const result = await response.json();

      // Update status to running
      statusElement.className = "stream-status status-running";

      // Update internal state
      verticalStatus[verticalType].streams[streamNum] = {
        active: true,
        video: videoFile,
        resolution: resolution,
        fps: parseInt(fps),
        viewers: 0,
      };

      if (showNotification) {
        showNotification(
          `🎬 Stream ${streamNum} started successfully`,
          "success"
        );
      }

      return { success: true, streamNum };
    } else {
      throw new Error(`Failed to start stream: ${response.status}`);
    }
  } catch (error) {
    console.error(`Error starting stream ${streamNum}:`, error);

    // Update status to stopped
    const statusElement = document.getElementById(`${streamId}-status`);
    statusElement.className = "stream-status status-stopped";

    if (showNotification) {
      showNotification(
        `❌ Failed to start stream ${streamNum}: ${error.message}`,
        "error"
      );
    }

    return { success: false, streamNum, error: error.message };
  }
}

/**
 * Stop individual stream
 */
async function stopStream(verticalType, streamNum, showNotification = true) {
  const streamId = `${verticalType}_stream_${streamNum}`;
  const config = VERTICAL_CONFIG[verticalType];

  try {
    // Construct RTSP URL
    const rtspUrl = `${config.rtspBase}/stream${streamNum}`;

    // Call your existing RTSP API
    const response = await fetch("/api/rtsp/streams/stop", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: rtspUrl }),
    });

    if (response.ok) {
      // Update status to stopped
      const statusElement = document.getElementById(`${streamId}-status`);
      statusElement.className = "stream-status status-stopped";

      // Update internal state
      verticalStatus[verticalType].streams[streamNum].active = false;

      if (showNotification) {
        showNotification(`🛑 Stream ${streamNum} stopped`, "info");
      }

      return { success: true, streamNum };
    } else {
      throw new Error(`Failed to stop stream: ${response.status}`);
    }
  } catch (error) {
    console.error(`Error stopping stream ${streamNum}:`, error);

    if (showNotification) {
      showNotification(
        `❌ Failed to stop stream ${streamNum}: ${error.message}`,
        "error"
      );
    }

    return { success: false, streamNum, error: error.message };
  }
}

/**
 * Test stream (open in new window)
 */
function testStream(verticalType, streamNum) {
  const config = VERTICAL_CONFIG[verticalType];
  const rtspUrl = `${config.rtspBase}/stream${streamNum}`;

  // Open RTSP URL in VLC or default player
  const vlcUrl = `vlc://${rtspUrl}`;
  window.open(vlcUrl, "_blank");

  showNotification(`🔍 Opening stream ${streamNum} in media player`, "info");
}

/**
 * Start transaction automation for vertical
 */
async function startVerticalTransactions(verticalType) {
  try {
    const frequency = document.getElementById(
      `${verticalType}-frequency`
    ).value;
    const items = document.getElementById(`${verticalType}-items`).value;

    // Use your existing automation API but with vertical-specific settings
    const response = await fetch("/api/automation/start-vertical", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        vertical: verticalType,
        frequency: parseInt(frequency),
        itemsPerTransaction: parseInt(items),
        schedule: "24/7", // Run continuously
      }),
    });

    if (!response.ok) {
      throw new Error(`Failed to start transactions: ${response.status}`);
    }

    console.log(`✅ Started ${verticalType} transaction automation`);
  } catch (error) {
    console.error(`Error starting ${verticalType} transactions:`, error);
    // Don't fail the whole vertical start if transactions fail
  }
}

/**
 * Stop transaction automation for vertical
 */
async function stopVerticalTransactions(verticalType) {
  try {
    const response = await fetch(
      `/api/automation/stop-vertical/${verticalType}`,
      {
        method: "POST",
      }
    );

    if (!response.ok) {
      throw new Error(`Failed to stop transactions: ${response.status}`);
    }

    console.log(`🛑 Stopped ${verticalType} transaction automation`);
  } catch (error) {
    console.error(`Error stopping ${verticalType} transactions:`, error);
  }
}

/**
 * Load available videos for each vertical
 */
async function loadVerticalVideos() {
  try {
    const response = await fetch("/api/videos/list");
    const videos = await response.json();

    // Populate video selectors for each vertical
    Object.keys(VERTICAL_CONFIG).forEach((verticalType) => {
      const config = VERTICAL_CONFIG[verticalType];

      for (let i = 0; i < config.streamCount; i++) {
        const streamNum = config.baseStreamNum + i;
        const streamId = `${verticalType}_stream_${streamNum}`;
        const selector = document.getElementById(`${streamId}-video`);

        // Clear existing options
        selector.innerHTML = '<option value="">Select video...</option>';

        // Add videos (filter by vertical if they're organized in folders)
        videos.forEach((video) => {
          const option = document.createElement("option");
          option.value = video.filename;
          option.textContent = video.display_name || video.filename;
          selector.appendChild(option);
        });
      }
    });
  } catch (error) {
    console.error("Error loading videos:", error);
  }
}

/**
 * Upload videos for a specific vertical
 */
function uploadVerticalVideo(verticalType) {
  document.getElementById("upload-vertical").textContent =
    VERTICAL_CONFIG[verticalType].name;
  const modal = new bootstrap.Modal(
    document.getElementById("videoUploadModal")
  );
  modal.show();
}

/**
 * Handle video upload
 */
async function uploadVideos() {
  const fileInput = document.getElementById("videoFile");
  const files = fileInput.files;
  const verticalType = document
    .getElementById("upload-vertical")
    .textContent.toLowerCase();

  if (files.length === 0) {
    showNotification("Please select video files to upload", "warning");
    return;
  }

  const progressBar = document.querySelector(".progress-bar");
  const progressContainer = document.querySelector(".upload-progress");
  progressContainer.style.display = "block";

  try {
    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      const formData = new FormData();
      formData.append("file", file);
      formData.append("vertical", verticalType);

      const response = await fetch("/api/videos/upload", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Failed to upload ${file.name}`);
      }

      // Update progress
      const progress = ((i + 1) / files.length) * 100;
      progressBar.style.width = `${progress}%`;
    }

    showNotification(
      `✅ Uploaded ${files.length} video(s) successfully`,
      "success"
    );

    // Reload video lists
    await loadVerticalVideos();

    // Close modal
    bootstrap.Modal.getInstance(
      document.getElementById("videoUploadModal")
    ).hide();
  } catch (error) {
    console.error("Upload error:", error);
    showNotification(`❌ Upload failed: ${error.message}`, "error");
  } finally {
    progressContainer.style.display = "none";
    progressBar.style.width = "0%";
  }
}

/**
 * Start all verticals
 */
async function startAllVerticals() {
  showNotification("🚀 Starting all verticals...", "info");

  const promises = Object.keys(VERTICAL_CONFIG).map((verticalType) =>
    startVertical(verticalType)
  );

  await Promise.all(promises);
  showNotification("🎉 All verticals started!", "success");
}

/**
 * Stop all verticals
 */
async function stopAllVerticals() {
  showNotification("🛑 Stopping all verticals...", "info");

  const promises = Object.keys(VERTICAL_CONFIG).map((verticalType) =>
    stopVertical(verticalType)
  );

  await Promise.all(promises);
  showNotification("✅ All verticals stopped", "info");
}

/**
 * Refresh system status
 */
async function refreshStatus() {
  try {
    // Get current stream status from your existing API
    const response = await fetch("/api/rtsp/streams/status");
    const streamStatus = await response.json();

    // Update UI based on actual stream status
    Object.keys(VERTICAL_CONFIG).forEach((verticalType) => {
      const config = VERTICAL_CONFIG[verticalType];

      for (let i = 0; i < config.streamCount; i++) {
        const streamNum = config.baseStreamNum + i;
        const streamId = `${verticalType}_stream_${streamNum}`;
        const rtspUrl = `${config.rtspBase}/stream${streamNum}`;

        const statusElement = document.getElementById(`${streamId}-status`);
        const viewersElement = document.getElementById(`${streamId}-viewers`);

        // Check if this stream is active
        const isActive = streamStatus.streams && streamStatus.streams[rtspUrl];

        if (isActive) {
          statusElement.className = "stream-status status-running";
          viewersElement.textContent = `${isActive.viewers || 0} viewers`;
          verticalStatus[verticalType].streams[streamNum].active = true;
        } else {
          statusElement.className = "stream-status status-stopped";
          viewersElement.textContent = "0 viewers";
          verticalStatus[verticalType].streams[streamNum].active = false;
        }
      }
    });

    updateStats();
  } catch (error) {
    console.error("Error refreshing status:", error);
  }
}

/**
 * Update statistics display
 */
function updateStats() {
  let totalStreams = 0;
  let totalTransactions = 0;
  let activeVerticals = 0;

  Object.keys(verticalStatus).forEach((verticalType) => {
    const vertical = verticalStatus[verticalType];

    if (vertical.active) {
      activeVerticals++;
    }

    Object.values(vertical.streams).forEach((stream) => {
      if (stream.active) {
        totalStreams++;
      }
    });

    totalTransactions += vertical.stats.transactions;
  });

  document.getElementById("total-streams").textContent = totalStreams;
  document.getElementById("total-transactions").textContent =
    totalTransactions.toLocaleString();
  document.getElementById("total-verticals").textContent = activeVerticals;
}

/**
 * Start uptime counter
 */
function startUptimeCounter() {
  const startTime = Date.now();

  uptimeInterval = setInterval(() => {
    const uptime = Date.now() - startTime;
    const seconds = Math.floor(uptime / 1000) % 60;
    const minutes = Math.floor(uptime / (1000 * 60)) % 60;
    const hours = Math.floor(uptime / (1000 * 60 * 60));

    const uptimeStr = `${hours.toString().padStart(2, "0")}:${minutes
      .toString()
      .padStart(2, "0")}:${seconds.toString().padStart(2, "0")}`;
    document.getElementById("uptime").textContent = uptimeStr;
  }, 1000);
}

/**
 * Show notification
 */
function showNotification(message, type = "info") {
  // Create notification element
  const notification = document.createElement("div");
  notification.className = `alert alert-${
    type === "error" ? "danger" : type
  } alert-dismissible fade show position-fixed`;
  notification.style.cssText =
    "top: 20px; right: 20px; z-index: 9999; min-width: 300px;";
  notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

  document.body.appendChild(notification);

  // Auto-remove after 5 seconds
  setTimeout(() => {
    if (notification.parentNode) {
      notification.remove();
    }
  }, 5000);
}

// Global functions for HTML onclick handlers
window.startVertical = startVertical;
window.stopVertical = stopVertical;
window.startStream = startStream;
window.stopStream = stopStream;
window.testStream = testStream;
window.uploadVerticalVideo = uploadVerticalVideo;
window.uploadVideos = uploadVideos;
window.startAllVerticals = startAllVerticals;
window.stopAllVerticals = stopAllVerticals;
window.refreshStatus = refreshStatus;
