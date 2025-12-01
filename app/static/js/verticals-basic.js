// Verticals Management JavaScript

document.addEventListener("DOMContentLoaded", function () {
  loadVerticals();
});

let currentVerticals = [];

function showError(message) {
  const toast = document.createElement("div");
  toast.className =
    "toast align-items-center text-white bg-danger border-0 position-fixed top-0 end-0 m-3";
  toast.style.zIndex = "9999";
  toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" onclick="this.parentElement.parentElement.remove()"></button>
        </div>
    `;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 5000);
}

// Store terminal naming per site
let terminalNamingPerSite = [];

function generateSitesPreview() {
  const chainName = document.getElementById("chainName").value.trim();
  const siteCount = parseInt(document.getElementById("siteCount").value) || 0;
  const terminalsPerSite =
    parseInt(document.getElementById("terminalsPerSite").value) || 1;

  if (!chainName || siteCount <= 0) {
    showError("Please enter chain name and site count");
    return;
  }

  // Initialize terminal naming array if needed
  if (terminalNamingPerSite.length !== siteCount) {
    terminalNamingPerSite = Array(siteCount).fill("Register");
  }

  const previewContent = document.getElementById("sitesPreviewContent");
  const chainPrefix = chainName.slice(0, 2).toUpperCase();

  let html = `<div class="small">`;

  for (let siteNum = 1; siteNum <= siteCount; siteNum++) {
    const siteId = `${chainPrefix}${siteNum.toString().padStart(3, "0")}`;
    const terminalType = terminalNamingPerSite[siteNum - 1];

    html += `
            <div class="mb-2 p-2 border rounded">
                <div class="fw-bold">Site ${siteId}</div>
                <div class="d-flex align-items-center">
                    <span class="me-2">Terminal Type:</span>
                    <select class="form-select form-select-sm" style="width: auto;" 
                            onchange="updateTerminalNaming(${
                              siteNum - 1
                            }, this.value)">
                        <option value="Register" ${
                          terminalType === "Register" ? "selected" : ""
                        }>Register</option>
                        <option value="Teller" ${
                          terminalType === "Teller" ? "selected" : ""
                        }>Teller</option>
                        <option value="POS" ${
                          terminalType === "POS" ? "selected" : ""
                        }>POS</option>
                        <option value="Counter" ${
                          terminalType === "Counter" ? "selected" : ""
                        }>Counter</option>
                    </select>
                </div>
                <div class="mt-1">
                    <small class="text-muted">Terminals: `;

    for (let termNum = 1; termNum <= terminalsPerSite; termNum++) {
      if (terminalType.toLowerCase() === "register") {
        html += `${siteId}_Register${termNum}`;
      } else if (terminalType.toLowerCase() === "teller") {
        html += `${siteId}_Teller${termNum}`;
      } else if (terminalType.toLowerCase() === "pos") {
        html += `${siteId}_POS${termNum}`;
      } else if (terminalType.toLowerCase() === "counter") {
        html += `${siteId}_Counter${termNum}`;
      }

      if (termNum < terminalsPerSite) html += ", ";
    }

    html += `</small></div>
            </div>`;
  }

  html += `</div>`;
  previewContent.innerHTML = html;

  // Show preview section
  document.getElementById("sitesPreview").style.display = "block";
}

function updateTerminalNaming(siteIndex, terminalType) {
  terminalNamingPerSite[siteIndex] = terminalType;
  // Regenerate preview to show updated names
  generateSitesPreview();
}

async function loadVerticals() {
  try {
    const response = await fetch("/api/verticals/");
    const data = await response.json();
    currentVerticals = data.verticals || [];
    renderVerticals(currentVerticals);

    // Update status indicators after rendering
    await updateVerticalStatuses();

    // Set up periodic status updates every 5 seconds
    if (window.statusUpdateTimer) {
      clearInterval(window.statusUpdateTimer);
    }
    window.statusUpdateTimer = setInterval(updateVerticalStatuses, 5000);
  } catch (error) {
    console.error("Error loading verticals:", error);
    showError("Failed to load verticals");
  }
}

async function updateVerticalStatuses() {
  let totalActiveFeed = 0;
  let totalActiveStreams = 0;
  let totalTerminals = 0;

  try {
    // Update each vertical's status using per-vertical endpoints
    for (const vertical of currentVerticals) {
      const verticalType = vertical.vertical_type;
      totalTerminals += vertical.total_terminals || 0;

      try {
        // Get per-vertical stream status
        console.log(`Fetching stream status for ${verticalType}...`);
        const streamStatusResponse = await fetch(
          `/api/verticals/${verticalType}/streams/status`
        );
        console.log(
          `Response status for ${verticalType}:`,
          streamStatusResponse.status
        );

        if (streamStatusResponse.ok) {
          const streamStatus = await streamStatusResponse.json();
          console.log(`Stream status for ${verticalType}:`, streamStatus);

          // Update server status indicator in red box
          const serverStatusElement = document.getElementById(
            `server-status-${verticalType}`
          );
          if (serverStatusElement) {
            const isOnline =
              streamStatus.is_active || streamStatus.active_streams > 0;
            if (isOnline) {
              serverStatusElement.innerHTML = `
                <i class="bi bi-circle-fill" style="font-size: 0.5rem; color: #1F9987;"></i>
                <span style="font-size: 0.75rem; color: #1F9987; font-weight: 600;">Online</span>
              `;
            } else {
              serverStatusElement.innerHTML = `
                <i class="bi bi-circle-fill" style="font-size: 0.5rem; color: #DD1C1A;"></i>
                <span style="font-size: 0.75rem; color: #DD1C1A; font-weight: 600;">Offline</span>
              `;
            }
          }

          // Count active feeds and streams for stats
          if (streamStatus.is_active && streamStatus.active_streams > 0) {
            totalActiveFeed++;
          }
          totalActiveStreams += streamStatus.active_streams || 0;

          // Update data feed status based on automation status
          const dataFeedElement = document.getElementById(
            `datafeed-status-${verticalType}`
          );
          if (dataFeedElement) {
            if (streamStatus.is_active && streamStatus.active_streams > 0) {
              dataFeedElement.innerHTML =
                '<i class="bi bi-play-circle-fill"></i> Running';
              dataFeedElement.className = "badge bg-success";
            } else {
              dataFeedElement.innerHTML =
                '<i class="bi bi-pause-circle"></i> Stopped';
              dataFeedElement.className = "badge bg-secondary";
            }
          }

          // Update RTSP status based on actual stream counts
          const rtspElement = document.getElementById(
            `rtsp-status-${verticalType}`
          );
          if (rtspElement) {
            if (streamStatus.active_streams > 0) {
              rtspElement.innerHTML = `<i class="bi bi-play-circle-fill"></i> Running (${streamStatus.active_streams}/${streamStatus.total_streams})`;
              rtspElement.className = "badge bg-success";
            } else {
              rtspElement.innerHTML =
                '<i class="bi bi-pause-circle"></i> Stopped';
              rtspElement.className = "badge bg-secondary";
            }
          }
        } else {
          console.warn(
            `Could not fetch stream status for ${verticalType}:`,
            streamStatusResponse.status
          );

          // Update server status as offline
          const serverStatusElement = document.getElementById(
            `server-status-${verticalType}`
          );
          if (serverStatusElement) {
            serverStatusElement.innerHTML = `
              <i class="bi bi-circle-fill" style="font-size: 0.5rem; color: #DD1C1A;"></i>
              <span style="font-size: 0.75rem; color: #DD1C1A; font-weight: 600;">Offline</span>
            `;
          }

          // Fallback to stopped status if we can't get status
          const dataFeedElement = document.getElementById(
            `datafeed-status-${verticalType}`
          );
          const rtspElement = document.getElementById(
            `rtsp-status-${verticalType}`
          );

          if (dataFeedElement) {
            dataFeedElement.innerHTML =
              '<i class="bi bi-pause-circle"></i> Stopped';
            dataFeedElement.className = "badge bg-secondary";
          }

          if (rtspElement) {
            rtspElement.innerHTML =
              '<i class="bi bi-pause-circle"></i> Stopped';
            rtspElement.className = "badge bg-secondary";
          }
        }
      } catch (error) {
        console.error(`Error updating status for ${verticalType}:`, error);

        // Update server status as offline on error
        const serverStatusElement = document.getElementById(
          `server-status-${verticalType}`
        );
        if (serverStatusElement) {
          serverStatusElement.innerHTML = `
            <i class="bi bi-circle-fill" style="font-size: 0.5rem; color: #DD1C1A;"></i>
            <span style="font-size: 0.75rem; color: #DD1C1A; font-weight: 600;">Offline</span>
          `;
        }
      }
    }

    // Update top stats with real-time data
    updateStatsRealtime(
      currentVerticals.length,
      totalActiveFeed,
      totalTerminals,
      totalActiveStreams
    );
  } catch (error) {
    console.error("Error updating vertical statuses:", error);
  }
}

// New function to update stats in real-time
function updateStatsRealtime(
  totalVerticals,
  activeFeeds,
  totalTerminals,
  activeStreams
) {
  const statVerticals = document.getElementById("stat-total-verticals");
  const statActiveFeeds = document.getElementById("stat-active-feeds");
  const statTotalTerminals = document.getElementById("stat-total-terminals");
  const statTotalStreams = document.getElementById("stat-total-streams");

  if (statVerticals) {
    animateValue(
      statVerticals,
      parseInt(statVerticals.textContent) || 0,
      totalVerticals,
      500
    );
  }

  if (statActiveFeeds) {
    animateValue(
      statActiveFeeds,
      parseInt(statActiveFeeds.textContent) || 0,
      activeFeeds,
      500
    );
  }

  if (statTotalTerminals) {
    animateValue(
      statTotalTerminals,
      parseInt(statTotalTerminals.textContent) || 0,
      totalTerminals,
      500
    );
  }

  if (statTotalStreams) {
    animateValue(
      statTotalStreams,
      parseInt(statTotalStreams.textContent) || 0,
      activeStreams,
      500
    );
  }
}

// Animate number changes
function animateValue(element, start, end, duration) {
  if (start === end) {
    element.textContent = end;
    return;
  }

  const range = end - start;
  const increment = range / (duration / 16);
  let current = start;

  const timer = setInterval(() => {
    current += increment;
    if (
      (increment > 0 && current >= end) ||
      (increment < 0 && current <= end)
    ) {
      current = end;
      clearInterval(timer);
    }
    element.textContent = Math.round(current);
  }, 16);
}

function renderVerticals(verticals) {
  const listContainer = document.getElementById("verticals-list");

  // Update stats overview
  updateStatsOverview(verticals);

  if (verticals.length === 0) {
    listContainer.innerHTML = `
      <div class="text-center py-4">
        <i class="bi bi-inbox" style="font-size: 3rem; color: rgba(102, 126, 234, 0.3);"></i>
        <p class="mt-2" style="color: rgba(255, 255, 255, 0.7); font-size: 0.875rem;">No verticals configured</p>
        <button class="btn btn-primary btn-sm mt-2" onclick="showCreateVerticalModal()">
          <i class="bi bi-plus-circle"></i> Create First Vertical
        </button>
      </div>
    `;
    return;
  }

  const getTypeBadgeClass = (type) => {
    const typeLower = type.toLowerCase();
    if (typeLower === "banking") return "badge-banking";
    if (typeLower === "qsr") return "badge-qsr";
    if (typeLower === "retail") return "badge-retail";
    return "badge-banking";
  };

  // Render list items
  const listItems = verticals
    .map(
      (vertical) => `
        <div class="vertical-list-item" data-vertical="${
          vertical.vertical_type
        }" onclick="selectVertical('${vertical.vertical_type}')">
          <div class="d-flex justify-content-between align-items-center mb-2">
            <span class="vertical-type-badge ${getTypeBadgeClass(
              vertical.vertical_type
            )}">${vertical.vertical_type.toUpperCase()}</span>
            <span class="server-status-indicator" id="server-status-${
              vertical.vertical_type
            }">
              <i class="bi bi-circle-fill" style="font-size: 0.5rem; color: #6c757d;"></i>
              <span style="font-size: 0.75rem; color: rgba(255,255,255,0.6);">Checking...</span>
            </span>
          </div>
          <div class="vertical-name">${vertical.chain_name}</div>
          <div class="vertical-meta">
            <span><i class="bi bi-building"></i> ${
              vertical.total_sites || 0
            }</span>
            <span><i class="bi bi-display"></i> ${
              vertical.total_terminals || 0
            }</span>
          </div>
        </div>
      `
    )
    .join("");

  listContainer.innerHTML = listItems;

  // Select first vertical by default
  if (verticals.length > 0) {
    selectVertical(verticals[0].vertical_type);
  }
}

// Select and display vertical details
function selectVertical(verticalType) {
  // Update active state in list
  document.querySelectorAll(".vertical-list-item").forEach((item) => {
    item.classList.remove("active");
  });
  document
    .querySelector(`[data-vertical="${verticalType}"]`)
    .classList.add("active");

  // Find the vertical data
  const vertical = currentVerticals.find(
    (v) => v.vertical_type === verticalType
  );
  if (!vertical) return;

  const getTypeBadgeClass = (type) => {
    const typeLower = type.toLowerCase();
    if (typeLower === "banking") return "badge-banking";
    if (typeLower === "qsr") return "badge-qsr";
    if (typeLower === "retail") return "badge-retail";
    return "badge-banking";
  };

  // Render details panel
  const detailsPanel = document.getElementById("vertical-details-panel");
  detailsPanel.innerHTML = `
    <div class="d-flex justify-content-between align-items-start mb-4">
      <div>
        <span class="vertical-type-badge ${getTypeBadgeClass(
          vertical.vertical_type
        )}">${vertical.vertical_type.toUpperCase()}</span>
        <h3 style="color: #ffffff; font-weight: 700; margin-top: 0.5rem;">${
          vertical.chain_name
        }</h3>
      </div>
      <button class="btn btn-success" onclick="startVerticalFeeds('${
        vertical.vertical_type
      }')">
        <i class="bi bi-play-fill"></i> Start Feeds
      </button>
    </div>

    <!-- Status Indicators -->
    <div class="mb-4">
      <h5 style="color: #ffffff; font-weight: 600; margin-bottom: 1rem;">
        <i class="bi bi-activity"></i> Status
      </h5>
      <div class="row g-3">
        <div class="col-md-6">
          <div class="status-indicator w-100">
            <span class="status-dot" id="datafeed-dot-${
              vertical.vertical_type
            }"></span>
            <span style="color: rgba(255,255,255,0.7);">Data Feed:</span>
            <strong id="datafeed-status-${
              vertical.vertical_type
            }" style="color: #ffffff;">Stopped</strong>
          </div>
        </div>
        <div class="col-md-6">
          <div class="status-indicator w-100">
            <span class="status-dot" id="rtsp-dot-${
              vertical.vertical_type
            }"></span>
            <span style="color: rgba(255,255,255,0.7);">RTSP Streams:</span>
            <strong id="rtsp-status-${
              vertical.vertical_type
            }" style="color: #ffffff;">Stopped</strong>
          </div>
        </div>
      </div>
    </div>

    <!-- Vertical Info Grid -->
    <div class="mb-4">
      <h5 style="color: #ffffff; font-weight: 600; margin-bottom: 1rem;">
        <i class="bi bi-info-circle"></i> Overview
      </h5>
      <div class="info-grid">
        <div class="info-item">
          <div class="info-label"><i class="bi bi-building"></i> Sites</div>
          <div class="info-value">${vertical.total_sites || 0}</div>
        </div>
        <div class="info-item">
          <div class="info-label"><i class="bi bi-display"></i> Terminals</div>
          <div class="info-value">${vertical.total_terminals || 0}</div>
        </div>
        <div class="info-item">
          <div class="info-label"><i class="bi bi-router"></i> RTSP Port</div>
          <div class="info-value">${vertical.base_rtsp_port || "N/A"}</div>
        </div>
        <div class="info-item">
          <div class="info-label"><i class="bi bi-currency-dollar"></i> Avg. Transaction</div>
          <div class="info-value">$${
            vertical.average_transaction_value || "0.00"
          }</div>
        </div>
        <div class="info-item">
          <div class="info-label"><i class="bi bi-box-seam"></i> Products</div>
          <div class="info-value">${vertical.total_products || 0}</div>
        </div>
      </div>
    </div>

    <!-- Features -->
    ${
      vertical.supports_returns ||
      vertical.supports_exchanges ||
      vertical.supports_employee_discount
        ? `
    <div class="mb-4">
      <h5 style="color: #ffffff; font-weight: 600; margin-bottom: 1rem;">
        <i class="bi bi-star"></i> Features
      </h5>
      <div class="d-flex gap-2 flex-wrap">
        ${
          vertical.supports_returns
            ? '<span class="badge bg-success"><i class="bi bi-arrow-return-left"></i> Returns</span>'
            : ""
        }
        ${
          vertical.supports_exchanges
            ? '<span class="badge bg-info"><i class="bi bi-arrow-left-right"></i> Exchanges</span>'
            : ""
        }
        ${
          vertical.supports_employee_discount
            ? '<span class="badge bg-warning text-dark"><i class="bi bi-person-badge"></i> Employee Discount</span>'
            : ""
        }
      </div>
    </div>
    `
        : ""
    }

    <!-- Actions -->
    <div class="mb-4">
      <h5 style="color: #ffffff; font-weight: 600; margin-bottom: 1rem;">
        <i class="bi bi-lightning"></i> Quick Actions
      </h5>
      <div class="d-flex gap-2 flex-wrap">
        <button class="btn btn-outline-light" onclick="viewVerticalDetails('${
          vertical.vertical_type
        }')">
          <i class="bi bi-eye"></i> View Details
        </button>
        <button class="btn btn-outline-light" onclick="showVerticalRTSP('${
          vertical.vertical_type
        }')">
          <i class="bi bi-camera-video"></i> Manage Streams
        </button>
        <button class="btn btn-success" onclick="goToSendPage('${
          vertical.vertical_type
        }')">
          <i class="bi bi-send"></i> Send Transactions
        </button>
        <button class="btn btn-info" onclick="goToAutomationPage('${
          vertical.vertical_type
        }')">
          <i class="bi bi-play-circle"></i> Automation
        </button>
      </div>
    </div>

    <!-- RTSP Stream Controls -->
    <div class="mb-4">
      <h5 style="color: #ffffff; font-weight: 600; margin-bottom: 1rem;">
        <i class="bi bi-sliders"></i> Stream Controls
      </h5>
      
      <div id="stream-controls-${vertical.vertical_type}">
        <!-- Quick Control Buttons -->
        <div class="row g-2 mb-3">
          <div class="col-6">
            <button class="btn btn-success w-100" onclick="startAllStreams('${
              vertical.vertical_type
            }')">
              <i class="bi bi-play-fill"></i> Start All Streams
            </button>
          </div>
          <div class="col-6">
            <button class="btn btn-danger w-100" onclick="stopAllStreams('${
              vertical.vertical_type
            }')">
              <i class="bi bi-stop-fill"></i> Stop All Streams
            </button>
          </div>
        </div>
        
        <!-- Stream Status Grid -->
        <div class="mb-3">
          <h6 style="color: rgba(255,255,255,0.7); font-size: 0.875rem; margin-bottom: 0.75rem;">
            Individual Streams
          </h6>
          <div class="row g-2" id="streams-grid-${vertical.vertical_type}">
            <!-- Streams will be populated here -->
          </div>
        </div>
        
        <!-- Quick Settings -->
        <div class="row g-2">
          <div class="col-md-6">
            <label style="color: rgba(255,255,255,0.7); font-size: 0.75rem; margin-bottom: 0.25rem;">
              Default Resolution
            </label>
            <select class="form-select form-select-sm" id="default-resolution-${
              vertical.vertical_type
            }">
              <option value="720p">720p</option>
              <option value="1080p">1080p</option>
              <option value="480p">480p</option>
            </select>
          </div>
          <div class="col-md-6">
            <label style="color: rgba(255,255,255,0.7); font-size: 0.75rem; margin-bottom: 0.25rem;">
              Transaction Frequency
            </label>
            <select class="form-select form-select-sm" id="transaction-frequency-${
              vertical.vertical_type
            }">
              <option value="15">15s intervals</option>
              <option value="30">30s intervals</option>
              <option value="60">60s intervals</option>
            </select>
          </div>
        </div>
      </div>
    </div>
  `;

  // Load the stream grid automatically
  loadStreamGrid(vertical.vertical_type);
}

// Old card rendering code removed - using split view layout now

// Update stats overview
function updateStatsOverview(verticals) {
  const totalVerticals = verticals.length;
  const totalTerminals = verticals.reduce(
    (sum, v) => sum + (v.total_terminals || 0),
    0
  );
  const totalStreams = verticals.reduce(
    (sum, v) => sum + (v.total_terminals || 0),
    0
  ); // Assuming 1 stream per terminal

  // Count active feeds (you'll need to track this in your state)
  const activeFeeds = 0; // TODO: Implement active feed tracking

  document.getElementById("stat-total-verticals").textContent = totalVerticals;
  document.getElementById("stat-active-feeds").textContent = activeFeeds;
  document.getElementById("stat-total-terminals").textContent = totalTerminals;
  document.getElementById("stat-total-streams").textContent = totalStreams;
}

// Filter verticals by type
function filterVerticals(type) {
  const cards = document.querySelectorAll(".vertical-card");
  const buttons = document.querySelectorAll(".btn-group .btn-outline-light");

  // Update active button
  buttons.forEach((btn) => btn.classList.remove("active"));
  document.getElementById(`filter-${type}`).classList.add("active");

  // Show/hide cards
  cards.forEach((card) => {
    const verticalType = card.getAttribute("data-vertical");
    if (type === "all" || verticalType.toLowerCase() === type.toLowerCase()) {
      card.style.display = "block";
    } else {
      card.style.display = "none";
    }
  });
}

function showCreateVerticalModal() {
  const modal = new bootstrap.Modal(
    document.getElementById("createVerticalModal")
  );
  // Reset terminal naming array
  terminalNamingPerSite = [];
  // Hide preview section
  document.getElementById("sitesPreview").style.display = "none";
  modal.show();
}

async function createVertical() {
  const createButton = document.querySelector(
    '#createVerticalModal button[onclick="createVertical()"]'
  );

  try {
    // Get form data
    const verticalType = document.getElementById("verticalType").value;
    const chainName = document.getElementById("chainName").value.trim();
    const baseRtspPort = parseInt(
      document.getElementById("baseRtspPort").value
    );
    const avgTransactionValue = parseFloat(
      document.getElementById("avgTransactionValue").value
    );
    const siteCount = parseInt(document.getElementById("siteCount").value);
    const terminalsPerSite = parseInt(
      document.getElementById("terminalsPerSite").value
    );

    // Get feature checkboxes
    const supportsReturns = document.getElementById("supportsReturns").checked;
    const supportsExchanges =
      document.getElementById("supportsExchanges").checked;
    const supportsEmployeeDiscount = document.getElementById(
      "supportsEmployeeDiscount"
    ).checked;

    // Validation
    if (!chainName || siteCount <= 0 || terminalsPerSite <= 0) {
      LoadingManager.showCompletionToast(
        "Please fill in all required fields",
        "warning",
        "⚠️ Validation Error"
      );
      return;
    }

    // Show loading states
    if (createButton) {
      LoadingManager.showButtonLoading(
        createButton.id || "createVerticalBtn",
        "Creating vertical..."
      );
    }
    LoadingManager.showInlineLoading(
      "createVerticalModal",
      "Creating vertical configuration..."
    );

    // Prepare vertical data
    const verticalData = {
      vertical_type: verticalType,
      chain_name: chainName,
      base_rtsp_port: baseRtspPort,
      average_transaction_value: avgTransactionValue,
      site_count: siteCount,
      terminals_per_site: terminalsPerSite,
      terminal_naming_per_site:
        terminalNamingPerSite.length === siteCount
          ? terminalNamingPerSite
          : null,
      supports_returns: supportsReturns,
      supports_exchanges: supportsExchanges,
      supports_employee_discount: supportsEmployeeDiscount,
    };

    console.log("Creating vertical with data:", verticalData);

    // Create the vertical
    const response = await fetch("/api/verticals/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(verticalData),
    });

    if (response.ok) {
      const result = await response.json();
      console.log("Vertical created successfully:", result);

      LoadingManager.showCompletionToast(
        `Created ${chainName} vertical successfully!`,
        "success",
        "✅ Vertical Created"
      );

      // Close modal
      const modal = bootstrap.Modal.getInstance(
        document.getElementById("createVerticalModal")
      );
      modal.hide();

      // Refresh verticals list
      await loadVerticals();
    } else {
      const error = await response.text();
      console.error("Failed to create vertical:", response.status, error);
      LoadingManager.showCompletionToast(
        `Failed to create vertical: ${error}`,
        "danger",
        "❌ Creation Failed"
      );
    }
  } catch (error) {
    console.error("Error creating vertical:", error);
    LoadingManager.showCompletionToast(
      "Failed to create vertical due to network error",
      "danger",
      "❌ Network Error"
    );
  } finally {
    // Hide loading states
    if (createButton) {
      LoadingManager.hideButtonLoading(createButton.id || "createVerticalBtn");
    }
    LoadingManager.hideInlineLoading("createVerticalModal");
  }
}

function showSuccess(message) {
  // Simple toast notification
  const toast = document.createElement("div");
  toast.className =
    "toast align-items-center text-white bg-success border-0 position-fixed top-0 end-0 m-3";
  toast.style.zIndex = "9999";
  toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" onclick="this.parentElement.parentElement.remove()"></button>
        </div>
    `;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 5000);
}

function showVerticalRTSP(verticalType) {
  // Show RTSP URLs for this vertical
  alert(`RTSP URLs for ${verticalType} - Feature coming soon!`);
}

function goToSendPage(verticalType) {
  // Set the selected vertical in session storage for the send page
  sessionStorage.setItem("selectedVertical", verticalType);
  // Navigate to send page
  window.location.href = `/send`;
}

function goToAutomationPage(verticalType) {
  // Set the selected vertical in session storage for the automation page
  sessionStorage.setItem("selectedVertical", verticalType);
  // Navigate to automation page
  window.location.href = `/automation`;
}

function startVerticalStreams(verticalType) {
  // Start streaming for this vertical
  alert(`Starting streams for ${verticalType} - Feature coming soon!`);
}

async function viewVerticalDetails(verticalType) {
  try {
    // Fetch vertical details
    const response = await fetch(`/api/verticals/${verticalType}`);
    if (!response.ok) {
      throw new Error(`Failed to load ${verticalType} details`);
    }

    const data = await response.json();

    // Show the details panel
    document.getElementById("vertical-details-row").style.display = "block";
    document.getElementById("vertical-details-title").textContent = `${
      data.config.chain_name
    } (${verticalType.toUpperCase()}) Details`;

    // Render configuration section
    renderVerticalConfig(data.config, verticalType);

    // Render terminals section
    renderVerticalTerminals(data.config, verticalType);

    // Render catalog section
    renderVerticalCatalog(data.catalog, verticalType);

    // Scroll to details
    document
      .getElementById("vertical-details-row")
      .scrollIntoView({ behavior: "smooth" });
  } catch (error) {
    console.error("Error loading vertical details:", error);
    showError("Failed to load vertical details");
  }
}

function renderVerticalConfig(config, verticalType) {
  const configContent = document.getElementById("vertical-config-content");

  configContent.innerHTML = `
    <div class="vertical-config-display">
      <!-- Single Edit Button -->
      <div class="text-end mb-3">
        <button class="btn btn-primary" onclick="openVerticalEditor('${verticalType}')">
          <i class="bi bi-pencil"></i> Edit Configuration
        </button>
      </div>

      <!-- Connection Settings -->
      <div class="mb-4">
        <h6 class="mb-2">Connection Settings</h6>
        <div class="border rounded p-3 bg-light">
          <div class="row">
            <div class="col-md-6">
              <label class="form-label small"><strong>Host/IP:</strong></label>
              <div class="form-control-plaintext small">192.168.1.53</div>
            </div>
            <div class="col-md-3">
              <label class="form-label small"><strong>Port:</strong></label>
              <div class="form-control-plaintext small">${
                config.base_rtsp_port
              }</div>
            </div>
            <div class="col-md-3">
              <label class="form-label small"><strong>Protocol:</strong></label>
              <div class="form-control-plaintext small">TCP</div>
            </div>
          </div>
          <div class="row mt-2">
            <div class="col-md-6">
              <label class="form-label small"><strong>Message Format:</strong></label>
              <div class="form-control-plaintext small">TEXT</div>
            </div>
            <div class="col-md-6">
              <label class="form-label small"><strong>Line Timestamp:</strong></label>
              <div class="form-control-plaintext small">EPOCH</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Vertical Settings -->
      <div class="mb-4">
        <h6 class="mb-2">Vertical Settings</h6>
        <div class="border rounded p-3 bg-light">
          <div class="row">
            <div class="col-md-6">
              <label class="form-label small"><strong>Chain Name:</strong></label>
              <div class="form-control-plaintext small">${
                config.chain_name
              }</div>
            </div>
            <div class="col-md-3">
              <label class="form-label small"><strong>RTSP Port:</strong></label>
              <div class="form-control-plaintext small">${
                config.base_rtsp_port
              }</div>
            </div>
            <div class="col-md-3">
              <label class="form-label small"><strong>Avg Transaction:</strong></label>
              <div class="form-control-plaintext small">$${
                config.average_transaction_value
              }</div>
            </div>
          </div>
          <div class="row mt-2">
            <div class="col-md-4">
              <label class="form-label small"><strong>Returns:</strong></label>
              <div class="form-control-plaintext small">
                <span class="badge ${
                  config.supports_returns ? "bg-success" : "bg-secondary"
                }">
                  ${config.supports_returns ? "Enabled" : "Disabled"}
                </span>
              </div>
            </div>
            <div class="col-md-4">
              <label class="form-label small"><strong>Exchanges:</strong></label>
              <div class="form-control-plaintext small">
                <span class="badge ${
                  config.supports_exchanges ? "bg-success" : "bg-secondary"
                }">
                  ${config.supports_exchanges ? "Enabled" : "Disabled"}
                </span>
              </div>
            </div>
            <div class="col-md-4">
              <label class="form-label small"><strong>Employee Discount:</strong></label>
              <div class="form-control-plaintext small">
                <span class="badge ${
                  config.supports_employee_discount
                    ? "bg-success"
                    : "bg-secondary"
                }">
                  ${config.supports_employee_discount ? "Enabled" : "Disabled"}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  `;
}

function renderVerticalTerminals(config, verticalType) {
  const terminalsContent = document.getElementById(
    "vertical-terminals-content"
  );

  // Count terminals
  let totalTerminals = 0;
  config.sites.forEach((site) => {
    totalTerminals += site.terminals.length;
  });

  terminalsContent.innerHTML = `
    <div class="vertical-terminals-display">
      <!-- Terminals Summary -->
      <div class="mb-3">
        <h6 class="mb-0">Terminals (${totalTerminals} total)</h6>
        <small class="text-muted">Click "Edit Configuration" above to modify terminals</small>
      </div>

      <!-- Terminals Table -->
      <div class="table-responsive">
        <table class="table table-sm table-hover">
          <thead class="table-dark">
            <tr>
              <th>Terminal ID</th>
              <th>Site</th>
              <th>Type</th>
              <th>Operator</th>
              <th>RTSP URL</th>
            </tr>
          </thead>
          <tbody id="terminals-table-body">
            ${config.sites
              .map((site) =>
                site.terminals
                  .map(
                    (terminal) => `
                <tr>
                  <td>
                    <span class="text-primary fw-bold">${
                      terminal.terminal_id
                    }</span><br>
                    <small class="text-muted">${terminal.camera_id}</small>
                  </td>
                  <td>${site.site_id}<br><small class="text-muted">${
                      site.site_name
                    }</small></td>
                  <td>
                    <span class="badge bg-secondary">${
                      terminal.terminal_type || "Register"
                    }</span>
                  </td>
                  <td>${
                    terminal.operator_name
                  }<br><small class="text-muted">ID: ${
                      terminal.operator_id
                    }</small></td>
                  <td>
                    <small class="font-monospace text-break">${
                      terminal.rtsp_url
                    }</small>
                  </td>
                </tr>
              `
                  )
                  .join("")
              )
              .join("")}
          </tbody>
        </table>
      </div>
    </div>
  `;
}

function renderVerticalCatalog(catalog, verticalType) {
  const catalogContent = document.getElementById("vertical-catalog-content");

  if (!catalog || !catalog.items) {
    catalogContent.innerHTML = `
      <div class="text-center py-4">
        <i class="bi bi-inbox display-6 text-muted"></i>
        <h6 class="mt-3">No Catalog Found</h6>
        <p class="text-muted">No product catalog is configured for this vertical.</p>
        <small class="text-muted">Use "Edit Configuration" above to set up a catalog</small>
      </div>
    `;
    return;
  }

  const totalItems = catalog.items.length;
  const totalCategories = new Set(catalog.items.map((item) => item.category))
    .size;
  const avgPrice =
    catalog.items.reduce((sum, item) => sum + item.price, 0) / totalItems;

  catalogContent.innerHTML = `
    <div class="vertical-catalog-display">
      <!-- Catalog Header -->
      <div class="mb-3">
        <h6 class="mb-0">${catalog.chain_name} Product Catalog</h6>
        <small class="text-muted">${totalItems} items across ${totalCategories} categories</small>
      </div>

      <!-- Catalog Stats -->
      <div class="row mb-3">
        <div class="col-md-3">
          <div class="card bg-primary text-white">
            <div class="card-body py-2">
              <div class="d-flex justify-content-between">
                <div>
                  <div class="small">Total Items</div>
                  <div class="h5 mb-0">${totalItems}</div>
                </div>
                <div class="align-self-center">
                  <i class="bi bi-box-seam display-6"></i>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-info text-white">
            <div class="card-body py-2">
              <div class="d-flex justify-content-between">
                <div>
                  <div class="small">Categories</div>
                  <div class="h5 mb-0">${totalCategories}</div>
                </div>
                <div class="align-self-center">
                  <i class="bi bi-tags display-6"></i>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-success text-white">
            <div class="card-body py-2">
              <div class="d-flex justify-content-between">
                <div>
                  <div class="small">Avg Price</div>
                  <div class="h5 mb-0">$${avgPrice.toFixed(2)}</div>
                </div>
                <div class="align-self-center">
                  <i class="bi bi-currency-dollar display-6"></i>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-warning text-white">
            <div class="card-body py-2">
              <div class="d-flex justify-content-between">
                <div>
                  <div class="small">Vertical Type</div>
                  <div class="h5 mb-0">${catalog.vertical_type.toUpperCase()}</div>
                </div>
                <div class="align-self-center">
                  <i class="bi bi-building display-6"></i>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- All Items in Single Table -->
      <div class="catalog-items">
        <div class="d-flex justify-content-between align-items-center mb-2">
          <h6 class="mb-0">All Products (${totalItems} items)</h6>
          <small class="text-muted">Complete product catalog</small>
        </div>
        <div class="table-responsive">
          <table class="table table-sm table-hover">
            <thead class="table-dark">
              <tr>
                <th>SKU</th>
                <th>Name</th>
                <th>Price</th>
                <th>Category</th>
              </tr>
            </thead>
            <tbody>
              ${catalog.items
                .map(
                  (item) => `
                <tr>
                  <td><code>${item.sku}</code></td>
                  <td>${item.name}</td>
                  <td class="text-success fw-bold">$${item.price.toFixed(
                    2
                  )}</td>
                  <td><span class="badge bg-secondary">${
                    item.category
                  }</span></td>
                </tr>
              `
                )
                .join("")}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  `;
}

function hideVerticalDetails() {
  document.getElementById("vertical-details-row").style.display = "none";
}

// Editing functions
async function editConnectionSettings(verticalType) {
  const modal = createEditModal(
    "Edit Connection Settings",
    `
    <div class="row">
      <div class="col-md-6">
        <label class="form-label">Host/IP Address</label>
        <input type="text" class="form-control" id="edit-host" value="192.168.1.53" placeholder="192.168.1.53">
      </div>
      <div class="col-md-3">
        <label class="form-label">Port</label>
        <input type="number" class="form-control" id="edit-port" value="1003" placeholder="1003">
      </div>
      <div class="col-md-3">
        <label class="form-label">Protocol</label>
        <select class="form-select" id="edit-protocol">
          <option value="TCP" selected>TCP</option>
          <option value="UDP">UDP</option>
        </select>
      </div>
    </div>
    <div class="row mt-3">
      <div class="col-md-6">
        <label class="form-label">Message Format</label>
        <select class="form-select" id="edit-format">
          <option value="TEXT" selected>TEXT</option>
          <option value="JSON">JSON</option>
          <option value="XML">XML</option>
        </select>
      </div>
      <div class="col-md-6">
        <label class="form-label">Line Timestamp</label>
        <select class="form-select" id="edit-timestamp">
          <option value="EPOCH" selected>EPOCH</option>
          <option value="ISO8601">ISO8601</option>
          <option value="CUSTOM">CUSTOM</option>
        </select>
      </div>
    </div>
  `,
    () => saveConnectionSettings(verticalType)
  );
}

async function editVerticalSettings(verticalType) {
  // Get current config
  const response = await fetch(`/api/verticals/${verticalType}`);
  const data = await response.json();
  const config = data.config;

  const modal = createEditModal(
    "Edit Vertical Settings",
    `
    <div class="row">
      <div class="col-md-6">
        <label class="form-label">Chain Name</label>
        <input type="text" class="form-control" id="edit-chain-name" value="${
          config.chain_name
        }">
      </div>
      <div class="col-md-3">
        <label class="form-label">RTSP Port</label>
        <input type="number" class="form-control" id="edit-rtsp-port" value="${
          config.base_rtsp_port
        }">
      </div>
      <div class="col-md-3">
        <label class="form-label">Average Transaction ($)</label>
        <input type="number" step="0.01" class="form-control" id="edit-avg-transaction" value="${
          config.average_transaction_value
        }">
      </div>
    </div>
    <div class="row mt-3">
      <div class="col-md-4">
        <div class="form-check">
          <input class="form-check-input" type="checkbox" id="edit-supports-returns" ${
            config.supports_returns ? "checked" : ""
          }>
          <label class="form-check-label" for="edit-supports-returns">Supports Returns</label>
        </div>
      </div>
      <div class="col-md-4">
        <div class="form-check">
          <input class="form-check-input" type="checkbox" id="edit-supports-exchanges" ${
            config.supports_exchanges ? "checked" : ""
          }>
          <label class="form-check-label" for="edit-supports-exchanges">Supports Exchanges</label>
        </div>
      </div>
      <div class="col-md-4">
        <div class="form-check">
          <input class="form-check-input" type="checkbox" id="edit-supports-employee" ${
            config.supports_employee_discount ? "checked" : ""
          }>
          <label class="form-check-label" for="edit-supports-employee">Employee Discount</label>
        </div>
      </div>
    </div>
  `,
    () => saveVerticalSettings(verticalType)
  );
}

function createEditModal(title, content, saveCallback) {
  // Remove existing modal if any
  const existingModal = document.getElementById("editModal");
  if (existingModal) {
    existingModal.remove();
  }

  // Create modal HTML
  const modalHTML = `
    <div class="modal fade" id="editModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">${title}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            ${content}
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
            <button type="button" class="btn btn-primary" onclick="executeModalSave()">Save Changes</button>
          </div>
        </div>
      </div>
    </div>
  `;

  // Add to document
  document.body.insertAdjacentHTML("beforeend", modalHTML);

  // Store save callback
  window.currentModalSaveCallback = saveCallback;

  // Show modal
  const modal = new bootstrap.Modal(document.getElementById("editModal"));
  modal.show();

  return modal;
}

function executeModalSave() {
  if (window.currentModalSaveCallback) {
    window.currentModalSaveCallback();
  }
}

async function saveConnectionSettings(verticalType) {
  // In a real implementation, this would save to backend
  showSuccess("Connection settings updated successfully!");
  const modal = bootstrap.Modal.getInstance(
    document.getElementById("editModal")
  );
  modal.hide();

  // Refresh the view
  setTimeout(() => viewVerticalDetails(verticalType), 500);
}

async function saveVerticalSettings(verticalType) {
  try {
    const updatedConfig = {
      chain_name: document.getElementById("edit-chain-name").value,
      base_rtsp_port: parseInt(document.getElementById("edit-rtsp-port").value),
      average_transaction_value: parseFloat(
        document.getElementById("edit-avg-transaction").value
      ),
      supports_returns: document.getElementById("edit-supports-returns")
        .checked,
      supports_exchanges: document.getElementById("edit-supports-exchanges")
        .checked,
      supports_employee_discount: document.getElementById(
        "edit-supports-employee"
      ).checked,
    };

    const response = await fetch(`/api/verticals/${verticalType}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(updatedConfig),
    });

    if (response.ok) {
      showSuccess("Vertical settings updated successfully!");
      const modal = bootstrap.Modal.getInstance(
        document.getElementById("editModal")
      );
      modal.hide();

      // Refresh the view and verticals list
      setTimeout(() => {
        viewVerticalDetails(verticalType);
        loadVerticals();
      }, 500);
    } else {
      showError("Failed to update vertical settings");
    }
  } catch (error) {
    console.error("Error saving vertical settings:", error);
    showError("Failed to update vertical settings");
  }
}

function editProductCatalog(verticalType) {
  // Navigate to a dedicated catalog editor (could be a new page or modal)
  window.location.href = `/verticals/${verticalType}/catalog`;
}

function editTerminal(verticalType, terminalId) {
  // Show terminal editing modal
  alert(`Edit terminal ${terminalId} - Feature coming soon!`);
}

function addTerminal(verticalType) {
  // Show add terminal modal
  alert(`Add new terminal to ${verticalType} - Feature coming soon!`);
}

function removeTerminal(verticalType, terminalId) {
  if (confirm(`Are you sure you want to remove terminal ${terminalId}?`)) {
    alert(`Remove terminal ${terminalId} - Feature coming soon!`);
  }
}

function copyRTSPUrls(verticalType) {
  alert(`Copy RTSP URLs for ${verticalType} - Feature coming soon!`);
}

function openVerticalEditor(verticalType) {
  // Navigate to dedicated editing page for this vertical
  window.location.href = `/verticals/${verticalType}/edit`;
}

function showError(message) {
  const toast = document.createElement("div");
  toast.className =
    "toast align-items-center text-white bg-danger border-0 position-fixed top-0 end-0 m-3";
  toast.style.zIndex = "9999";
  toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" onclick="this.parentElement.parentElement.remove()"></button>
        </div>
    `;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 8000);
}

// Catalog management functions
function toggleCategory(category) {
  const categoryDiv = document.getElementById(`category-${category}`);
  const toggleIcon = document.getElementById(`toggle-${category}`);

  if (categoryDiv.style.display === "none") {
    categoryDiv.style.display = "block";
    toggleIcon.className = "bi bi-chevron-down";
  } else {
    categoryDiv.style.display = "none";
    toggleIcon.className = "bi bi-chevron-right";
  }
}

function createCatalog(verticalType) {
  alert(`Create catalog for ${verticalType} - Feature coming soon!`);
}

function editCatalog(verticalType) {
  window.location.href = `/verticals/${verticalType}/catalog`;
}

function exportCatalog(verticalType) {
  alert(`Export catalog for ${verticalType} - Feature coming soon!`);
}

function editCatalogItem(verticalType, sku) {
  alert(`Edit item ${sku} for ${verticalType} - Feature coming soon!`);
}

function testCatalogItem(verticalType, sku) {
  alert(
    `Test transaction with item ${sku} for ${verticalType} - Feature coming soon!`
  );
}

function showAllCategoryItems(verticalType, category) {
  alert(
    `Show all items in ${category} for ${verticalType} - Feature coming soon!`
  );
}

// Automation functions
function startVerticalAutomation(verticalType) {
  const frequency = document.getElementById(
    `automation-frequency-${verticalType}`
  ).value;
  const volume = document.getElementById(
    `automation-volume-${verticalType}`
  ).value;
  const startTime = document.getElementById(
    `automation-start-${verticalType}`
  ).value;
  const endTime = document.getElementById(
    `automation-end-${verticalType}`
  ).value;
  const weekdays = document.getElementById(
    `automation-weekdays-${verticalType}`
  ).checked;
  const weekends = document.getElementById(
    `automation-weekends-${verticalType}`
  ).checked;

  const automationConfig = {
    vertical_type: verticalType,
    frequency: parseInt(frequency),
    volume: volume,
    active_hours: {
      start: startTime,
      end: endTime,
    },
    active_days: {
      weekdays: weekdays,
      weekends: weekends,
    },
  };

  // In a real implementation, this would call the automation API
  showSuccess(
    `Started automation for ${verticalType} vertical with ${frequency} minute intervals`
  );

  // Navigate to automation page with pre-configured settings
  const params = new URLSearchParams(automationConfig);
  window.location.href = `/automation?${params.toString()}`;
}

function pauseVerticalAutomation(verticalType) {
  alert(`Pause automation for ${verticalType} - Feature coming soon!`);
}

function stopVerticalAutomation(verticalType) {
  alert(`Stop automation for ${verticalType} - Feature coming soon!`);
}

function configureAdvancedAutomation(verticalType) {
  alert(
    `Advanced automation config for ${verticalType} - Feature coming soon!`
  );
}

// Feed Management Functions
async function startVerticalFeeds(verticalType) {
  try {
    // Update button to show loading state
    const startBtn = document.querySelector(
      `[onclick="startVerticalFeeds('${verticalType}')"]`
    );
    const originalText = startBtn.innerHTML;
    startBtn.innerHTML = '<i class="bi bi-hourglass-split"></i> Starting...';
    startBtn.disabled = true;

    // Update status to show starting
    updateFeedStatus(verticalType, "datafeed", "starting");
    updateFeedStatus(verticalType, "rtsp", "starting");

    console.log(`🚀 Starting AI Sync + RTSP feeds for ${verticalType}...`);

    // Start both video streams AND AI sync transactions with one call
    const response = await fetch(`/api/verticals/${verticalType}/feeds/start`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        sync_mode: "auto", // Let backend decide based on transaction_mode config
      }),
    });

    if (response.ok) {
      const result = await response.json();
      console.log("Feed started successfully:", result);

      // Update status to show running
      updateFeedStatus(verticalType, "datafeed", "running");
      updateFeedStatus(verticalType, "rtsp", "running");

      // Update start button to stop button
      startBtn.innerHTML = '<i class="bi bi-stop-fill"></i> Stop';
      startBtn.className = "btn btn-danger btn-sm";
      startBtn.onclick = () => stopVerticalFeeds(verticalType);
      startBtn.disabled = false;

      showSuccess(
        `✓ ${verticalType.toUpperCase()} streams started: ${
          result.started_streams || result.streams_started
        }/${
          result.total_terminals || result.total_streams
        } video streams active`
      );
    } else {
      const errorText = await response.text();
      throw new Error(
        `Failed to start feeds: ${response.status} - ${errorText}`
      );
    }
  } catch (error) {
    console.error("Error starting vertical feeds:", error);

    // Reset button state
    const startBtn = document.querySelector(
      `[onclick="startVerticalFeeds('${verticalType}')"]`
    );
    if (startBtn) {
      startBtn.innerHTML = '<i class="bi bi-play-fill"></i> Start Selected';
      startBtn.className = "btn btn-success btn-sm";
      startBtn.disabled = false;
    }

    // Update status to show error
    updateFeedStatus(verticalType, "datafeed", "error");
    updateFeedStatus(verticalType, "rtsp", "error");

    showError(`Failed to start ${verticalType} feeds: ${error.message}`);
  }
}

async function stopVerticalFeeds(verticalType) {
  try {
    // Update button to show loading state
    const stopBtn = document.querySelector(
      `[onclick="stopVerticalFeeds('${verticalType}')"]`
    );
    const originalText = stopBtn.innerHTML;
    stopBtn.innerHTML = '<i class="bi bi-hourglass-split"></i> Stopping...';
    stopBtn.disabled = true;

    // Update status to show stopping
    updateFeedStatus(verticalType, "datafeed", "stopping");
    updateFeedStatus(verticalType, "rtsp", "stopping");

    console.log(`Stopping continuous feeds for ${verticalType}...`);

    // Use streams endpoint instead of broken feeds endpoint
    const response = await fetch(
      `/api/verticals/${verticalType}/streams/stop`,
      {
        method: "POST",
      }
    );

    if (response.ok) {
      const result = await response.json();
      console.log("Feed stopped successfully:", result);

      // Update status to show stopped
      updateFeedStatus(verticalType, "datafeed", "stopped");
      updateFeedStatus(verticalType, "rtsp", "stopped");

      // Update stop button back to start button
      stopBtn.innerHTML = '<i class="bi bi-play-fill"></i> Start Selected';
      stopBtn.className = "btn btn-success btn-sm";
      stopBtn.onclick = () => startVerticalFeeds(verticalType);
      stopBtn.disabled = false;

      showSuccess(
        `✓ ${verticalType.toUpperCase()} streams stopped: ${
          result.stopped_streams || result.streams_stopped
        }/${
          result.total_terminals || result.total_streams
        } video streams stopped`
      );
    } else {
      const errorText = await response.text();
      throw new Error(
        `Failed to stop feeds: ${response.status} - ${errorText}`
      );
    }
  } catch (error) {
    console.error("Error stopping vertical feeds:", error);

    // Reset button state
    const stopBtn = document.querySelector(
      `[onclick="stopVerticalFeeds('${verticalType}')"]`
    );
    if (stopBtn) {
      stopBtn.innerHTML = '<i class="bi bi-stop-fill"></i> Stop';
      stopBtn.disabled = false;
    }

    // Update status to show error
    updateFeedStatus(verticalType, "datafeed", "error");
    updateFeedStatus(verticalType, "rtsp", "error");

    showError(`Failed to stop ${verticalType} feeds: ${error.message}`);
  }
}

async function startDataFeed(verticalType) {
  try {
    console.log(`[DataFeed] Starting for vertical: ${verticalType}`);

    // Get vertical configuration first
    const configResponse = await fetch(`/api/verticals/${verticalType}`);
    if (!configResponse.ok) {
      const errorText = await configResponse.text();
      throw new Error(
        `Failed to load vertical configuration: ${configResponse.status} - ${errorText}`
      );
    }

    const verticalData = await configResponse.json();
    console.log(`[DataFeed] Loaded config:`, verticalData);

    const terminals = [];

    // Extract all terminals from sites
    if (verticalData.config && verticalData.config.sites) {
      verticalData.config.sites.forEach((site) => {
        site.terminals.forEach((terminal) => {
          terminals.push(terminal.terminal_id); // Just the ID string, not object
        });
      });
    } else {
      throw new Error("No sites/terminals found in vertical configuration");
    }

    console.log(`[DataFeed] Found ${terminals.length} terminals:`, terminals);

    // Get automation settings from config
    const automationSettings = verticalData.config.automation_settings || {};
    const frequencySeconds =
      automationSettings.transaction_frequency_seconds || 60; // Default 60 seconds
    const minItems = automationSettings.min_items_per_transaction || 1;
    const maxItems = automationSettings.max_items_per_transaction || 5;

    console.log(
      `[DataFeed] Using frequency: ${frequencySeconds} seconds, items: ${minItems}-${maxItems}`
    );

    // Create a unique schedule first
    const scheduleId = `${verticalType}_schedule_${Date.now()}`;
    const taskId = `${verticalType}_task_${Date.now()}`;

    // Convert frequency to interval minutes (minimum 1 minute)
    const intervalMinutes = Math.max(1, Math.round(frequencySeconds / 60));

    const scheduleData = {
      id: scheduleId,
      name: `${verticalType.toUpperCase()} Transaction Schedule`,
      enabled: true,
      start_time: "00:00:00", // Start at midnight - run 24/7
      end_time: "23:59:59", // End at 11:59 PM
      days_of_week: [0, 1, 2, 3, 4, 5, 6], // All days
      recurrence: "interval",
      interval_minutes: intervalMinutes,
    };

    console.log(`[DataFeed] Creating schedule:`, scheduleData);

    // Create schedule first
    const scheduleResponse = await fetch("/api/automation/schedules", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(scheduleData),
    });

    if (!scheduleResponse.ok) {
      const errorText = await scheduleResponse.text();
      throw new Error(
        `Failed to create schedule: ${scheduleResponse.status} - ${errorText}`
      );
    }

    // Create automation task with vertical-specific configuration
    const taskData = {
      id: taskId,
      type: "transaction",
      schedule_id: scheduleId,
      enabled: true,
      config: {
        rate_tps: 1.0,
        terminals: terminals, // Array of terminal ID strings
        vertical_type: verticalType, // Add vertical type for catalog lookup
        randomize_items: true,
        min_items: minItems,
        max_items: maxItems,
      },
    };

    console.log(`[DataFeed] Creating automation task:`, taskData);

    const taskResponse = await fetch("/api/automation/tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(taskData),
    });

    if (taskResponse.ok) {
      const result = await taskResponse.json();
      console.log(`[DataFeed] Successfully created task:`, result);

      // Now start the schedule to activate the tasks
      console.log(`[DataFeed] Starting schedule: ${scheduleId}`);
      const startResponse = await fetch(
        `/api/automation/schedules/${scheduleId}/start`,
        {
          method: "POST",
        }
      );

      if (startResponse.ok) {
        const startResult = await startResponse.json();
        console.log(`[DataFeed] Schedule started:`, startResult);
        return {
          success: true,
          message: `Data feed started (${frequencySeconds}s intervals, ${startResult.tasks_scheduled} tasks scheduled)`,
          taskId: result.id,
          scheduleId: scheduleId,
          frequency: frequencySeconds,
        };
      } else {
        const errorText = await startResponse.text();
        console.warn(
          `[DataFeed] Failed to start schedule: ${startResponse.status} - ${errorText}`
        );
        return {
          success: true,
          message: `Data feed created but may need manual activation (${frequencySeconds}s intervals)`,
          taskId: result.id,
          scheduleId: scheduleId,
          frequency: frequencySeconds,
        };
      }
    } else {
      const errorText = await taskResponse.text();
      console.error(
        `[DataFeed] Task creation error:`,
        taskResponse.status,
        errorText
      );

      // Try to clean up schedule if task creation failed
      try {
        await fetch(`/api/automation/schedules/${scheduleId}`, {
          method: "DELETE",
        });
      } catch (e) {
        console.warn("Failed to cleanup schedule:", e);
      }

      return {
        success: false,
        error: `Task creation failed: ${taskResponse.status} - ${errorText}`,
      };
    }
  } catch (error) {
    console.error("[DataFeed] Exception:", error);
    return { success: false, error: error.message };
  }
}

async function startRTSPStreams(verticalType) {
  try {
    console.log(`[RTSP] Starting for vertical: ${verticalType}`);

    // Get vertical configuration
    const configResponse = await fetch(`/api/verticals/${verticalType}`);
    if (!configResponse.ok) {
      const errorText = await configResponse.text();
      throw new Error(
        `Failed to load vertical configuration: ${configResponse.status} - ${errorText}`
      );
    }

    const verticalData = await configResponse.json();
    console.log(`[RTSP] Loaded config:`, verticalData);

    // Get video file from automation settings with detailed debugging
    const automationSettings = verticalData.config.automation_settings;
    console.log(`[RTSP] Automation settings:`, automationSettings);

    let videoFile = "default_video.mp4"; // Default fallback

    if (automationSettings) {
      if (automationSettings.video_file) {
        videoFile = automationSettings.video_file;
        console.log(`[RTSP] Using primary video: ${videoFile}`);
      } else if (automationSettings.fallback_video) {
        videoFile = automationSettings.fallback_video;
        console.log(`[RTSP] Using fallback video: ${videoFile}`);
      } else {
        console.warn(
          `[RTSP] No video_file or fallback_video found in automation settings`
        );
      }
    } else {
      console.warn(`[RTSP] No automation_settings found in config`);
    }

    console.log(`[RTSP] Final video file selected: ${videoFile}`);

    const streamRequests = [];

    // Build individual stream start requests
    if (verticalData.config && verticalData.config.sites) {
      verticalData.config.sites.forEach((site) => {
        site.terminals.forEach((terminal) => {
          streamRequests.push({
            url: terminal.rtsp_url,
            video: videoFile, // Use configured video
          });
        });
      });
    } else {
      throw new Error("No sites/terminals found in vertical configuration");
    }

    console.log(
      `[RTSP] Found ${streamRequests.length} streams to start:`,
      streamRequests
    );

    if (streamRequests.length === 0) {
      return { success: false, error: "No RTSP URLs found for this vertical" };
    }

    // Start each stream individually using the correct endpoint
    const results = [];
    for (const stream of streamRequests) {
      console.log(
        `[RTSP] Starting stream: ${stream.url} with video: ${stream.video}`
      );

      try {
        const response = await fetch(
          `/api/rtsp/streams/start?video=${encodeURIComponent(
            stream.video
          )}&url=${encodeURIComponent(stream.url)}`,
          {
            method: "POST",
          }
        );

        if (response.ok) {
          const result = await response.json();
          console.log(`[RTSP] Stream started successfully:`, result);
          results.push({ success: true, url: stream.url, result });
        } else {
          const errorText = await response.text();
          console.error(
            `[RTSP] Failed to start stream ${stream.url}:`,
            response.status,
            errorText
          );
          results.push({
            success: false,
            url: stream.url,
            error: `${response.status}: ${errorText}`,
          });
        }
      } catch (error) {
        console.error(`[RTSP] Exception starting stream ${stream.url}:`, error);
        results.push({ success: false, url: stream.url, error: error.message });
      }
    }

    // Check overall success
    const successCount = results.filter((r) => r.success).length;
    const failureCount = results.filter((r) => !r.success).length;

    if (successCount > 0) {
      console.log(
        `[RTSP] Started ${successCount}/${streamRequests.length} streams successfully`
      );
      return {
        success: true,
        message: `Started ${successCount}/${streamRequests.length} RTSP streams (${videoFile})`,
        details: results,
        video: videoFile,
      };
    } else {
      const errors = results
        .filter((r) => !r.success)
        .map((r) => `${r.url}: ${r.error}`);
      return {
        success: false,
        error: `Failed to start any streams: ${errors.join("; ")}`,
        details: results,
      };
    }
  } catch (error) {
    console.error("[RTSP] Exception:", error);
    return { success: false, error: error.message };
  }
}

async function stopDataFeed(verticalType) {
  try {
    // Get all automation tasks and stop ones for this vertical
    const response = await fetch("/api/automation/tasks");
    if (response.ok) {
      const tasks = await response.json();
      const verticalTasks = tasks.filter(
        (task) => task.name && task.name.includes(verticalType.toUpperCase())
      );

      // Stop each task
      for (const task of verticalTasks) {
        await fetch(`/api/automation/tasks/${task.id}`, {
          method: "DELETE",
        });
      }
    }

    return { success: true, message: "Data feed stopped successfully" };
  } catch (error) {
    console.error("Error stopping data feed:", error);
    return { success: false, error: error.message };
  }
}

async function stopRTSPStreams(verticalType) {
  try {
    console.log(`[RTSP] Stopping streams for vertical: ${verticalType}`);

    // Get vertical configuration to know which streams to stop
    const configResponse = await fetch(`/api/verticals/${verticalType}`);
    if (!configResponse.ok) {
      // If we can't get config, try to stop all active streams
      console.warn(
        "[RTSP] Could not load config, attempting to stop all active streams"
      );
      return await stopAllActiveStreams();
    }

    const verticalData = await configResponse.json();
    const streamUrls = [];

    // Build list of URLs to stop
    if (verticalData.config && verticalData.config.sites) {
      verticalData.config.sites.forEach((site) => {
        site.terminals.forEach((terminal) => {
          streamUrls.push(terminal.rtsp_url);
        });
      });
    }

    console.log(`[RTSP] Stopping ${streamUrls.length} streams:`, streamUrls);

    if (streamUrls.length === 0) {
      return { success: true, message: "No streams to stop for this vertical" };
    }

    // Stop each stream individually
    const results = [];
    for (const url of streamUrls) {
      try {
        const response = await fetch(
          `/api/rtsp/streams/stop?url=${encodeURIComponent(url)}`,
          {
            method: "POST",
          }
        );

        if (response.ok) {
          const result = await response.json();
          console.log(`[RTSP] Stream stopped:`, url, result);
          results.push({ success: true, url, result });
        } else {
          const errorText = await response.text();
          console.warn(
            `[RTSP] Failed to stop stream ${url}:`,
            response.status,
            errorText
          );
          results.push({
            success: false,
            url,
            error: `${response.status}: ${errorText}`,
          });
        }
      } catch (error) {
        console.error(`[RTSP] Exception stopping stream ${url}:`, error);
        results.push({ success: false, url, error: error.message });
      }
    }

    const successCount = results.filter((r) => r.success).length;
    console.log(`[RTSP] Stopped ${successCount}/${streamUrls.length} streams`);

    return {
      success: true,
      message: `Stopped ${successCount}/${streamUrls.length} RTSP streams`,
      details: results,
    };
  } catch (error) {
    console.error("[RTSP] Exception stopping streams:", error);
    return { success: false, error: error.message };
  }
}

async function stopAllActiveStreams() {
  try {
    // Get all active streams first
    const streamsResponse = await fetch("/api/rtsp/streams");
    if (!streamsResponse.ok) {
      return { success: false, error: "Could not get active streams list" };
    }

    const streamsData = await streamsResponse.json();
    const activeStreams = streamsData.streams || [];

    console.log(`[RTSP] Found ${activeStreams.length} active streams to stop`);

    if (activeStreams.length === 0) {
      return { success: true, message: "No active streams to stop" };
    }

    // Stop each active stream
    const results = [];
    for (const stream of activeStreams) {
      const url = stream.url || stream.stream_url;
      if (url) {
        try {
          const response = await fetch(
            `/api/rtsp/streams/stop?url=${encodeURIComponent(url)}`,
            {
              method: "POST",
            }
          );

          if (response.ok) {
            results.push({ success: true, url });
          } else {
            results.push({ success: false, url, error: `${response.status}` });
          }
        } catch (error) {
          results.push({ success: false, url, error: error.message });
        }
      }
    }

    const successCount = results.filter((r) => r.success).length;
    return {
      success: true,
      message: `Stopped ${successCount}/${activeStreams.length} active streams`,
    };
  } catch (error) {
    console.error("[RTSP] Exception stopping all streams:", error);
    return { success: false, error: error.message };
  }
}

function updateFeedStatus(verticalType, feedType, status) {
  const statusElement = document.getElementById(
    `${feedType}-status-${verticalType}`
  );
  if (!statusElement) return;

  let badgeClass, icon, text;

  switch (status) {
    case "running":
      badgeClass = "bg-success";
      icon = "bi-play-circle-fill";
      text = "Running";
      break;
    case "stopped":
      badgeClass = "bg-secondary";
      icon = "bi-pause-circle";
      text = "Stopped";
      break;
    case "starting":
      badgeClass = "bg-warning";
      icon = "bi-hourglass-split";
      text = "Starting...";
      break;
    case "stopping":
      badgeClass = "bg-warning";
      icon = "bi-hourglass-split";
      text = "Stopping...";
      break;
    case "error":
      badgeClass = "bg-danger";
      icon = "bi-exclamation-triangle";
      text = "Error";
      break;
    default:
      badgeClass = "bg-secondary";
      icon = "bi-pause-circle";
      text = "Unknown";
  }

  statusElement.className = `badge ${badgeClass}`;
  statusElement.innerHTML = `<i class="bi ${icon}"></i> ${text}`;
}

// Initialize feed status on page load
document.addEventListener("DOMContentLoaded", function () {
  // Check status of feeds for all verticals
  setTimeout(checkAllFeedStatus, 1000);
});

async function checkAllFeedStatus() {
  // Check if there are any active automation tasks or RTSP streams
  try {
    const [automationResponse, rtspResponse] = await Promise.all([
      fetch("/api/automation/tasks"),
      fetch("/api/rtsp/streams/active"),
    ]);

    if (automationResponse.ok) {
      const tasks = await automationResponse.json();
      const activeTasks = tasks.filter((task) => task.enabled);

      // Update status for each vertical based on active tasks
      currentVerticals.forEach((vertical) => {
        const hasActiveDataFeed = activeTasks.some(
          (task) =>
            task.name &&
            task.name.includes(vertical.vertical_type.toUpperCase())
        );

        updateFeedStatus(
          vertical.vertical_type,
          "datafeed",
          hasActiveDataFeed ? "running" : "stopped"
        );
      });
    }

    if (rtspResponse.ok) {
      const rtspStatus = await rtspResponse.json();
      const hasActiveStreams =
        rtspStatus.active_streams && rtspStatus.active_streams.length > 0;

      // Update RTSP status for all verticals
      currentVerticals.forEach((vertical) => {
        updateFeedStatus(
          vertical.vertical_type,
          "rtsp",
          hasActiveStreams ? "running" : "stopped"
        );
      });
    }
  } catch (error) {
    console.error("Error checking feed status:", error);
  }
}

// Stream Control Functions
function toggleStreamControls(verticalType) {
  const controls = document.getElementById(`stream-controls-${verticalType}`);
  const toggle = document.getElementById(`stream-toggle-${verticalType}`);

  if (controls.classList.contains("show")) {
    controls.classList.remove("show");
    toggle.className = "bi bi-chevron-down";
  } else {
    controls.classList.add("show");
    toggle.className = "bi bi-chevron-up";
    loadStreamGrid(verticalType);
  }
}

async function loadStreamGrid(verticalType) {
  const grid = document.getElementById(`streams-grid-${verticalType}`);
  if (!grid) return;

  try {
    // Get actual terminal configuration for this vertical
    const configResponse = await fetch(`/api/verticals/${verticalType}`);
    if (!configResponse.ok) {
      grid.innerHTML =
        '<div class="text-center text-muted">Unable to load terminal configuration</div>';
      return;
    }

    const verticalData = await configResponse.json();
    const terminals = [];

    // Extract all terminals from sites
    if (verticalData.config && verticalData.config.sites) {
      verticalData.config.sites.forEach((site) => {
        site.terminals.forEach((terminal) => {
          terminals.push({
            id: terminal.terminal_id,
            name: terminal.terminal_name || terminal.terminal_id,
            rtsp_url: terminal.rtsp_url,
            site: site.site_id,
            operator: terminal.operator_name || "Unknown",
          });
        });
      });
    }

    if (terminals.length === 0) {
      grid.innerHTML =
        '<div class="text-center text-muted">No terminals configured</div>';
      return;
    }

    // Generate terminal-specific stream controls - compact card layout
    let streamHTML = "";
    terminals.forEach((terminal, index) => {
      const shortId = terminal.id.replace(/[^a-zA-Z0-9]/g, ""); // Clean ID for DOM
      const transactionMode = terminal.transaction_mode || "random";
      const modeIcon = transactionMode === "ai_sync" ? "robot" : "shuffle";
      const modeColor =
        transactionMode === "ai_sync" ? "text-info" : "text-warning";

      streamHTML += `
        <div class="col-lg-2 col-md-3 col-sm-4 col-6 mb-2">
          <div class="terminal-stream-card" id="card-${shortId}" data-transaction-mode="${transactionMode}" data-rtsp-url="${
        terminal.rtsp_url
      }" data-terminal-id="${terminal.id}">
            <div class="terminal-id">${terminal.id}</div>
            <div class="terminal-mode" title="Transaction Mode: ${
              transactionMode === "ai_sync" ? "AI Sync" : "Random"
            }">
              <i class="bi bi-${modeIcon} ${modeColor}"></i>
            </div>
            <div class="terminal-status" id="status-${shortId}">
              <span class="status-dot" id="dot-${shortId}"></span>
              <span class="status-text">Offline</span>
            </div>
            <div class="terminal-actions">
              <button class="btn-stream-toggle" id="toggle-${shortId}" 
                      data-state="stopped"
                      onclick="toggleTerminalStream('${
                        terminal.rtsp_url
                      }', '${shortId}', '${verticalType}')" 
                      title="Start Terminal (Video + Transactions)">
                <i class="bi bi-play-circle-fill"></i>
              </button>
              <button class="btn-stream-settings" onclick="showTerminalSettings('${
                terminal.id
              }', '${verticalType}')" title="Terminal Settings">
                <i class="bi bi-gear-fill"></i>
              </button>
            </div>
          </div>
        </div>
      `;
    });

    grid.innerHTML = streamHTML;

    // Check current stream status for actual terminals
    await updateTerminalStreamStatuses(verticalType, terminals);
  } catch (error) {
    console.error("Error loading stream grid:", error);
    grid.innerHTML =
      '<div class="text-center text-danger">Error loading terminals</div>';
  }
}

// 🎯 UNIFIED Terminal Control - ONE button does everything!
async function toggleTerminalStream(rtspUrl, terminalShortId, verticalType) {
  const toggleButton = document.getElementById(`toggle-${terminalShortId}`);
  const currentState = toggleButton?.getAttribute("data-state") || "stopped";

  if (currentState === "stopped") {
    await startTerminalStream(rtspUrl, terminalShortId, verticalType);
  } else {
    await stopTerminalStream(rtspUrl, terminalShortId, verticalType);
  }
}

// Terminal-specific stream control functions
async function startTerminalStream(rtspUrl, terminalShortId, verticalType) {
  const startButton = document.querySelector(
    `button[onclick*="startTerminalStream('${rtspUrl}'"`
  );

  // ✨ V2.0.3: Show loading state immediately (non-blocking UI)
  const card = document.getElementById(`card-${terminalShortId}`);
  if (card) {
    card.classList.add("loading");
  }

  const statusElement = document.getElementById(`status-${terminalShortId}`);
  if (statusElement) {
    const statusText = statusElement.querySelector(".status-text");
    if (statusText) statusText.textContent = "Starting...";
  }

  try {
    console.log(`🚀 Starting terminal (unified): ${rtspUrl}`);

    // ✨ V2.0.3: Get terminal ID from card data attribute for accuracy
    const cardElement = document.getElementById(`card-${terminalShortId}`);
    const fullTerminalId = cardElement?.getAttribute("data-terminal-id") || "";

    if (!fullTerminalId) {
      console.error("Terminal ID not found for card:", terminalShortId);
      throw new Error("Terminal ID not found");
    }

    console.log(`Starting terminal: ${fullTerminalId} (${verticalType})`);

    // 🎯 NEW UNIFIED ENDPOINT - Starts BOTH RTSP + Transactions together!
    // ✨ V2.0.3: Fire request without await to prevent blocking other starts
    fetch(`/api/terminals/${verticalType}/${fullTerminalId}/start`, {
      method: "POST",
    })
      .then(async (response) => {
        if (response.ok) {
          const result = await response.json();
          console.log(`✅ Terminal started (unified):`, result);

          // Update status to streaming
          const statusEl = document.getElementById(`status-${terminalShortId}`);
          if (statusEl) {
            const statusText = statusEl.querySelector(".status-text");
            const statusDot = statusEl.querySelector(".status-dot");
            if (statusText) {
              if (result.transactions && result.transactions.success) {
                statusText.textContent = "Active"; // Video + Data
              } else {
                statusText.textContent = "Video Only"; // Just video
              }
            }
            if (statusDot) statusDot.classList.add("active");
          }

          // Show detailed success message
          let message = `Stream started for ${result.terminal_id}`;
          if (result.transactions) {
            if (result.transaction_mode === "ai_sync") {
              message += ` (AI Sync: ${
                result.transactions.cue_count || 0
              } cues)`;
            } else {
              message += ` (Random mode)`;
            }
          }

          LoadingManager.showCompletionToast(
            message,
            "success",
            "✅ Terminal Started"
          );

          // 🔄 Update toggle button to STOP state
          const toggleButton = document.getElementById(
            `toggle-${terminalShortId}`
          );
          if (toggleButton) {
            toggleButton.setAttribute("data-state", "active");
            toggleButton.innerHTML = '<i class="bi bi-stop-circle-fill"></i>';
            toggleButton.title = "Stop Terminal (Video + Transactions)";
            toggleButton.classList.add("active");
          }

          // Update overall vertical status
          setTimeout(updateVerticalStatuses, 1000);
        } else {
          throw new Error(`Failed to start terminal: ${response.status}`);
        }
      })
      .catch((error) => {
        console.error("Error starting terminal stream:", error);

        // Update status to show error
        const statusEl = document.getElementById(`status-${terminalShortId}`);
        if (statusEl) {
          const statusText = statusEl.querySelector(".status-text");
          if (statusText) statusText.textContent = "Error";
        }

        LoadingManager.showCompletionToast(
          `Failed to start terminal stream: ${error.message}`,
          "danger",
          "❌ Stream Error"
        );
      })
      .finally(() => {
        // Remove loading state from card
        const cardEl = document.getElementById(`card-${terminalShortId}`);
        if (cardEl) {
          cardEl.classList.remove("loading");
        }
      });
  } catch (error) {
    console.error("Error in startTerminalStream:", error);
  }
}

async function stopTerminalStream(rtspUrl, terminalShortId, verticalType) {
  const stopButton = document.querySelector(
    `button[onclick*="stopTerminalStream('${rtspUrl}'"`
  );

  try {
    console.log(`🛑 Stopping terminal (unified): ${rtspUrl}`);

    // Show loading state on the specific terminal card
    const card = document.getElementById(`card-${terminalShortId}`);
    if (card) {
      card.classList.add("loading");
    }

    // Update status to show stopping
    const statusElement = document.getElementById(`status-${terminalShortId}`);
    if (statusElement) {
      const statusText = statusElement.querySelector(".status-text");
      if (statusText) statusText.textContent = "Stopping...";
    }

    // ✨ V2.0.3: Get terminal ID from card data attribute for accuracy
    const cardElement = document.getElementById(`card-${terminalShortId}`);
    const fullTerminalId = cardElement?.getAttribute("data-terminal-id") || "";

    if (!fullTerminalId) {
      console.error("Terminal ID not found for card:", terminalShortId);
      throw new Error("Terminal ID not found");
    }

    console.log(`Stopping terminal: ${fullTerminalId} (${verticalType})`);

    // 🎯 NEW UNIFIED ENDPOINT - Stops BOTH RTSP + Transactions together!
    const response = await fetch(
      `/api/terminals/${verticalType}/${fullTerminalId}/stop`,
      { method: "POST" }
    );

    if (response.ok) {
      const result = await response.json();
      console.log(`✅ Terminal stopped (unified):`, result);

      // Update status to offline
      if (statusElement) {
        const statusText = statusElement.querySelector(".status-text");
        const statusDot = statusElement.querySelector(".status-dot");
        if (statusText) statusText.textContent = "Offline";
        if (statusDot) statusDot.classList.remove("active");
      }

      LoadingManager.showCompletionToast(
        `Stopped ${result.terminal_id}`,
        "success",
        "✅ Terminal Stopped"
      );

      // 🔄 Update toggle button back to START state
      const toggleButton = document.getElementById(`toggle-${terminalShortId}`);
      if (toggleButton) {
        toggleButton.setAttribute("data-state", "stopped");
        toggleButton.innerHTML = '<i class="bi bi-play-circle-fill"></i>';
        toggleButton.title = "Start Terminal (Video + Transactions)";
        toggleButton.classList.remove("active");
      }

      // Update overall vertical status
      setTimeout(updateVerticalStatuses, 1000);
    } else {
      throw new Error(`Failed to stop terminal: ${response.status}`);
    }
  } catch (error) {
    console.error("Error stopping terminal stream:", error);

    // Update status to show error
    const statusElement = document.getElementById(`status-${terminalShortId}`);
    if (statusElement) {
      const statusText = statusElement.querySelector(".status-text");
      if (statusText) statusText.textContent = "Error";
    }

    LoadingManager.showCompletionToast(
      `Failed to stop terminal stream: ${error.message}`,
      "danger",
      "❌ Stream Error"
    );
  } finally {
    // Remove loading state from card
    const card = document.getElementById(`card-${terminalShortId}`);
    if (card) {
      card.classList.remove("loading");
    }
  }
}

async function updateTerminalStreamStatuses(verticalType, terminals) {
  try {
    // Get vertical-specific stream status
    const response = await fetch(
      `/api/verticals/${verticalType}/streams/status`
    );
    if (!response.ok) return;

    const statusData = await response.json();

    // Update each terminal's status and card appearance
    terminals.forEach((terminal) => {
      const shortId = terminal.id.replace(/[^a-zA-Z0-9]/g, "");
      const statusElement = document.getElementById(`status-${shortId}`);
      const statusDot = document.getElementById(`dot-${shortId}`);
      const card = document.getElementById(`card-${shortId}`);
      const statusText = statusElement?.querySelector(".status-text");

      if (statusElement && statusData.terminal_status) {
        const terminalStatus = statusData.terminal_status.find(
          (ts) => ts.rtsp_url === terminal.rtsp_url
        );

        if (terminalStatus && terminalStatus.is_streaming) {
          if (statusText) statusText.textContent = "Streaming";
          if (statusDot) statusDot.classList.add("active");
          if (card) card.classList.add("streaming");
        } else {
          if (statusText) statusText.textContent = "Offline";
          if (statusDot) statusDot.classList.remove("active");
          if (card) card.classList.remove("streaming");
        }
      }
    });
  } catch (error) {
    console.error("Error updating terminal stream statuses:", error);
  }
}

async function startAllStreams(verticalType) {
  const startButton = document.querySelector(
    `button[onclick="startAllStreams('${verticalType}')"]`
  );

  try {
    console.log(
      `✨ V2.0.3: Starting all streams for ${verticalType} in parallel...`
    );

    // Show button loading state
    if (startButton) {
      LoadingManager.showButtonLoading(
        startButton.id || `start-${verticalType}`,
        "Starting streams..."
      );
    }

    // Show inline loading for the stream controls section
    LoadingManager.showInlineLoading(
      `stream-controls-${verticalType}`,
      "Starting all streams..."
    );

    // 🎯 V2.0.3: Get all terminals for this vertical and start them in parallel
    const grid = document.getElementById(`streams-grid-${verticalType}`);
    if (!grid) {
      throw new Error("Stream grid not found");
    }

    // Find all terminal cards for this vertical
    const terminalCards = grid.querySelectorAll(".terminal-stream-card");
    const startPromises = [];

    terminalCards.forEach((card) => {
      const terminalId = card.id.replace("card-", "");
      const toggleButton = card.querySelector(".btn-stream-toggle");
      const currentState =
        toggleButton?.getAttribute("data-state") || "stopped";

      // Only start terminals that are currently stopped
      if (currentState === "stopped") {
        const rtspUrl = card.getAttribute("data-rtsp-url") || "";
        // Fire all start requests in parallel - don't await
        startPromises.push(
          startTerminalStream(rtspUrl, terminalId, verticalType)
        );
      }
    });

    // ✨ V2.0.3: Wait for all parallel starts to complete
    const results = await Promise.allSettled(startPromises);
    const successCount = results.filter((r) => r.status === "fulfilled").length;
    const errorCount = results.filter((r) => r.status === "rejected").length;

    const message =
      errorCount === 0
        ? `Started ${successCount} stream(s) for ${verticalType}`
        : `Started ${successCount}/${startPromises.length} streams (${errorCount} failed)`;

    LoadingManager.showCompletionToast(
      message,
      errorCount === 0 ? "success" : "warning",
      `✅ ${verticalType.toUpperCase()}`
    );

    // Refresh the stream grid and status
    setTimeout(() => {
      loadStreamGrid(verticalType);
      updateVerticalStatuses();
    }, 1000);
  } catch (error) {
    console.error(`Error starting all streams for ${verticalType}:`, error);
    LoadingManager.showCompletionToast(
      `Failed to start ${verticalType} streams: ${error.message}`,
      "danger",
      `❌ ${verticalType.toUpperCase()}`
    );
  } finally {
    // Hide loading states
    if (startButton) {
      LoadingManager.hideButtonLoading(
        startButton.id || `start-${verticalType}`
      );
    }
    LoadingManager.hideInlineLoading(`stream-controls-${verticalType}`);
  }
}

async function stopAllStreams(verticalType) {
  const stopButton = document.querySelector(
    `button[onclick="stopAllStreams('${verticalType}')"]`
  );

  try {
    console.log(
      `✨ V2.0.3: Stopping all streams for ${verticalType} in parallel...`
    );

    // Show button loading state
    if (stopButton) {
      LoadingManager.showButtonLoading(
        stopButton.id || `stop-${verticalType}`,
        "Stopping streams..."
      );
    }

    // Show inline loading for the stream controls section
    LoadingManager.showInlineLoading(
      `stream-controls-${verticalType}`,
      "Stopping all streams..."
    );

    // 🎯 V2.0.3: Get all terminals for this vertical and stop them in parallel
    const grid = document.getElementById(`streams-grid-${verticalType}`);
    if (!grid) {
      throw new Error("Stream grid not found");
    }

    // Find all terminal cards for this vertical
    const terminalCards = grid.querySelectorAll(".terminal-stream-card");
    const stopPromises = [];

    terminalCards.forEach((card) => {
      const terminalId = card.id.replace("card-", "");
      const toggleButton = card.querySelector(".btn-stream-toggle");
      const currentState =
        toggleButton?.getAttribute("data-state") || "stopped";

      // Only stop terminals that are currently active
      if (currentState === "active") {
        const rtspUrl = card.getAttribute("data-rtsp-url") || "";
        // Fire all stop requests in parallel - don't await
        stopPromises.push(
          stopTerminalStream(rtspUrl, terminalId, verticalType)
        );
      }
    });

    // ✨ V2.0.3: Wait for all parallel stops to complete
    const results = await Promise.allSettled(stopPromises);
    const successCount = results.filter((r) => r.status === "fulfilled").length;
    const errorCount = results.filter((r) => r.status === "rejected").length;

    const message =
      errorCount === 0
        ? `Stopped ${successCount} stream(s) for ${verticalType}`
        : `Stopped ${successCount}/${stopPromises.length} streams (${errorCount} failed)`;

    LoadingManager.showCompletionToast(
      message,
      errorCount === 0 ? "success" : "warning",
      `✅ ${verticalType.toUpperCase()}`
    );

    // Refresh the stream grid and status
    setTimeout(() => {
      loadStreamGrid(verticalType);
      updateVerticalStatuses();
    }, 1000);
  } catch (error) {
    console.error(`Error stopping all streams for ${verticalType}:`, error);
    LoadingManager.showCompletionToast(
      `Failed to stop ${verticalType} streams: ${error.message}`,
      "danger",
      `❌ ${verticalType.toUpperCase()}`
    );
  } finally {
    // Hide loading states
    if (stopButton) {
      LoadingManager.hideButtonLoading(stopButton.id || `stop-${verticalType}`);
    }
    LoadingManager.hideInlineLoading(`stream-controls-${verticalType}`);
  }
}

async function startStream(streamId, verticalType) {
  try {
    const statusBadge = document.getElementById(`status-${streamId}`);
    if (statusBadge) {
      statusBadge.className = "badge bg-warning";
      statusBadge.textContent = "Starting...";
    }

    // Get vertical config for video file
    const configResponse = await fetch(`/api/verticals/${verticalType}`);
    const verticalData = await configResponse.json();
    const videoFile =
      verticalData.config?.automation_settings?.video_file ||
      "default_video.mp4";

    // Start the stream
    const streamNumber = streamId.replace("stream", "");
    const host = window.location.hostname || "127.0.0.1";
    const port = verticalData.config?.base_rtsp_port || 8554;
    const streamUrl = `rtsp://${host}:${port}/stream${streamNumber}`;

    const response = await fetch(
      `/api/rtsp/streams/start?video=${encodeURIComponent(
        videoFile
      )}&url=${encodeURIComponent(streamUrl)}`,
      { method: "POST" }
    );

    if (response.ok) {
      if (statusBadge) {
        statusBadge.className = "badge bg-success";
        statusBadge.textContent = "On";
      }
      showSuccess(`Stream ${streamNumber} started`);
    } else {
      throw new Error(`Failed to start stream: ${response.status}`);
    }
  } catch (error) {
    const statusBadge = document.getElementById(`status-${streamId}`);
    if (statusBadge) {
      statusBadge.className = "badge bg-danger";
      statusBadge.textContent = "Error";
    }
    showError(`Failed to start ${streamId}: ${error.message}`);
  }
}

async function stopStream(streamId, verticalType) {
  try {
    const statusBadge = document.getElementById(`status-${streamId}`);
    if (statusBadge) {
      statusBadge.className = "badge bg-warning";
      statusBadge.textContent = "Stopping...";
    }

    const streamNumber = streamId.replace("stream", "");
    // Use current host and configured RTSP port
    const cfgResp = await fetch(`/api/verticals/${verticalType}`);
    const cfgData = await cfgResp.json();
    const host = window.location.hostname || "127.0.0.1";
    const port = cfgData.config?.base_rtsp_port || 8554;
    const streamUrl = `rtsp://${host}:${port}/stream${streamNumber}`;

    const response = await fetch(
      `/api/rtsp/streams/stop?url=${encodeURIComponent(streamUrl)}`,
      { method: "POST" }
    );

    if (response.ok) {
      if (statusBadge) {
        statusBadge.className = "badge bg-secondary";
        statusBadge.textContent = "Off";
      }
      showSuccess(`Stream ${streamNumber} stopped`);
    } else {
      throw new Error(`Failed to stop stream: ${response.status}`);
    }
  } catch (error) {
    const statusBadge = document.getElementById(`status-${streamId}`);
    if (statusBadge) {
      statusBadge.className = "badge bg-danger";
      statusBadge.textContent = "Error";
    }
    showError(`Failed to stop ${streamId}: ${error.message}`);
  }
}
