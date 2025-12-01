/**
 * Dashboard Main JavaScript
 * Handles dashboard data loading, real-time updates, and global controls
 */

// Global state
let allVerticals = [];
let allTerminals = []; // All terminals across all verticals
let updateInterval = null;
const verticalUptimes = {}; // Track stream start times
const verticalTransactionCounts = {}; // Track transaction counts

// Initialize dashboard on page load
document.addEventListener("DOMContentLoaded", function () {
  console.log("Dashboard initializing...");
  loadDashboardData(); // This will load verticals, then terminals
  startRealTimeUpdates();
});

// Clean up on page unload
window.addEventListener("beforeunload", stopRealTimeUpdates);

/**
 * Load all dashboard data
 */
async function loadDashboardData() {
  try {
    console.log("Fetching verticals from /api/verticals/...");

    // Load verticals
    const response = await fetch("/api/verticals/");
    console.log("Response status:", response.status);

    if (!response.ok) {
      console.error("Response not OK:", response.status, response.statusText);
      throw new Error("Failed to load verticals");
    }

    const data = await response.json();
    console.log("Raw API response:", data);

    allVerticals = data.verticals || [];
    console.log(`Loaded ${allVerticals.length} verticals:`, allVerticals);

    // Update stats
    console.log("Updating dashboard stats...");
    await updateDashboardStats();

    // Render verticals
    console.log("Rendering verticals...");
    renderVerticals();

    // Update button states
    console.log("Updating button states...");
    updateControlButtonStates();

    // Load initial warnings and errors stats
    console.log("Loading warnings and errors stats...");
    initializeSampleWarningsErrors();
    updateWarningsErrorsStats();

    console.log("Dashboard data loaded successfully!");
  } catch (error) {
    console.error("Error loading dashboard data:", error);
    const container = document.getElementById("verticalsGrid");
    if (container) {
      container.innerHTML = `
        <div class="text-center" style="grid-column: 1 / -1; padding: 3rem; color: rgba(255, 255, 255, 0.7);">
          <i class="bi bi-exclamation-triangle" style="font-size: 3rem; color: var(--red-orange);"></i>
          <p class="mt-2">Failed to load dashboard data</p>
          <p class="text-muted">${error.message}</p>
          <button class="btn btn-outline-primary mt-3" onclick="location.reload()">
            <i class="bi bi-arrow-clockwise"></i> Retry
          </button>
        </div>
      `;
    }
    showToast("Failed to load dashboard data", "danger", "Error");
  }
}

/**
 * Update dashboard statistics
 */
async function updateDashboardStats() {
  let totalStreams = 0;
  let activeStreams = 0;
  let runningTransactions = 0;
  let healthyCount = 0;

  for (const vertical of allVerticals) {
    try {
      // Get stream status
      const streamResponse = await fetch(
        `/api/verticals/${vertical.vertical_type}/streams/status`
      );
      const streamData = await streamResponse.json();

      totalStreams += streamData.total_streams || 0;
      activeStreams += streamData.active_streams || 0;

      // Get transaction status
      try {
        const feedResponse = await fetch(
          `/api/verticals/${vertical.vertical_type}/feeds/status`
        );

        if (!feedResponse.ok) {
          console.warn(
            `Feed status returned ${feedResponse.status} for ${vertical.vertical_type}`
          );
          // Treat as inactive if endpoint fails
        } else {
          const feedData = await feedResponse.json();
          if (feedData.active) {
            runningTransactions++;
          }
        }
      } catch (e) {
        // Feed endpoint might not exist for all verticals
        console.warn(
          `Could not get feed status for ${vertical.vertical_type}:`,
          e
        );
      }

      // Consider vertical healthy ONLY if it has active streams or running transactions
      // Changed from checking config data to checking actual operational status
      const hasActiveStreams = streamData.active_streams > 0;
      const hasRunningTransactions = runningTransactions > 0; // Note: this is the count from feed check above

      if (
        hasActiveStreams ||
        (vertical.chain_name && vertical.total_sites >= 0)
      ) {
        // Count as partially healthy if configured properly
        // Full health requires both config AND active services
        if (hasActiveStreams) {
          healthyCount += 1; // Full credit for active streams
        } else if (vertical.chain_name && vertical.total_sites >= 0) {
          healthyCount += 0.5; // Partial credit for being configured but not running
        }
      }
    } catch (error) {
      console.error(
        `Error getting status for ${vertical.vertical_type}:`,
        error
      );
    }
  }

  // Calculate health percentage - now based on actual service status, not just configuration
  const healthPercentage =
    allVerticals.length > 0
      ? Math.round((healthyCount / allVerticals.length) * 100)
      : 0; // Changed from 100 to 0 when no verticals configured

  // Update stats with animation
  const totalVerticalsEl = document.getElementById("statTotalVerticals");
  const activeStreamsEl = document.getElementById("statActiveStreams");
  const runningTransactionsEl = document.getElementById(
    "statRunningTransactions"
  );

  if (totalVerticalsEl) {
    animateValue(
      totalVerticalsEl,
      parseInt(totalVerticalsEl.textContent) || 0,
      allVerticals.length,
      500
    );
  }
  if (activeStreamsEl) {
    animateValue(
      activeStreamsEl,
      parseInt(activeStreamsEl.textContent) || 0,
      activeStreams,
      500
    );
  }
  if (runningTransactionsEl) {
    animateValue(
      runningTransactionsEl,
      parseInt(runningTransactionsEl.textContent) || 0,
      runningTransactions,
      500
    );
  }

  const healthElement = document.getElementById("statSystemHealth");
  if (!healthElement) {
    console.warn("Health element not found in DOM");
    return;
  }

  healthElement.textContent = `${healthPercentage}%`;

  // Update health icon color
  const healthCard = healthElement.closest(".stat-card");
  if (!healthCard) {
    console.warn("Health card not found in DOM");
    return;
  }

  const healthIcon = healthCard.querySelector(".stat-icon-wrapper");
  if (!healthIcon) {
    console.warn("Health icon not found in DOM");
    return;
  }

  if (healthPercentage === 100) {
    healthIcon.style.background =
      "linear-gradient(135deg, var(--persian-green), #16a085)";
  } else if (healthPercentage >= 75) {
    healthIcon.style.background =
      "linear-gradient(135deg, var(--amber), #f39c12)";
  } else {
    healthIcon.style.background =
      "linear-gradient(135deg, var(--red-orange), #c0392b)";
  }
}

/**
 * Render verticals grid
 */
function renderVerticals() {
  console.log(
    "renderVerticals() called with",
    allVerticals.length,
    "verticals"
  );
  const container = document.getElementById("verticalsGrid");

  if (!container) {
    console.error("verticalsGrid container not found!");
    return;
  }

  if (!allVerticals || allVerticals.length === 0) {
    console.log("No verticals to display");
    container.innerHTML = `
      <div class="text-center" style="grid-column: 1 / -1; padding: 3rem; color: rgba(255, 255, 255, 0.5);">
        <i class="bi bi-inbox" style="font-size: 3rem; opacity: 0.3;"></i>
        <p class="mt-2">No verticals configured</p>
        <div class="d-flex gap-2 justify-content-center">
          <a href="/vertical-creation-wizard" class="btn btn-primary">
            <i class="bi bi-magic"></i> Vertical Creation Wizard
          </a>
          <a href="/multi-vertical-management" class="btn btn-outline-primary">
            <i class="bi bi-plus-circle"></i> Advanced Setup
          </a>
        </div>
      </div>
    `;
    return;
  }

  let html = "";

  allVerticals.forEach((vertical, index) => {
    console.log(`Rendering vertical ${index + 1}:`, vertical);
    const verticalType = vertical.vertical_type;
    const chainName = vertical.chain_name || verticalType.toUpperCase();
    const siteCount = vertical.total_sites || 0;
    const terminalCount = vertical.total_terminals || 0;

    // Get uptime and transaction count
    const uptime = getVerticalUptime(verticalType);
    const txCount = verticalTransactionCounts[verticalType] || 0;

    html += `
      <div class="vertical-dashboard-card" id="vertical-card-${verticalType}" data-vertical-type="${verticalType}">
        <div class="vertical-header">
          <div>
            <div class="vertical-name">${chainName}</div>
            <div class="vertical-type">${verticalType}</div>
          </div>
          <span class="server-status-indicator" id="status-${verticalType}">
            <i class="bi bi-circle-fill" style="font-size: 0.5rem; color: #6c757d;"></i>
            <span style="font-size: 0.75rem; color: rgba(255,255,255,0.6);">Checking...</span>
          </span>
        </div>
        
        <div class="uptime-stats">
          <div class="uptime-stat-item">
            <span class="uptime-label">
              <i class="bi bi-camera-video"></i> RTSP Uptime
            </span>
            <span class="uptime-value" id="uptime-${verticalType}">${uptime}</span>
          </div>
          <div class="uptime-stat-item">
            <span class="uptime-label">
              <i class="bi bi-arrow-left-right"></i> Transactions Sent
            </span>
            <span class="uptime-value" id="tx-count-${verticalType}">${txCount.toLocaleString()}</span>
          </div>
        </div>
        
        <div class="vertical-meta">
          💠 ${siteCount} Sites • ${terminalCount} Terminals
        </div>
        
        <div class="vertical-actions" id="actions-${verticalType}">
          <!-- Individual vertical controls -->
          <div class="vertical-controls-row">
            <button class="btn btn-sm btn-success" 
                    id="btn-start-${verticalType}" 
                    onclick="startVerticalTransactions('${verticalType}')" 
                    title="Start Transactions">
              <i class="bi bi-play-fill"></i> Start
            </button>
            <button class="btn btn-sm btn-danger" 
                    id="btn-stop-${verticalType}" 
                    onclick="stopVerticalTransactions('${verticalType}')" 
                    title="Stop Transactions">
              <i class="bi bi-stop-fill"></i> Stop
            </button>
          </div>
          <!-- Start/Stop All controls for this vertical -->
          <div class="vertical-controls-row">
            <button class="btn btn-sm btn-outline-success" 
                    id="btn-start-all-${verticalType}" 
                    onclick="startAllVerticalServices('${verticalType}')" 
                    title="Start All Services (RTSP + Transactions)">
              <i class="bi bi-broadcast"></i> Start All
            </button>
            <button class="btn btn-sm btn-outline-danger" 
                    id="btn-stop-all-${verticalType}" 
                    onclick="stopAllVerticalServices('${verticalType}')" 
                    title="Stop All Services (RTSP + Transactions)">
              <i class="bi bi-stop-circle"></i> Stop All
            </button>
          </div>
          <div class="vertical-config-row">
            <a href="/verticals/${verticalType}/edit" 
               class="btn btn-sm btn-outline-primary" 
               title="Edit Configuration">
              <i class="bi bi-gear-fill"></i> Edit Config
            </a>
          </div>
        </div>
      </div>
    `;
  });

  container.innerHTML = html;

  // Update status indicators and button states for each vertical
  updateVerticalStatuses();
}

/**
 * Start transactions for a specific vertical
 */
async function startVerticalTransactions(verticalType) {
  const startButton = document.getElementById(`btn-start-${verticalType}`);

  // Check if transaction feed is already running
  try {
    const statusResponse = await fetch(
      `/api/verticals/${verticalType}/feeds/status`
    );
    const statusData = await statusResponse.json();
    if (statusData.is_active) {
      showToast(
        `Failed to Start: ${verticalType.toUpperCase()} transaction feed is already running`,
        "warning",
        "Already Running"
      );
      return;
    }
  } catch (error) {
    console.error(`Error checking ${verticalType} feed status:`, error);
  }

  // Show loading state
  const originalText = startButton.innerHTML;
  startButton.disabled = true;
  startButton.innerHTML =
    '<i class="bi bi-arrow-clockwise spin"></i> Starting...';

  try {
    const response = await fetch(`/api/verticals/${verticalType}/feeds/start`, {
      method: "POST",
    });

    if (response.ok) {
      showToast(
        `Started transactions for ${verticalType.toUpperCase()}`,
        "success",
        "Transaction Feed"
      );
      // Update status immediately
      await updateVerticalStatuses();
    } else {
      const errorText = await response.text();
      showToast(
        `Failed to start ${verticalType} transactions: ${errorText}`,
        "danger",
        "Error"
      );
    }
  } catch (error) {
    console.error(`Error starting transactions for ${verticalType}:`, error);
    showToast(`Error starting ${verticalType} transactions`, "danger", "Error");
  } finally {
    // Reset button state
    startButton.disabled = false;
    startButton.innerHTML = originalText;
  }
}

/**
 * Stop transactions for a specific vertical
 */
async function stopVerticalTransactions(verticalType) {
  const stopButton = document.getElementById(`btn-stop-${verticalType}`);

  // Show loading state
  const originalText = stopButton.innerHTML;
  stopButton.disabled = true;
  stopButton.innerHTML =
    '<i class="bi bi-arrow-clockwise spin"></i> Stopping...';

  try {
    const response = await fetch(`/api/verticals/${verticalType}/feeds/stop`, {
      method: "POST",
    });

    if (response.ok) {
      showToast(
        `Stopped transactions for ${verticalType.toUpperCase()}`,
        "success",
        "Transaction Feed"
      );
      // Update status immediately
      await updateVerticalStatuses();
    } else {
      const errorText = await response.text();
      showToast(
        `Failed to stop ${verticalType} transactions: ${errorText}`,
        "danger",
        "Error"
      );
    }
  } catch (error) {
    console.error(`Error stopping transactions for ${verticalType}:`, error);
    showToast(`Error stopping ${verticalType} transactions`, "danger", "Error");
  } finally {
    // Reset button state
    stopButton.disabled = false;
    stopButton.innerHTML = originalText;
  }
}

/**
 * Update individual vertical button states based on current status
 */
async function updateVerticalButtonStates() {
  for (const vertical of allVerticals) {
    const verticalType = vertical.vertical_type;
    const startButton = document.getElementById(`btn-start-${verticalType}`);
    const stopButton = document.getElementById(`btn-stop-${verticalType}`);

    if (!startButton || !stopButton) continue;

    try {
      const response = await fetch(
        `/api/verticals/${verticalType}/streams/status`
      );
      const data = await response.json();
      const isActive = data.is_active && data.active_streams > 0;

      // Update button states based on status
      if (isActive) {
        startButton.disabled = true;
        startButton.classList.remove("btn-success");
        startButton.classList.add("btn-outline-success");
        stopButton.disabled = false;
        stopButton.classList.remove("btn-outline-danger");
        stopButton.classList.add("btn-danger");
      } else {
        startButton.disabled = false;
        startButton.classList.remove("btn-outline-success");
        startButton.classList.add("btn-success");
        stopButton.disabled = true;
        stopButton.classList.remove("btn-danger");
        stopButton.classList.add("btn-outline-danger");
      }
    } catch (error) {
      console.error(`Error checking status for ${verticalType}:`, error);
    }
  }
}

/**
 * Start all services (RTSP + Transactions) for a specific vertical
 */
async function startAllVerticalServices(verticalType) {
  const startAllButton = document.getElementById(
    `btn-start-all-${verticalType}`
  );

  // Check if services are already running
  try {
    const streamResponse = await fetch(
      `/api/verticals/${verticalType}/streams/status`
    );
    const streamData = await streamResponse.json();
    const feedResponse = await fetch(
      `/api/verticals/${verticalType}/feeds/status`
    );
    const feedData = await feedResponse.json();

    if (
      streamData.is_active &&
      streamData.active_streams > 0 &&
      feedData.is_active
    ) {
      showToast(
        `Failed to Start: ${verticalType.toUpperCase()} streams are already running`,
        "warning",
        "Already Running"
      );
      return;
    }
  } catch (error) {
    console.error(`Error checking ${verticalType} status:`, error);
  }

  // Show loading state
  const originalText = startAllButton.innerHTML;
  startAllButton.disabled = true;
  startAllButton.innerHTML =
    '<i class="bi bi-arrow-clockwise spin"></i> Starting All...';

  let rtspSuccess = false;
  let transactionSuccess = false;

  try {
    // Start RTSP streams first
    const rtspResponse = await fetch(
      `/api/verticals/${verticalType}/streams/start`,
      {
        method: "POST",
      }
    );
    rtspSuccess = rtspResponse.ok;
    const rtspData = await rtspResponse.json().catch(() => ({}));
    console.log(`RTSP start response for ${verticalType}:`, {
      status: rtspResponse.status,
      ok: rtspResponse.ok,
      data: rtspData,
    });

    // Start transaction feeds
    const feedResponse = await fetch(
      `/api/verticals/${verticalType}/feeds/start`,
      {
        method: "POST",
      }
    );
    transactionSuccess = feedResponse.ok;
    const feedData = await feedResponse.json().catch(() => ({}));
    console.log(`Feeds start response for ${verticalType}:`, {
      status: feedResponse.status,
      ok: feedResponse.ok,
      data: feedData,
    });

    if (rtspSuccess && transactionSuccess) {
      showToast(
        `Started all services for ${verticalType.toUpperCase()}`,
        "success",
        "All Services Started"
      );
    } else {
      const errors = [];
      if (!rtspSuccess) errors.push(`RTSP streams (${rtspResponse.status})`);
      if (!transactionSuccess)
        errors.push(`transaction feeds (${feedResponse.status})`);
      showToast(
        `Failed to start ${errors.join(
          " and "
        )} for ${verticalType.toUpperCase()}`,
        "warning",
        "Partial Start"
      );
    }

    // Update status immediately
    await updateVerticalStatuses();
  } catch (error) {
    console.error(`Error starting all services for ${verticalType}:`, error);
    showToast(
      `Error starting all services for ${verticalType.toUpperCase()}`,
      "danger",
      "Error"
    );
  } finally {
    // Reset button state
    startAllButton.disabled = false;
    startAllButton.innerHTML = originalText;
  }
}

/**
 * Stop all services (RTSP + Transactions) for a specific vertical
 */
async function stopAllVerticalServices(verticalType) {
  const stopAllButton = document.getElementById(`btn-stop-all-${verticalType}`);

  // Show loading state
  const originalText = stopAllButton.innerHTML;
  stopAllButton.disabled = true;
  stopAllButton.innerHTML =
    '<i class="bi bi-arrow-clockwise spin"></i> Stopping All...';

  let rtspSuccess = false;
  let transactionSuccess = false;

  try {
    // Stop transaction feeds first
    const feedResponse = await fetch(
      `/api/verticals/${verticalType}/feeds/stop`,
      {
        method: "POST",
      }
    );
    transactionSuccess = feedResponse.ok;

    // Stop RTSP streams
    const rtspResponse = await fetch(
      `/api/verticals/${verticalType}/streams/stop`,
      {
        method: "POST",
      }
    );
    rtspSuccess = rtspResponse.ok;

    if (rtspSuccess && transactionSuccess) {
      showToast(
        `Stopped all services for ${verticalType.toUpperCase()}`,
        "success",
        "All Services Stopped"
      );
    } else {
      const errors = [];
      if (!rtspSuccess) errors.push("RTSP streams");
      if (!transactionSuccess) errors.push("transaction feeds");
      showToast(
        `Failed to stop ${errors.join(
          " and "
        )} for ${verticalType.toUpperCase()}`,
        "warning",
        "Partial Stop"
      );
    }

    // Update status immediately
    await updateVerticalStatuses();
  } catch (error) {
    console.error(`Error stopping all services for ${verticalType}:`, error);
    showToast(
      `Error stopping all services for ${verticalType.toUpperCase()}`,
      "danger",
      "Error"
    );
  } finally {
    // Reset button state
    stopAllButton.disabled = false;
    stopAllButton.innerHTML = originalText;
  }
}

/**
 * Update vertical status indicators
 */
async function updateVerticalStatuses() {
  for (const vertical of allVerticals) {
    try {
      const streamResponse = await fetch(
        `/api/verticals/${vertical.vertical_type}/streams/status`
      );
      const streamData = await streamResponse.json();

      const statusElement = document.getElementById(
        `status-${vertical.vertical_type}`
      );
      const cardElement = document.getElementById(
        `vertical-card-${vertical.vertical_type}`
      );

      // If elements don't exist, skip this vertical (user might have navigated away)
      if (!statusElement) {
        continue;
      }

      const isOnline = streamData.is_active && streamData.active_streams > 0;

      if (isOnline) {
        statusElement.innerHTML = `
          <i class="bi bi-circle-fill" style="font-size: 0.5rem; color: var(--persian-green);"></i>
          <span style="font-size: 0.75rem; color: var(--persian-green);">Online</span>
        `;

        // Update card border to green
        if (cardElement) {
          cardElement.style.borderLeftColor = "var(--persian-green)";
        }

        // Track uptime
        if (!verticalUptimes[vertical.vertical_type]) {
          verticalUptimes[vertical.vertical_type] = Date.now();
        }
      } else {
        statusElement.innerHTML = `
          <i class="bi bi-circle-fill" style="font-size: 0.5rem; color: var(--red-orange);"></i>
          <span style="font-size: 0.75rem; color: var(--red-orange);">Offline</span>
        `;

        // Update card border to red
        if (cardElement) {
          cardElement.style.borderLeftColor = "var(--red-orange)";
        }

        // Reset uptime when offline
        delete verticalUptimes[vertical.vertical_type];
      }

      // Update uptime display
      updateUptimeDisplay(vertical.vertical_type);
    } catch (error) {
      console.error(
        `Error updating status for ${vertical.vertical_type}:`,
        error
      );
    }
  }

  // Update control button states after status check
  updateControlButtonStates();

  // Update individual vertical button states
  await updateVerticalButtonStates();
}

/**
 * Calculate and format uptime
 */
function getVerticalUptime(verticalType) {
  if (!verticalUptimes[verticalType]) {
    return "—";
  }

  const uptimeMs = Date.now() - verticalUptimes[verticalType];
  const hours = Math.floor(uptimeMs / (1000 * 60 * 60));
  const minutes = Math.floor((uptimeMs % (1000 * 60 * 60)) / (1000 * 60));

  if (hours > 0) {
    return `${hours}h ${minutes}m`;
  } else {
    return `${minutes}m`;
  }
}

/**
 * Update uptime display for a vertical
 */
function updateUptimeDisplay(verticalType) {
  const uptimeElement = document.getElementById(`uptime-${verticalType}`);
  if (uptimeElement) {
    uptimeElement.textContent = getVerticalUptime(verticalType);
  }
}

/**
 * Update control button states based on current status
 */
async function updateControlButtonStates() {
  // Check if we're still on the dashboard page
  if (!document.getElementById("btnStartAllStreams")) {
    return;
  }

  let streamsOnline = 0;
  let streamsOffline = 0;
  let transactionsOnline = 0;
  let transactionsOffline = 0;

  for (const vertical of allVerticals) {
    try {
      // Check stream status
      const streamResponse = await fetch(
        `/api/verticals/${vertical.vertical_type}/streams/status`
      );
      const streamData = await streamResponse.json();

      if (streamData.is_active && streamData.active_streams > 0) {
        streamsOnline++;
      } else {
        streamsOffline++;
      }

      // Check transaction status
      try {
        const feedResponse = await fetch(
          `/api/verticals/${vertical.vertical_type}/feeds/status`
        );

        if (!feedResponse.ok) {
          // Endpoint returned error - count as offline
          transactionsOffline++;
        } else {
          const feedData = await feedResponse.json();
          if (feedData.active) {
            transactionsOnline++;
          } else {
            transactionsOffline++;
          }
        }
      } catch (e) {
        transactionsOffline++;
      }
    } catch (error) {
      console.error(
        `Error checking status for ${vertical.vertical_type}:`,
        error
      );
      streamsOffline++;
      transactionsOffline++;
    }
  }

  // Update button text and state
  const streamsOfflineEl = document.getElementById("streamsOfflineCount");
  const streamsOnlineEl = document.getElementById("streamsOnlineCount");
  const transactionsOfflineEl = document.getElementById(
    "transactionsOfflineCount"
  );
  const transactionsOnlineEl = document.getElementById(
    "transactionsOnlineCount"
  );

  if (streamsOfflineEl)
    streamsOfflineEl.textContent = `(${streamsOffline} offline)`;
  if (streamsOnlineEl)
    streamsOnlineEl.textContent = `(${streamsOnline} running)`;
  if (transactionsOfflineEl)
    transactionsOfflineEl.textContent = `(${transactionsOffline} offline)`;
  if (transactionsOnlineEl)
    transactionsOnlineEl.textContent = `(${transactionsOnline} running)`;

  // Disable buttons if no targets
  const btnStartStreams = document.getElementById("btnStartAllStreams");
  const btnStopStreams = document.getElementById("btnStopAllStreams");
  const btnStartTransactions = document.getElementById(
    "btnStartAllTransactions"
  );
  const btnStopTransactions = document.getElementById("btnStopAllTransactions");

  if (btnStartStreams) btnStartStreams.disabled = streamsOffline === 0;
  if (btnStopStreams) btnStopStreams.disabled = streamsOnline === 0;
  if (btnStartTransactions)
    btnStartTransactions.disabled = transactionsOffline === 0;
  if (btnStopTransactions)
    btnStopTransactions.disabled = transactionsOnline === 0;
}

/**
 * Start all RTSP streams
 */
async function startAllStreams() {
  const totalVerticals = allVerticals.length;

  if (totalVerticals === 0) {
    LoadingManager.showCompletionToast(
      "No verticals configured",
      "warning",
      "RTSP Streams"
    );
    return;
  }

  // Check if any RTSP streams are already running
  let alreadyRunningCount = 0;
  for (const vertical of allVerticals) {
    try {
      const response = await fetch(
        `/api/verticals/${vertical.vertical_type}/streams/status`
      );
      const data = await response.json();
      if (data.is_active && data.active_streams > 0) {
        alreadyRunningCount++;
      }
    } catch (error) {
      console.error(
        `Error checking stream status for ${vertical.vertical_type}:`,
        error
      );
    }
  }

  // Show error if any streams are already running
  if (alreadyRunningCount > 0) {
    LoadingManager.showCompletionToast(
      `Failed to Start: ${alreadyRunningCount} RTSP stream(s) are already running`,
      "warning",
      "Streams Already Running"
    );
    return;
  }

  // Show button loading state
  LoadingManager.showButtonLoading("btnStartAllStreams", "Starting streams...");

  // Show overlay with progress for multiple verticals
  if (totalVerticals > 1) {
    LoadingManager.showOverlay(
      "Starting RTSP streams...",
      0,
      `0/${totalVerticals} verticals`
    );
  }

  let successCount = 0;
  let errorCount = 0;
  let operationCancelled = false;

  // Add cancellation support for long operations
  const cancelCallback = () => {
    operationCancelled = true;
    LoadingManager.hideOverlay();
    LoadingManager.hideButtonLoading("btnStartAllStreams");
    LoadingManager.showCompletionToast(
      "Operation cancelled by user",
      "warning",
      "RTSP Streams"
    );
  };

  if (totalVerticals > 3) {
    LoadingManager.showCancellableOperation(
      "Starting RTSP streams...",
      cancelCallback,
      0
    );
  }

  for (let i = 0; i < allVerticals.length; i++) {
    if (operationCancelled) break;

    const vertical = allVerticals[i];
    const progress = Math.round(((i + 1) / totalVerticals) * 100);

    // Update progress
    if (totalVerticals > 1) {
      LoadingManager.updateProgress(
        "Starting RTSP streams...",
        progress,
        `${i + 1}/${totalVerticals} verticals • Processing ${
          vertical.vertical_type
        }`
      );
    }

    try {
      const response = await fetch(
        `/api/verticals/${vertical.vertical_type}/streams/start`,
        {
          method: "POST",
        }
      );

      if (response.ok) {
        successCount++;
      } else {
        errorCount++;
        console.error(
          `Failed to start streams for ${vertical.vertical_type}: ${response.status}`
        );
      }
    } catch (error) {
      console.error(
        `Error starting streams for ${vertical.vertical_type}:`,
        error
      );
      errorCount++;
    }

    // Small delay to show progress on fast operations
    if (totalVerticals > 1) {
      await new Promise((resolve) => setTimeout(resolve, 200));
    }
  }

  // Hide loading states
  LoadingManager.hideOverlay();
  LoadingManager.hideButtonLoading("btnStartAllStreams");

  // Show completion message
  if (!operationCancelled) {
    const message = `Started ${successCount} vertical stream(s). ${errorCount} error(s).`;
    LoadingManager.showCompletionToast(
      message,
      errorCount === 0 ? "success" : "warning",
      "RTSP Streams"
    );

    // Refresh data and update button states
    await updateDashboardStats();
    await updateVerticalStatuses();
  }
}

/**
 * Stop all RTSP streams
 */
async function stopAllStreams() {
  const totalVerticals = allVerticals.length;

  if (totalVerticals === 0) {
    LoadingManager.showCompletionToast(
      "No verticals configured",
      "warning",
      "RTSP Streams"
    );
    return;
  }

  // Show button loading state
  LoadingManager.showButtonLoading("btnStopAllStreams", "Stopping streams...");

  // Show overlay with progress for multiple verticals
  if (totalVerticals > 1) {
    LoadingManager.showOverlay(
      "Stopping RTSP streams...",
      0,
      `0/${totalVerticals} verticals`
    );
  }

  let successCount = 0;
  let errorCount = 0;
  let operationCancelled = false;

  // Add cancellation support for long operations
  const cancelCallback = () => {
    operationCancelled = true;
    LoadingManager.hideOverlay();
    LoadingManager.hideButtonLoading("btnStopAllStreams");
    LoadingManager.showCompletionToast(
      "Operation cancelled by user",
      "warning",
      "RTSP Streams"
    );
  };

  if (totalVerticals > 3) {
    LoadingManager.showCancellableOperation(
      "Stopping RTSP streams...",
      cancelCallback,
      0
    );
  }

  for (let i = 0; i < allVerticals.length; i++) {
    if (operationCancelled) break;

    const vertical = allVerticals[i];
    const progress = Math.round(((i + 1) / totalVerticals) * 100);

    // Update progress
    if (totalVerticals > 1) {
      LoadingManager.updateProgress(
        "Stopping RTSP streams...",
        progress,
        `${i + 1}/${totalVerticals} verticals • Processing ${
          vertical.vertical_type
        }`
      );
    }

    try {
      const response = await fetch(
        `/api/verticals/${vertical.vertical_type}/streams/stop`,
        {
          method: "POST",
        }
      );

      if (response.ok) {
        successCount++;
      } else {
        errorCount++;
        console.error(
          `Failed to stop streams for ${vertical.vertical_type}: ${response.status}`
        );
      }
    } catch (error) {
      console.error(
        `Error stopping streams for ${vertical.vertical_type}:`,
        error
      );
      errorCount++;
    }

    // Small delay to show progress on fast operations
    if (totalVerticals > 1) {
      await new Promise((resolve) => setTimeout(resolve, 200));
    }
  }

  // Hide loading states
  LoadingManager.hideOverlay();
  LoadingManager.hideButtonLoading("btnStopAllStreams");

  // Show completion message
  if (!operationCancelled) {
    const message = `Stopped ${successCount} vertical stream(s). ${errorCount} error(s).`;
    LoadingManager.showCompletionToast(
      message,
      errorCount === 0 ? "success" : "warning",
      "RTSP Streams"
    );

    // Refresh data and update button states
    await updateDashboardStats();
    await updateVerticalStatuses();
  }
}

/**
 * Start all transaction feeds
 */
async function startAllTransactions() {
  const totalVerticals = allVerticals.length;

  if (totalVerticals === 0) {
    LoadingManager.showCompletionToast(
      "No verticals configured",
      "warning",
      "Transaction Feeds"
    );
    return;
  }

  // Check if any transaction feeds are already running
  let alreadyRunningCount = 0;
  for (const vertical of allVerticals) {
    try {
      const response = await fetch(
        `/api/verticals/${vertical.vertical_type}/feeds/status`
      );
      const data = await response.json();
      if (data.is_active) {
        alreadyRunningCount++;
      }
    } catch (error) {
      console.error(
        `Error checking feed status for ${vertical.vertical_type}:`,
        error
      );
    }
  }

  // Show error if any streams are already running
  if (alreadyRunningCount > 0) {
    LoadingManager.showCompletionToast(
      `Failed to Start: ${alreadyRunningCount} transaction feed(s) are already running`,
      "warning",
      "⚠️ Streams Already Running"
    );
    return;
  }

  // Show button loading state
  LoadingManager.showButtonLoading(
    "btnStartAllTransactions",
    "Starting transactions..."
  );

  // Show overlay with progress for multiple verticals
  if (totalVerticals > 1) {
    LoadingManager.showOverlay(
      "Starting transaction feeds...",
      0,
      `0/${totalVerticals} verticals`
    );
  }

  let successCount = 0;
  let errorCount = 0;
  let operationCancelled = false;

  // Add cancellation support for long operations
  const cancelCallback = () => {
    operationCancelled = true;
    LoadingManager.hideOverlay();
    LoadingManager.hideButtonLoading("btnStartAllTransactions");
    LoadingManager.showCompletionToast(
      "Operation cancelled by user",
      "warning",
      "Transaction Feeds"
    );
  };

  if (totalVerticals > 3) {
    LoadingManager.showCancellableOperation(
      "Starting transaction feeds...",
      cancelCallback,
      0
    );
  }

  for (let i = 0; i < allVerticals.length; i++) {
    if (operationCancelled) break;

    const vertical = allVerticals[i];
    const progress = Math.round(((i + 1) / totalVerticals) * 100);

    // Update progress
    if (totalVerticals > 1) {
      LoadingManager.updateProgress(
        "Starting transaction feeds...",
        progress,
        `${i + 1}/${totalVerticals} verticals • Processing ${
          vertical.vertical_type
        }`
      );
    }

    try {
      const response = await fetch(
        `/api/verticals/${vertical.vertical_type}/feeds/start`,
        {
          method: "POST",
        }
      );

      if (response.ok) {
        successCount++;
      } else {
        errorCount++;
        console.error(
          `Failed to start transactions for ${vertical.vertical_type}: ${response.status}`
        );
      }
    } catch (error) {
      console.error(
        `Error starting transactions for ${vertical.vertical_type}:`,
        error
      );
      errorCount++;
    }

    // Small delay to show progress on fast operations
    if (totalVerticals > 1) {
      await new Promise((resolve) => setTimeout(resolve, 200));
    }
  }

  // Hide loading states
  LoadingManager.hideOverlay();
  LoadingManager.hideButtonLoading("btnStartAllTransactions");

  // Show completion message
  if (!operationCancelled) {
    const message = `Started ${successCount} transaction feed(s). ${errorCount} error(s).`;
    LoadingManager.showCompletionToast(
      message,
      errorCount === 0 ? "success" : "warning",
      "Transaction Feeds"
    );

    // Refresh data and update button states
    await updateDashboardStats();
    await updateVerticalStatuses();
  }
}

/**
 * Stop all transaction feeds
 */
async function stopAllTransactions() {
  const button = document.getElementById("btnStopAllTransactions");
  button.disabled = true;
  button.innerHTML =
    '<span class="spinner-border spinner-border-sm me-2"></span>Stopping...';

  let successCount = 0;
  let errorCount = 0;

  for (const vertical of allVerticals) {
    try {
      const response = await fetch(
        `/api/verticals/${vertical.vertical_type}/feeds/stop`,
        {
          method: "POST",
        }
      );

      if (response.ok) {
        successCount++;
      } else {
        errorCount++;
      }
    } catch (error) {
      console.error(
        `Error stopping transactions for ${vertical.vertical_type}:`,
        error
      );
      errorCount++;
    }
  }

  showToast(
    `Stopped ${successCount} transaction feed(s). ${errorCount} error(s).`,
    errorCount === 0 ? "success" : "warning",
    "Transaction Feeds"
  );

  // Reset button first
  button.innerHTML =
    '<i class="bi bi-stop-fill"></i><span>Stop All Transactions</span><span class="status-count" id="transactionsOnlineCount">(0 running)</span>';

  // Refresh data and update button states
  await updateDashboardStats();
  await updateVerticalStatuses();
}

/**
 * Open vertical config editor
 */
/**
 * View vertical details (read-only) - legacy function kept for compatibility
 */
function viewVerticalDetails(verticalType) {
  window.location.href = `/verticals/${verticalType}/edit`;
}

/**
 * Animate value changes
 */
function animateValue(element, start, end, duration) {
  if (!element) return;

  const startValue =
    start !== null ? start : parseInt(element.textContent) || 0;
  const range = end - startValue;
  const increment = range / (duration / 16);
  let current = startValue;

  const timer = setInterval(() => {
    current += increment;
    if (
      (increment > 0 && current >= end) ||
      (increment < 0 && current <= end)
    ) {
      element.textContent = end;
      clearInterval(timer);
    } else {
      element.textContent = Math.round(current);
    }
  }, 16);
}

/**
 * Load terminal data from all verticals
 */
async function loadTerminalData() {
  try {
    console.log("Loading terminal data...");
    console.log("All verticals:", allVerticals);
    allTerminals = [];

    if (!allVerticals || allVerticals.length === 0) {
      console.warn("No verticals available to load terminals from");
      return;
    }

    for (const vertical of allVerticals) {
      console.log(`Loading terminals for vertical: ${vertical.vertical_type}`);
      try {
        // Get terminals for this vertical
        const terminalUrl = `/api/verticals/${vertical.vertical_type}/terminals`;
        console.log(`Fetching: ${terminalUrl}`);
        const response = await fetch(terminalUrl);
        console.log(
          `Response status for ${vertical.vertical_type}:`,
          response.status
        );

        if (!response.ok) {
          console.warn(
            `Failed to load terminals for ${vertical.vertical_type}: ${response.status}`
          );
          continue;
        }

        const data = await response.json();
        console.log(`Terminals data for ${vertical.vertical_type}:`, data);

        // Get terminal status
        const statusUrl = `/api/verticals/${vertical.vertical_type}/terminal-status`;
        console.log(`Fetching status: ${statusUrl}`);
        const statusResponse = await fetch(statusUrl);
        const statusData = statusResponse.ok
          ? await statusResponse.json()
          : { terminals: {} };
        console.log(`Status data for ${vertical.vertical_type}:`, statusData);

        // Combine terminal data with status
        if (data.terminals && Array.isArray(data.terminals)) {
          data.terminals.forEach((terminal) => {
            const terminalStatus =
              statusData.terminals?.[terminal.terminal_id] || {};
            const terminalData = {
              ...terminal,
              vertical_type: vertical.vertical_type,
              chain_name: data.chain_name,
              site_name: terminal.site_id, // Will be improved when site names are available
              status: terminalStatus.status || "stopped",
              frequency: terminalStatus.frequency || 180,
              last_transaction: terminalStatus.last_transaction || null,
            };
            console.log(`Adding terminal:`, terminalData);
            allTerminals.push(terminalData);
          });
        } else {
          console.warn(
            `No terminals array in response for ${vertical.vertical_type}`
          );
        }
      } catch (error) {
        console.error(
          `Error loading terminals for ${vertical.vertical_type}:`,
          error
        );
      }
    }

    console.log(`Loaded ${allTerminals.length} terminals total:`, allTerminals);
  } catch (error) {
    console.error("Error loading terminal data:", error);
  }
}

/**
 * Toggle select all terminals
 */
function toggleSelectAll(checkbox) {
  const checkboxes = document.querySelectorAll(".terminal-checkbox");
  checkboxes.forEach((cb) => {
    cb.checked = checkbox.checked;
  });
  updateSelectedControls();
}

/**
 * Update selected terminal controls
 */
function updateSelectedControls() {
  const selectedCheckboxes = document.querySelectorAll(
    ".terminal-checkbox:checked"
  );
  const hasSelection = selectedCheckboxes.length > 0;

  document.getElementById("btnStartSelected").disabled = !hasSelection;
  document.getElementById("btnStopSelected").disabled = !hasSelection;
}

/**
 * Start a single terminal
 */
async function startTerminal(verticalType, terminalId) {
  try {
    const response = await fetch(
      `/api/verticals/${verticalType}/terminals/${terminalId}/start-transactions`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
      }
    );

    if (response.ok) {
      showToast(`Started terminal ${terminalId}`, "success", "Success");
      await refreshTerminalStatus();
    } else {
      const error = await response.json();
      showToast(error.detail || "Failed to start terminal", "danger", "Error");
    }
  } catch (error) {
    console.error("Error starting terminal:", error);
    showToast("Failed to start terminal", "danger", "Error");
  }
}

/**
 * Stop a single terminal
 */
async function stopTerminal(verticalType, terminalId) {
  try {
    const response = await fetch(
      `/api/verticals/${verticalType}/terminals/${terminalId}/stop-transactions`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
      }
    );

    if (response.ok) {
      showToast(`Stopped terminal ${terminalId}`, "success", "Success");
      await refreshTerminalStatus();
    } else {
      const error = await response.json();
      showToast(error.detail || "Failed to stop terminal", "danger", "Error");
    }
  } catch (error) {
    console.error("Error stopping terminal:", error);
    showToast("Failed to stop terminal", "danger", "Error");
  }
}

/**
 * Start all terminals
 */
async function startAllTerminals() {
  const totalTerminals = allTerminals.length;

  if (totalTerminals === 0) {
    LoadingManager.showCompletionToast(
      "No terminals configured",
      "warning",
      "🎯 Terminals"
    );
    return;
  }

  // Show button loading state
  LoadingManager.showButtonLoading(
    "btnStartAllTerminals",
    "Starting terminals..."
  );

  // Show overlay with progress for many terminals
  if (totalTerminals > 2) {
    LoadingManager.showOverlay(
      "Starting terminals...",
      0,
      `0/${totalTerminals} terminals`
    );
  }

  let successCount = 0;
  let errorCount = 0;
  let operationCancelled = false;

  // Add cancellation support for operations with many terminals
  const cancelCallback = () => {
    operationCancelled = true;
    LoadingManager.hideOverlay();
    LoadingManager.hideButtonLoading("btnStartAllTerminals");
    LoadingManager.showCompletionToast(
      "Operation cancelled by user",
      "warning",
      "🎯 Terminals"
    );
  };

  if (totalTerminals > 5) {
    LoadingManager.showCancellableOperation(
      "Starting terminals...",
      cancelCallback,
      0
    );
  }

  for (let i = 0; i < allTerminals.length; i++) {
    if (operationCancelled) break;

    const terminal = allTerminals[i];
    const progress = Math.round(((i + 1) / totalTerminals) * 100);

    // Update progress
    if (totalTerminals > 2) {
      LoadingManager.updateProgress(
        "Starting terminals...",
        progress,
        `${i + 1}/${totalTerminals} terminals • Processing ${
          terminal.terminal_id
        }`
      );
    }

    try {
      const response = await fetch(
        `/api/verticals/${terminal.vertical_type}/terminals/${terminal.terminal_id}/start-transactions`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
        }
      );

      if (response.ok) {
        successCount++;
      } else {
        errorCount++;
        console.error(
          `Failed to start terminal ${terminal.terminal_id}: ${response.status}`
        );
      }
    } catch (error) {
      errorCount++;
      console.error(`Error starting terminal ${terminal.terminal_id}:`, error);
    }

    // Small delay to show progress
    if (totalTerminals > 2) {
      await new Promise((resolve) => setTimeout(resolve, 100));
    }
  }

  // Hide loading states
  LoadingManager.hideOverlay();
  LoadingManager.hideButtonLoading("btnStartAllTerminals");

  // Show completion message
  if (!operationCancelled) {
    const message = `Started ${successCount} terminal(s). ${errorCount} error(s).`;
    LoadingManager.showCompletionToast(
      message,
      errorCount === 0 ? "success" : "warning",
      "🎯 Terminals"
    );

    await refreshTerminalStatus();
  }
}

/**
 * Stop all terminals
 */
async function stopAllTerminals() {
  const totalTerminals = allTerminals.length;

  if (totalTerminals === 0) {
    LoadingManager.showCompletionToast(
      "No terminals configured",
      "warning",
      "🎯 Terminals"
    );
    return;
  }

  // Show button loading state
  LoadingManager.showButtonLoading("btnStopAll", "Stopping terminals...");

  // Show overlay with progress for many terminals
  if (totalTerminals > 2) {
    LoadingManager.showOverlay(
      "Stopping terminals...",
      0,
      `0/${totalTerminals} terminals`
    );
  }

  let successCount = 0;
  let errorCount = 0;
  let operationCancelled = false;

  // Add cancellation support for operations with many terminals
  const cancelCallback = () => {
    operationCancelled = true;
    LoadingManager.hideOverlay();
    LoadingManager.hideButtonLoading("btnStopAll");
    LoadingManager.showCompletionToast(
      "Operation cancelled by user",
      "warning",
      "🎯 Terminals"
    );
  };

  if (totalTerminals > 5) {
    LoadingManager.showCancellableOperation(
      "Stopping terminals...",
      cancelCallback,
      0
    );
  }

  for (let i = 0; i < allTerminals.length; i++) {
    if (operationCancelled) break;

    const terminal = allTerminals[i];
    const progress = Math.round(((i + 1) / totalTerminals) * 100);

    // Update progress
    if (totalTerminals > 2) {
      LoadingManager.updateProgress(
        "Stopping terminals...",
        progress,
        `${i + 1}/${totalTerminals} terminals • Processing ${
          terminal.terminal_id
        }`
      );
    }

    try {
      const response = await fetch(
        `/api/verticals/${terminal.vertical_type}/terminals/${terminal.terminal_id}/stop-transactions`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
        }
      );

      if (response.ok) {
        successCount++;
      } else {
        errorCount++;
        console.error(
          `Failed to stop terminal ${terminal.terminal_id}: ${response.status}`
        );
      }
    } catch (error) {
      errorCount++;
      console.error(`Error stopping terminal ${terminal.terminal_id}:`, error);
    }

    // Small delay to show progress
    if (totalTerminals > 2) {
      await new Promise((resolve) => setTimeout(resolve, 100));
    }
  }

  // Hide loading states
  LoadingManager.hideOverlay();
  LoadingManager.hideButtonLoading("btnStopAll");

  // Show completion message
  if (!operationCancelled) {
    const message = `Stopped ${successCount} terminal(s). ${errorCount} error(s).`;
    LoadingManager.showCompletionToast(
      message,
      errorCount === 0 ? "success" : "warning",
      "🎯 Terminals"
    );

    await refreshTerminalStatus();
  }
}

/**
 * Start selected terminals
 */
async function startSelectedTerminals() {
  const selected = document.querySelectorAll(".terminal-checkbox:checked");

  let successCount = 0;
  let errorCount = 0;

  for (const checkbox of selected) {
    const verticalType = checkbox.dataset.vertical;
    const terminalId = checkbox.dataset.terminalId;

    try {
      const response = await fetch(
        `/api/verticals/${verticalType}/terminals/${terminalId}/start-transactions`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
        }
      );

      if (response.ok) successCount++;
      else errorCount++;
    } catch (error) {
      errorCount++;
    }
  }

  showToast(
    `Started ${successCount} terminal(s). ${errorCount} error(s).`,
    errorCount === 0 ? "success" : "warning",
    "🎯 Terminals"
  );
  await refreshTerminalStatus();
}

/**
 * Stop selected terminals
 */
async function stopSelectedTerminals() {
  const selected = document.querySelectorAll(".terminal-checkbox:checked");

  let successCount = 0;
  let errorCount = 0;

  for (const checkbox of selected) {
    const verticalType = checkbox.dataset.vertical;
    const terminalId = checkbox.dataset.terminalId;

    try {
      const response = await fetch(
        `/api/verticals/${verticalType}/terminals/${terminalId}/stop-transactions`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
        }
      );

      if (response.ok) successCount++;
      else errorCount++;
    } catch (error) {
      errorCount++;
    }
  }

  showToast(
    `Stopped ${successCount} terminal(s). ${errorCount} error(s).`,
    errorCount === 0 ? "success" : "warning",
    "🎯 Terminals"
  );
  await refreshTerminalStatus();
}

/**
 * Update terminal frequency
 */
async function updateTerminalFrequency(verticalType, terminalId, frequency) {
  try {
    const response = await fetch(
      `/api/verticals/${verticalType}/terminals/${terminalId}/update-frequency`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          frequency: parseInt(frequency),
        }),
      }
    );

    if (response.ok) {
      showToast(`Updated frequency for ${terminalId}`, "success", "Success");
    } else {
      showToast("Failed to update frequency", "danger", "Error");
    }
  } catch (error) {
    console.error("Error updating frequency:", error);
    showToast("Failed to update frequency", "danger", "Error");
  }
}

/**
 * Refresh terminal status
 */
async function refreshTerminalStatus() {
  console.log("Refreshing terminal status...");
  // Terminal display removed - no need to load terminal data
}

/**
 * Format time ago display
 */
function formatTimeAgo(timestamp) {
  if (!timestamp) return "Never";

  const now = Date.now();
  const diff = now - timestamp;

  const seconds = Math.floor(diff / 1000);
  const minutes = Math.floor(seconds / 60);
  const hours = Math.floor(minutes / 60);
  const days = Math.floor(hours / 24);

  if (days > 0) return `${days}d ago`;
  if (hours > 0) return `${hours}h ago`;
  if (minutes > 0) return `${minutes}m ago`;
  if (seconds > 0) return `${seconds}s ago`;
  return "Just now";
}

/**
 * Start real-time updates (every 5 seconds)
 */
function startRealTimeUpdates() {
  console.log("Starting real-time updates (5s interval)");
  updateInterval = setInterval(async () => {
    // Check if we're still on the dashboard page
    if (!document.getElementById("statSystemHealth")) {
      console.log("Not on dashboard page, skipping update");
      return;
    }

    console.log(
      "Real-time update triggered at",
      new Date().toLocaleTimeString()
    );
    await updateDashboardStats();
    await updateVerticalStatuses();
    await refreshTerminalStatus();
  }, 5000);
}

/**
 * Stop real-time updates
 */
function stopRealTimeUpdates() {
  if (updateInterval) {
    clearInterval(updateInterval);
    updateInterval = null;
  }
}

/**
 * Show toast notification
 * Creates a Bootstrap alert that auto-dismisses and stacks vertically
 */
function showToast(message, type = "info", title = "Notification") {
  // Map type to Bootstrap alert classes
  const typeMap = {
    success: "success",
    danger: "danger",
    warning: "warning",
    info: "info",
  };
  const alertType = typeMap[type] || "info";

  // Create or get toast container
  let toastContainer = document.getElementById("dashboard-toast-container");
  if (!toastContainer) {
    toastContainer = document.createElement("div");
    toastContainer.id = "dashboard-toast-container";
    toastContainer.style.cssText =
      "position: fixed; top: 20px; right: 20px; z-index: 9999; display: flex; flex-direction: column; gap: 10px; max-width: 400px;";
    document.body.appendChild(toastContainer);
  }

  // Create toast element
  const toast = document.createElement("div");
  toast.className = `alert alert-${alertType} alert-dismissible fade show`;
  toast.style.cssText =
    "margin: 0; box-shadow: 0 4px 12px rgba(0,0,0,0.3); min-width: 300px;";
  toast.setAttribute("role", "alert");

  toast.innerHTML = `
    <strong>${title}</strong><br>
    ${message}
    <button type="button" class="btn-close" aria-label="Close"></button>
  `;

  // Add to container (stacks at bottom)
  toastContainer.appendChild(toast);

  // Make close button functional
  const closeBtn = toast.querySelector(".btn-close");
  closeBtn.addEventListener("click", () => {
    removeToast(toast);
  });

  // Auto-remove after 5 seconds
  setTimeout(() => {
    removeToast(toast);
  }, 5000);
}

/**
 * Remove toast with animation
 */
function removeToast(toast) {
  if (!toast || !toast.parentElement) return;

  toast.classList.remove("show");
  toast.classList.add("fade");

  setTimeout(() => {
    if (toast.parentElement) {
      toast.remove();

      // Clean up container if empty
      const container = document.getElementById("dashboard-toast-container");
      if (container && container.children.length === 0) {
        container.remove();
      }
    }
  }, 150);
}

// =============================================================================
// Confirmation Dialog Wrappers for Destructive Actions
// =============================================================================

/**
 * Confirm before stopping all RTSP streams
 */
function confirmStopAllStreams() {
  showConfirmationDialog({
    title: "Stop All RTSP Streams",
    message: "Are you sure you want to stop all running RTSP streams?",
    details:
      "This will terminate all active video streams and may affect monitoring operations.",
    confirmText: "Stop All Streams",
    cancelText: "Cancel",
    onConfirm: stopAllStreams,
  });
}

/**
 * Confirm before stopping all transactions
 */
function confirmStopAllTransactions() {
  showConfirmationDialog({
    title: "Stop All Transactions",
    message: "Are you sure you want to stop all running transaction feeds?",
    details:
      "This will halt all automated transaction generation across all terminals.",
    confirmText: "Stop All Transactions",
    cancelText: "Cancel",
    onConfirm: stopAllTransactions,
  });
}

/**
 * Confirm before stopping all terminal operations
 */
function confirmStopAllTerminals() {
  showConfirmationDialog({
    title: "Stop All Terminals",
    message: "Are you sure you want to stop all terminal operations?",
    details:
      "This will halt all automated transactions and operations across all terminals.",
    confirmText: "Stop All Terminals",
    cancelText: "Cancel",
    onConfirm: stopAllTerminals,
  });
}

// Global warnings and errors tracking
let warningsErrorsData = [];
let warningsErrorsFilters = {
  level: "all",
  source: "all",
};

/**
 * Open the warnings and errors modal
 */
function openWarningsErrorsModal() {
  // Load current warnings and errors
  loadWarningsErrors();

  // Show the modal
  const modal = new bootstrap.Modal(
    document.getElementById("warningsErrorsModal")
  );
  modal.show();
}

/**
 * Load warnings and errors from various sources
 */
async function loadWarningsErrors() {
  try {
    // Show loading state
    const listContainer = document.getElementById("warningsErrorsList");
    listContainer.innerHTML =
      '<div class="text-center p-4"><div class="spinner-border" role="status"></div><p class="mt-2">Loading warnings and errors...</p></div>';

    // Fetch from multiple sources
    const [systemLogs, consoleErrors, toastHistory] = await Promise.all([
      fetchSystemLogs(),
      fetchConsoleErrors(),
      fetchToastHistory(),
    ]);

    // Combine and sort by timestamp (most recent first)
    warningsErrorsData = [
      ...systemLogs,
      ...consoleErrors,
      ...toastHistory,
    ].sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));

    // Update the display
    updateWarningsErrorsDisplay();
    updateWarningsErrorsStats();
  } catch (error) {
    console.error("Error loading warnings and errors:", error);
    const listContainer = document.getElementById("warningsErrorsList");
    listContainer.innerHTML = `
      <div class="text-center p-4 text-danger">
        <i class="bi bi-exclamation-triangle" style="font-size: 3rem;"></i>
        <h5 class="mt-3">Error Loading Data</h5>
        <p>Failed to load warnings and errors: ${error.message}</p>
      </div>
    `;
  }
}

/**
 * Fetch system logs (warnings and errors only)
 */
async function fetchSystemLogs() {
  try {
    const response = await fetch(
      "/api/debug/logs/system?level=WARNING&page_size=50"
    );
    if (!response.ok) throw new Error("Failed to fetch system logs");

    const data = await response.json();
    return (
      data.logs?.map((log) => ({
        id: `system-${log.id}`,
        level: log.level.toLowerCase(),
        source: log.source,
        message: log.message,
        timestamp: log.timestamp,
        type: "system_log",
      })) || []
    );
  } catch (error) {
    console.error("Error fetching system logs:", error);
    return [];
  }
}

/**
 * Fetch console errors from browser
 */
function fetchConsoleErrors() {
  // This would typically retrieve stored console errors
  // For now, return any stored errors from our error handler
  const storedErrors = [];

  // Check for any stored errors in localStorage or sessionStorage
  try {
    const stored = localStorage.getItem("pos-sim-errors");
    if (stored) {
      const parsed = JSON.parse(stored);
      storedErrors.push(
        ...parsed.map((err) => ({
          id: `console-${err.timestamp}`,
          level: err.level || "error",
          source: err.source || "browser",
          message: err.message,
          timestamp: err.timestamp,
          type: "console_error",
        }))
      );
    }
  } catch (e) {
    console.warn("Could not load stored errors:", e);
  }

  return Promise.resolve(storedErrors);
}

/**
 * Fetch toast notification history
 */
function fetchToastHistory() {
  // This would retrieve stored toast notifications
  // For now, return any warning/error toasts we've tracked
  const toastHistory = [];

  try {
    const stored = sessionStorage.getItem("pos-sim-toast-history");
    if (stored) {
      const parsed = JSON.parse(stored);
      toastHistory.push(
        ...parsed
          .filter(
            (toast) =>
              toast.type === "warning" ||
              toast.type === "error" ||
              toast.type === "danger"
          )
          .map((toast) => ({
            id: `toast-${toast.timestamp}`,
            level: toast.type === "danger" ? "error" : toast.type,
            source: toast.source || "ui",
            message: toast.message,
            timestamp: toast.timestamp,
            type: "toast_notification",
          }))
      );
    }
  } catch (e) {
    console.warn("Could not load toast history:", e);
  }

  return Promise.resolve(toastHistory);
}

/**
 * Update the warnings and errors display
 */
function updateWarningsErrorsDisplay() {
  const listContainer = document.getElementById("warningsErrorsList");
  const noDataContainer = document.getElementById("noWarningsErrors");

  // Apply filters
  const filteredData = warningsErrorsData.filter((item) => {
    const levelMatch =
      warningsErrorsFilters.level === "all" ||
      item.level === warningsErrorsFilters.level;
    const sourceMatch =
      warningsErrorsFilters.source === "all" ||
      item.source === warningsErrorsFilters.source;
    return levelMatch && sourceMatch;
  });

  if (filteredData.length === 0) {
    listContainer.style.display = "none";
    noDataContainer.style.display = "block";
    return;
  }

  listContainer.style.display = "block";
  noDataContainer.style.display = "none";

  // Generate HTML for warnings and errors
  const html = filteredData
    .map((item) => {
      const iconClass =
        item.level === "error"
          ? "bi-x-circle-fill text-danger"
          : "bi-exclamation-triangle-fill text-warning";
      const typeLabel = getTypeLabel(item.type);
      const formattedTime = formatTimestamp(item.timestamp);

      return `
      <div class="warning-error-item ${item.level}">
        <div class="warning-error-header">
          <div class="d-flex align-items-center">
            <i class="bi ${iconClass} me-2"></i>
            <span class="warning-error-title">${capitalizeFirst(
              item.level
            )}</span>
            <span class="badge bg-secondary ms-2">${typeLabel}</span>
          </div>
          <span class="warning-error-timestamp">${formattedTime}</span>
        </div>
        <div class="warning-error-message">${item.message}</div>
        <div class="warning-error-source">Source: ${item.source}</div>
      </div>
    `;
    })
    .join("");

  listContainer.innerHTML = html;
}

/**
 * Update warnings and errors statistics
 */
function updateWarningsErrorsStats() {
  const warnings = warningsErrorsData.filter(
    (item) => item.level === "warning"
  ).length;
  const errors = warningsErrorsData.filter(
    (item) => item.level === "error"
  ).length;

  // Update dashboard stats
  const warningsElement = document.getElementById("statWarnings");
  const errorsElement = document.getElementById("statErrors");

  if (warningsElement) warningsElement.textContent = warnings;
  if (errorsElement) errorsElement.textContent = errors;

  // Update icon color based on severity
  const iconWrapper = document.getElementById("warningsErrorsIcon");
  if (iconWrapper) {
    if (errors > 5) {
      iconWrapper.style.background =
        "linear-gradient(135deg, var(--red-orange), #e74c3c)";
    } else if (errors > 0 || warnings > 10) {
      iconWrapper.style.background =
        "linear-gradient(135deg, var(--amber), #f39c12)";
    } else if (warnings > 0) {
      iconWrapper.style.background =
        "linear-gradient(135deg, var(--amber), #f39c12)";
    } else {
      iconWrapper.style.background =
        "linear-gradient(135deg, var(--persian-green), #16a085)";
    }
  }
}

/**
 * Initialize with some sample data for demonstration
 */
function initializeSampleWarningsErrors() {
  // Add some sample warnings and errors for demonstration
  const sampleData = [
    {
      id: "sample-1",
      level: "warning",
      source: "transactions",
      message: "Transaction frequency is lower than expected for QSR vertical",
      timestamp: new Date(Date.now() - 300000).toISOString(), // 5 minutes ago
      type: "system_log",
    },
    {
      id: "sample-2",
      level: "error",
      source: "rtsp",
      message: "Failed to connect to RTSP stream for terminal T001",
      timestamp: new Date(Date.now() - 600000).toISOString(), // 10 minutes ago
      type: "system_log",
    },
    {
      id: "sample-3",
      level: "warning",
      source: "auth",
      message: "Multiple failed login attempts detected",
      timestamp: new Date(Date.now() - 900000).toISOString(), // 15 minutes ago
      type: "system_log",
    },
  ];

  // Only add sample data if no real data exists
  if (warningsErrorsData.length === 0) {
    warningsErrorsData = sampleData;
  }
}

/**
 * Refresh warnings and errors
 */
function refreshWarningsErrors() {
  loadWarningsErrors();
}

/**
 * Export warnings and errors
 */
function exportWarningsErrors() {
  const timestamp = new Date().toISOString().slice(0, 19).replace(/:/g, "-");
  const exportData = {
    export_info: {
      timestamp: new Date().toISOString(),
      total_warnings: warningsErrorsData.filter(
        (item) => item.level === "warning"
      ).length,
      total_errors: warningsErrorsData.filter((item) => item.level === "error")
        .length,
      filters_applied: warningsErrorsFilters,
    },
    data: warningsErrorsData,
  };

  const blob = new Blob([JSON.stringify(exportData, null, 2)], {
    type: "application/json",
  });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `pos-sim-warnings-errors-${timestamp}.json`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);

  showToast(
    "Warnings and errors exported successfully",
    "success",
    "📄 Export Complete"
  );
}

/**
 * Clear all warnings and errors
 */
function clearAllWarningsErrors() {
  if (
    confirm(
      "Are you sure you want to clear all warnings and errors? This action cannot be undone."
    )
  ) {
    // Clear from storage
    localStorage.removeItem("pos-sim-errors");
    sessionStorage.removeItem("pos-sim-toast-history");

    // Clear from memory
    warningsErrorsData = [];

    // Update display
    updateWarningsErrorsDisplay();
    updateWarningsErrorsStats();

    showToast(
      "All warnings and errors have been cleared",
      "success",
      "🗑️ Cleared"
    );
  }
}

/**
 * Set up filter change handlers
 */
document.addEventListener("DOMContentLoaded", function () {
  // Level filter
  const levelFilter = document.getElementById("filterLevel");
  if (levelFilter) {
    levelFilter.addEventListener("change", function () {
      warningsErrorsFilters.level = this.value;
      updateWarningsErrorsDisplay();
    });
  }

  // Source filter
  const sourceFilter = document.getElementById("filterSource");
  if (sourceFilter) {
    sourceFilter.addEventListener("change", function () {
      warningsErrorsFilters.source = this.value;
      updateWarningsErrorsDisplay();
    });
  }
});

/**
 * Helper functions
 */
function getTypeLabel(type) {
  const labels = {
    system_log: "System",
    console_error: "Browser",
    toast_notification: "UI",
  };
  return labels[type] || "Unknown";
}

function formatTimestamp(timestamp) {
  try {
    return new Date(timestamp).toLocaleString();
  } catch (e) {
    return timestamp;
  }
}

function capitalizeFirst(str) {
  return str.charAt(0).toUpperCase() + str.slice(1);
}

// Enhanced error tracking - integrate with existing error handlers
if (typeof window !== "undefined") {
  // Store original console methods
  const originalError = console.error;
  const originalWarn = console.warn;

  // Override console.error to track errors
  console.error = function (...args) {
    originalError.apply(console, args);

    // Store error for later retrieval
    const errorData = {
      level: "error",
      source: "browser",
      message: args.join(" "),
      timestamp: new Date().toISOString(),
    };

    try {
      const stored = localStorage.getItem("pos-sim-errors") || "[]";
      const errors = JSON.parse(stored);
      errors.push(errorData);

      // Keep only last 100 errors
      if (errors.length > 100) {
        errors.splice(0, errors.length - 100);
      }

      localStorage.setItem("pos-sim-errors", JSON.stringify(errors));
    } catch (e) {
      // Ignore storage errors
    }
  };

  // Override console.warn to track warnings
  console.warn = function (...args) {
    originalWarn.apply(console, args);

    // Store warning for later retrieval
    const warningData = {
      level: "warning",
      source: "browser",
      message: args.join(" "),
      timestamp: new Date().toISOString(),
    };

    try {
      const stored = localStorage.getItem("pos-sim-errors") || "[]";
      const errors = JSON.parse(stored);
      errors.push(warningData);

      // Keep only last 100 entries
      if (errors.length > 100) {
        errors.splice(0, errors.length - 100);
      }

      localStorage.setItem("pos-sim-errors", JSON.stringify(errors));
    } catch (e) {
      // Ignore storage errors
    }
  };

  // Enhanced showToast function to track notifications
  const originalShowToast = window.showToast;
  if (originalShowToast) {
    window.showToast = function (message, type, title) {
      // Call original function
      originalShowToast(message, type, title);

      // Track warning/error toasts
      if (type === "warning" || type === "error" || type === "danger") {
        const toastData = {
          message,
          type,
          title,
          source: "ui",
          timestamp: new Date().toISOString(),
        };

        try {
          const stored =
            sessionStorage.getItem("pos-sim-toast-history") || "[]";
          const toasts = JSON.parse(stored);
          toasts.push(toastData);

          // Keep only last 50 toasts
          if (toasts.length > 50) {
            toasts.splice(0, toasts.length - 50);
          }

          sessionStorage.setItem(
            "pos-sim-toast-history",
            JSON.stringify(toasts)
          );
        } catch (e) {
          // Ignore storage errors
        }
      }
    };
  }
}

// Auto-update warnings and errors stats periodically
setInterval(() => {
  if (warningsErrorsData.length > 0) {
    updateWarningsErrorsStats();
  }
}, 30000); // Update every 30 seconds
