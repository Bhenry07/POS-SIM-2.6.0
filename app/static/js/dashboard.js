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

    // Load terminals AFTER verticals are loaded
    console.log("Loading terminals...");
    await loadTerminalData();

    // Update stats
    console.log("Updating dashboard stats...");
    await updateDashboardStats();

    // Render verticals
    console.log("Rendering verticals...");
    renderVerticals();

    // Update button states
    console.log("Updating button states...");
    updateControlButtonStates();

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
    showToast("Failed to load dashboard data", "danger", "❌ Error");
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

      // Consider vertical healthy if it has valid data
      if (vertical.chain_name && vertical.total_sites >= 0) {
        healthyCount++;
      }
    } catch (error) {
      console.error(
        `Error getting status for ${vertical.vertical_type}:`,
        error
      );
    }
  }

  // Calculate health percentage
  const healthPercentage =
    allVerticals.length > 0
      ? Math.round((healthyCount / allVerticals.length) * 100)
      : 100;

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
  healthElement.textContent = `${healthPercentage}%`;

  // Update health icon color
  const healthCard = healthElement.closest(".stat-card");
  const healthIcon = healthCard.querySelector(".stat-icon-wrapper");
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
          <!-- Actions will be populated based on permissions -->
        </div>
      </div>
    `;
  });

  container.innerHTML = html;

  // Populate actions for each vertical (with permission check)
  allVerticals.forEach((vertical) => {
    populateVerticalActions(vertical.vertical_type);
  });

  // Update status indicators
  updateVerticalStatuses();
}

/**
 * Populate vertical action buttons with permission check
 */
function populateVerticalActions(verticalType) {
  const actionsContainer = document.getElementById(`actions-${verticalType}`);

  // TODO: Get current user permissions from session/API
  // For now, assume user has edit permissions
  // In production, this should check: hasPermission('vertical.edit')
  const hasEditPermission = true; // Placeholder

  let html = "";

  // Edit Config button (always available for now)
  html += `
    <button class="btn btn-outline-primary" onclick="openVerticalEditor('${verticalType}')" title="Edit Configuration">
      <i class="bi bi-pencil"></i> Edit Config
    </button>
  `;

  // View Details button (always available)
  html += `
    <button class="btn btn-outline-info" onclick="viewVerticalDetails('${verticalType}')" title="View Details">
      <i class="bi bi-eye"></i> View
    </button>
  `;

  actionsContainer.innerHTML = html;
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
  document.getElementById(
    "streamsOfflineCount"
  ).textContent = `(${streamsOffline} offline)`;
  document.getElementById(
    "streamsOnlineCount"
  ).textContent = `(${streamsOnline} running)`;
  document.getElementById(
    "transactionsOfflineCount"
  ).textContent = `(${transactionsOffline} offline)`;
  document.getElementById(
    "transactionsOnlineCount"
  ).textContent = `(${transactionsOnline} running)`;

  // Disable buttons if no targets
  document.getElementById("btnStartAllStreams").disabled = streamsOffline === 0;
  document.getElementById("btnStopAllStreams").disabled = streamsOnline === 0;
  document.getElementById("btnStartAllTransactions").disabled =
    transactionsOffline === 0;
  document.getElementById("btnStopAllTransactions").disabled =
    transactionsOnline === 0;
}

/**
 * Start all RTSP streams
 */
async function startAllStreams() {
  const totalVerticals = allVerticals.length;
  
  if (totalVerticals === 0) {
    LoadingManager.showCompletionToast("No verticals configured", "warning", "🎥 RTSP Streams");
    return;
  }

  // Show button loading state
  LoadingManager.showButtonLoading("btnStartAllStreams", "Starting streams...");

  // Show overlay with progress for multiple verticals
  if (totalVerticals > 1) {
    LoadingManager.showOverlay("Starting RTSP streams...", 0, `0/${totalVerticals} verticals`);
  }

  let successCount = 0;
  let errorCount = 0;
  let operationCancelled = false;

  // Add cancellation support for long operations
  const cancelCallback = () => {
    operationCancelled = true;
    LoadingManager.hideOverlay();
    LoadingManager.hideButtonLoading("btnStartAllStreams");
    LoadingManager.showCompletionToast("Operation cancelled by user", "warning", "🎥 RTSP Streams");
  };

  if (totalVerticals > 3) {
    LoadingManager.showCancellableOperation("Starting RTSP streams...", cancelCallback, 0);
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
        `${i + 1}/${totalVerticals} verticals • Processing ${vertical.vertical_type}`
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
        console.error(`Failed to start streams for ${vertical.vertical_type}: ${response.status}`);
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
      await new Promise(resolve => setTimeout(resolve, 200));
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
      "🎥 RTSP Streams"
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
    LoadingManager.showCompletionToast("No verticals configured", "warning", "🎥 RTSP Streams");
    return;
  }

  // Show button loading state
  LoadingManager.showButtonLoading("btnStopAllStreams", "Stopping streams...");

  // Show overlay with progress for multiple verticals
  if (totalVerticals > 1) {
    LoadingManager.showOverlay("Stopping RTSP streams...", 0, `0/${totalVerticals} verticals`);
  }

  let successCount = 0;
  let errorCount = 0;
  let operationCancelled = false;

  // Add cancellation support for long operations
  const cancelCallback = () => {
    operationCancelled = true;
    LoadingManager.hideOverlay();
    LoadingManager.hideButtonLoading("btnStopAllStreams");
    LoadingManager.showCompletionToast("Operation cancelled by user", "warning", "🎥 RTSP Streams");
  };

  if (totalVerticals > 3) {
    LoadingManager.showCancellableOperation("Stopping RTSP streams...", cancelCallback, 0);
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
        `${i + 1}/${totalVerticals} verticals • Processing ${vertical.vertical_type}`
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
        console.error(`Failed to stop streams for ${vertical.vertical_type}: ${response.status}`);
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
      await new Promise(resolve => setTimeout(resolve, 200));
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
      "🎥 RTSP Streams"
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
    LoadingManager.showCompletionToast("No verticals configured", "warning", "📊 Transaction Feeds");
    return;
  }

  // Show button loading state
  LoadingManager.showButtonLoading("btnStartAllTransactions", "Starting transactions...");

  // Show overlay with progress for multiple verticals
  if (totalVerticals > 1) {
    LoadingManager.showOverlay("Starting transaction feeds...", 0, `0/${totalVerticals} verticals`);
  }

  let successCount = 0;
  let errorCount = 0;
  let operationCancelled = false;

  // Add cancellation support for long operations
  const cancelCallback = () => {
    operationCancelled = true;
    LoadingManager.hideOverlay();
    LoadingManager.hideButtonLoading("btnStartAllTransactions");
    LoadingManager.showCompletionToast("Operation cancelled by user", "warning", "📊 Transaction Feeds");
  };

  if (totalVerticals > 3) {
    LoadingManager.showCancellableOperation("Starting transaction feeds...", cancelCallback, 0);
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
        `${i + 1}/${totalVerticals} verticals • Processing ${vertical.vertical_type}`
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
        console.error(`Failed to start transactions for ${vertical.vertical_type}: ${response.status}`);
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
      await new Promise(resolve => setTimeout(resolve, 200));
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
      "📊 Transaction Feeds"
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
    "📊 Transaction Feeds"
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
function openVerticalEditor(verticalType) {
  window.location.href = `/vertical-config-editor/${verticalType}`;
}

/**
 * View vertical details (read-only)
 */
function viewVerticalDetails(verticalType) {
  window.location.href = `/vertical-config-editor/${verticalType}`;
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
      renderTerminalTable();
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
    renderTerminalTable();
  } catch (error) {
    console.error("Error loading terminal data:", error);
    renderTerminalTable(); // Render empty state
  }
}

/**
 * Render terminal control table
 */
function renderTerminalTable() {
  console.log("renderTerminalTable() called, terminals:", allTerminals);
  const tbody = document.getElementById("terminalTableBody");

  if (!tbody) {
    console.error("terminalTableBody element not found!");
    return;
  }

  if (!allTerminals || allTerminals.length === 0) {
    console.log("No terminals to display");
    tbody.innerHTML = `
      <tr>
        <td colspan="6" class="text-center" style="padding: 2rem; color: rgba(255, 255, 255, 0.5);">
          <i class="bi bi-inbox" style="font-size: 2rem; opacity: 0.3;"></i>
          <p class="mt-2">No terminals configured</p>
        </td>
      </tr>
    `;
    return;
  }

  let html = "";

  allTerminals.forEach((terminal, index) => {
    console.log(`Rendering terminal ${index + 1}:`, terminal);
    const terminalKey = `${terminal.vertical_type}_${terminal.terminal_id}`;
    const isRunning = terminal.status === "running";
    const statusBadge = isRunning
      ? `<span class="status-badge running"><i class="bi bi-broadcast"></i> Running</span>`
      : `<span class="status-badge stopped"><i class="bi bi-circle-fill"></i> Stopped</span>`;

    const lastTxDisplay = terminal.last_transaction
      ? formatTimeAgo(terminal.last_transaction)
      : '<span style="color: rgba(255,255,255,0.3);">Never</span>';

    html += `
      <tr id="terminal-row-${terminalKey}">
        <td>
          <input type="checkbox" class="terminal-checkbox" data-terminal-key="${terminalKey}" 
                 data-vertical="${terminal.vertical_type}" data-terminal-id="${
      terminal.terminal_id
    }"
                 onchange="updateSelectedControls()">
        </td>
        <td>
          <div class="terminal-name">${
            terminal.terminal_name || terminal.terminal_id
          }</div>
          <div class="terminal-id">${terminal.terminal_id}</div>
          <div class="terminal-branch"><i class="bi bi-building"></i> ${
            terminal.site_name || terminal.site_id || "Unknown Site"
          }</div>
        </td>
        <td>${statusBadge}</td>
        <td>
          <div class="frequency-input-group">
            <input type="number" class="frequency-input" id="freq-${terminalKey}" 
                   value="${terminal.frequency}" min="10" max="3600" step="10"
                   onchange="updateTerminalFrequency('${
                     terminal.vertical_type
                   }', '${terminal.terminal_id}', this.value)">
            <span class="frequency-label">sec</span>
          </div>
        </td>
        <td class="last-transaction-time">${lastTxDisplay}</td>
        <td>
          <div class="btn-group btn-group-sm" role="group">
            <button class="btn btn-outline-success" onclick="startTerminal('${
              terminal.vertical_type
            }', '${terminal.terminal_id}')"
                    ${isRunning ? "disabled" : ""} title="Start">
              <i class="bi bi-play-fill"></i>
            </button>
            <button class="btn btn-outline-danger" onclick="stopTerminal('${
              terminal.vertical_type
            }', '${terminal.terminal_id}')"
                    ${!isRunning ? "disabled" : ""} title="Stop">
              <i class="bi bi-stop-fill"></i>
            </button>
          </div>
        </td>
      </tr>
    `;
  });

  tbody.innerHTML = html;
  console.log(`Rendered ${allTerminals.length} terminals to table`);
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
      showToast(`Started terminal ${terminalId}`, "success", "✅ Success");
      await refreshTerminalStatus();
    } else {
      const error = await response.json();
      showToast(
        error.detail || "Failed to start terminal",
        "danger",
        "❌ Error"
      );
    }
  } catch (error) {
    console.error("Error starting terminal:", error);
    showToast("Failed to start terminal", "danger", "❌ Error");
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
      showToast(`Stopped terminal ${terminalId}`, "success", "✅ Success");
      await refreshTerminalStatus();
    } else {
      const error = await response.json();
      showToast(
        error.detail || "Failed to stop terminal",
        "danger",
        "❌ Error"
      );
    }
  } catch (error) {
    console.error("Error stopping terminal:", error);
    showToast("Failed to stop terminal", "danger", "❌ Error");
  }
}

/**
 * Start all terminals
 */
async function startAllTerminals() {
  const totalTerminals = allTerminals.length;
  
  if (totalTerminals === 0) {
    LoadingManager.showCompletionToast("No terminals configured", "warning", "🎯 Terminals");
    return;
  }

  // Show button loading state
  LoadingManager.showButtonLoading("btnStartAllTerminals", "Starting terminals...");

  // Show overlay with progress for many terminals
  if (totalTerminals > 2) {
    LoadingManager.showOverlay("Starting terminals...", 0, `0/${totalTerminals} terminals`);
  }

  let successCount = 0;
  let errorCount = 0;
  let operationCancelled = false;

  // Add cancellation support for operations with many terminals
  const cancelCallback = () => {
    operationCancelled = true;
    LoadingManager.hideOverlay();
    LoadingManager.hideButtonLoading("btnStartAllTerminals");
    LoadingManager.showCompletionToast("Operation cancelled by user", "warning", "🎯 Terminals");
  };

  if (totalTerminals > 5) {
    LoadingManager.showCancellableOperation("Starting terminals...", cancelCallback, 0);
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
        `${i + 1}/${totalTerminals} terminals • Processing ${terminal.terminal_id}`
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
        console.error(`Failed to start terminal ${terminal.terminal_id}: ${response.status}`);
      }
    } catch (error) {
      errorCount++;
      console.error(`Error starting terminal ${terminal.terminal_id}:`, error);
    }

    // Small delay to show progress
    if (totalTerminals > 2) {
      await new Promise(resolve => setTimeout(resolve, 100));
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
    LoadingManager.showCompletionToast("No terminals configured", "warning", "🎯 Terminals");
    return;
  }

  // Show button loading state
  LoadingManager.showButtonLoading("btnStopAll", "Stopping terminals...");

  // Show overlay with progress for many terminals
  if (totalTerminals > 2) {
    LoadingManager.showOverlay("Stopping terminals...", 0, `0/${totalTerminals} terminals`);
  }

  let successCount = 0;
  let errorCount = 0;
  let operationCancelled = false;

  // Add cancellation support for operations with many terminals
  const cancelCallback = () => {
    operationCancelled = true;
    LoadingManager.hideOverlay();
    LoadingManager.hideButtonLoading("btnStopAll");
    LoadingManager.showCompletionToast("Operation cancelled by user", "warning", "🎯 Terminals");
  };

  if (totalTerminals > 5) {
    LoadingManager.showCancellableOperation("Stopping terminals...", cancelCallback, 0);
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
        `${i + 1}/${totalTerminals} terminals • Processing ${terminal.terminal_id}`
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
        console.error(`Failed to stop terminal ${terminal.terminal_id}: ${response.status}`);
      }
    } catch (error) {
      errorCount++;
      console.error(`Error stopping terminal ${terminal.terminal_id}:`, error);
    }

    // Small delay to show progress
    if (totalTerminals > 2) {
      await new Promise(resolve => setTimeout(resolve, 100));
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
      showToast(`Updated frequency for ${terminalId}`, "success", "✅ Success");
    } else {
      showToast("Failed to update frequency", "danger", "❌ Error");
    }
  } catch (error) {
    console.error("Error updating frequency:", error);
    showToast("Failed to update frequency", "danger", "❌ Error");
  }
}

/**
 * Refresh terminal status
 */
async function refreshTerminalStatus() {
  console.log("Refreshing terminal status...");
  await loadTerminalData();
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
    details: "This will terminate all active video streams and may affect monitoring operations.",
    confirmText: "Stop All Streams",
    cancelText: "Cancel",
    onConfirm: stopAllStreams
  });
}

/**
 * Confirm before stopping all transactions
 */
function confirmStopAllTransactions() {
  showConfirmationDialog({
    title: "Stop All Transactions",
    message: "Are you sure you want to stop all running transaction feeds?",
    details: "This will halt all automated transaction generation across all terminals.",
    confirmText: "Stop All Transactions",
    cancelText: "Cancel",
    onConfirm: stopAllTransactions
  });
}

/**
 * Confirm before stopping all terminal operations
 */
function confirmStopAllTerminals() {
  showConfirmationDialog({
    title: "Stop All Terminals",
    message: "Are you sure you want to stop all terminal operations?",
    details: "This will halt all automated transactions and operations across all terminals.",
    confirmText: "Stop All Terminals",
    cancelText: "Cancel",
    onConfirm: stopAllTerminals
  });
}
