// Verticals Management JavaScript

let currentVerticals = [];
let currentVerticalDetails = null;

document.addEventListener("DOMContentLoaded", function () {
  loadVerticals();
});

async function loadVerticals() {
  try {
    const response = await fetch("/api/verticals/");
    const data = await response.json();
    currentVerticals = data.verticals || [];
    displayVerticals();
  } catch (error) {
    console.error("Error loading verticals:", error);
    showError("Failed to load verticals");
  }
}

function displayVerticals() {
  const container = document.getElementById("verticals-container");

  if (currentVerticals.length === 0) {
    container.innerHTML = `
            <div class="text-center p-4">
                <i class="bi bi-building text-muted" style="font-size: 3rem;"></i>
                <h5 class="mt-3 text-muted">No Verticals Configured</h5>
                <p class="text-muted">Create your first vertical to get started</p>
                <button class="btn btn-primary" onclick="showCreateVerticalModal()">
                    <i class="bi bi-plus-circle"></i> Create New Vertical
                </button>
            </div>
        `;
    return;
  }

  const verticalCards = currentVerticals
    .map((vertical) => {
      const statusBadge =
        vertical.total_terminals > 0
          ? `<span class="badge bg-success">${vertical.total_terminals} terminals</span>`
          : `<span class="badge bg-warning">No terminals</span>`;

      const supportFeatures = [];
      if (vertical.supports_returns) supportFeatures.push("Returns");
      if (vertical.supports_exchanges) supportFeatures.push("Exchanges");
      if (vertical.supports_employee_discount)
        supportFeatures.push("Employee Discount");

      return `
            <div class="col-md-6 col-lg-4 mb-3">
                <div class="card h-100 vertical-card" data-vertical="${
                  vertical.vertical_type
                }">
                    <div class="card-header d-flex justify-content-between align-items-center">
                        <h6 class="mb-0">
                            <i class="bi bi-${getVerticalIcon(
                              vertical.vertical_type
                            )}"></i>
                            ${vertical.chain_name}
                        </h6>
                        ${statusBadge}
                    </div>
                    <div class="card-body">
                        <p class="card-text">
                            <strong>Type:</strong> ${vertical.vertical_type.toUpperCase()}<br>
                            <strong>Sites:</strong> ${vertical.total_sites}<br>
                            <strong>RTSP Port:</strong> ${
                              vertical.base_rtsp_port
                            }<br>
                            <strong>Avg Transaction:</strong> $${
                              vertical.average_transaction_value
                            }
                        </p>
                        ${
                          supportFeatures.length > 0
                            ? `<p class="text-muted small">Supports: ${supportFeatures.join(
                                ", "
                              )}</p>`
                            : ""
                        }
                    </div>
                    <div class="card-footer">
                        <div class="btn-group w-100" role="group">
                            <button class="btn btn-outline-primary btn-sm" onclick="viewVerticalDetails('${
                              vertical.vertical_type
                            }')">
                                <i class="bi bi-eye"></i> Details
                            </button>
                            <button class="btn btn-outline-secondary btn-sm" onclick="testVertical('${
                              vertical.vertical_type
                            }')">
                                <i class="bi bi-play"></i> Test
                            </button>
                            <button class="btn btn-outline-info btn-sm" onclick="exportVertical('${
                              vertical.vertical_type
                            }')">
                                <i class="bi bi-download"></i> Export
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
    })
    .join("");

  container.innerHTML = `<div class="row">${verticalCards}</div>`;
}

function getVerticalIcon(verticalType) {
  const icons = {
    qsr: "cup-hot",
    retail: "shop",
    "c-store": "shop-window",
    banking: "bank",
    pharmacy: "heart-pulse",
    grocery: "cart3",
    gas: "fuel-pump",
    hotel: "building",
  };
  return icons[verticalType] || "building";
}

async function viewVerticalDetails(verticalType) {
  try {
    const [detailsResponse, terminalsResponse, catalogResponse] =
      await Promise.all([
        fetch(`/api/verticals/${verticalType}`),
        fetch(`/api/verticals/${verticalType}/terminals`),
        fetch(`/api/verticals/${verticalType}/catalog`),
      ]);

    if (!detailsResponse.ok) throw new Error("Failed to load vertical details");

    const details = await detailsResponse.json();
    const terminals = terminalsResponse.ok
      ? await terminalsResponse.json()
      : { terminals: [] };
    const catalog = catalogResponse.ok
      ? await catalogResponse.json()
      : { items: [] };

    currentVerticalDetails = { details, terminals, catalog };
    displayVerticalDetails(verticalType);
  } catch (error) {
    console.error("Error loading vertical details:", error);
    showError("Failed to load vertical details");
  }
}

function displayVerticalDetails(verticalType) {
  const { details, terminals, catalog } = currentVerticalDetails;

  document.getElementById("vertical-details-title").textContent = `${
    details.config.chain_name
  } (${verticalType.toUpperCase()})`;

  // Configuration section
  const configContent = `
        <div class="table-responsive">
            <table class="table table-sm">
                <tr><td><strong>Chain Name:</strong></td><td>${
                  details.config.chain_name
                }</td></tr>
                <tr><td><strong>Vertical Type:</strong></td><td>${
                  details.config.vertical_type
                }</td></tr>
                <tr><td><strong>Base RTSP Port:</strong></td><td>${
                  details.config.base_rtsp_port
                }</td></tr>
                <tr><td><strong>Total Sites:</strong></td><td>${
                  details.config.sites.length
                }</td></tr>
                <tr><td><strong>Average Transaction:</strong></td><td>$${
                  details.config.average_transaction_value
                }</td></tr>
                <tr><td><strong>Employee Discount:</strong></td><td>${
                  details.config.employee_discount_percent
                }%</td></tr>
            </table>
        </div>
        <div class="mt-2">
            <h6>Peak Hours:</h6>
            <div class="d-flex flex-wrap gap-2">
                ${details.config.peak_hours
                  .map(
                    ([start, end]) =>
                      `<span class="badge bg-info">${start}:00 - ${end}:00</span>`
                  )
                  .join("")}
            </div>
        </div>
    `;
  document.getElementById("vertical-config-content").innerHTML = configContent;

  // Terminals section
  const terminalsContent = `
        <div class="mb-2">
            <span class="badge bg-primary">${
              terminals.terminals.length
            } Total Terminals</span>
        </div>
        <div class="table-responsive" style="max-height: 300px; overflow-y: auto;">
            <table class="table table-sm table-striped">
                <thead class="table-dark">
                    <tr>
                        <th>Terminal ID</th>
                        <th>Site</th>
                        <th>Operator</th>
                        <th>RTSP URL</th>
                    </tr>
                </thead>
                <tbody>
                    ${terminals.terminals
                      .map(
                        (terminal) => `
                        <tr>
                            <td><code>${terminal.terminal_id}</code></td>
                            <td>${terminal.site_id || "N/A"}</td>
                            <td>${terminal.operator_name}</td>
                            <td><small>${terminal.rtsp_url}</small></td>
                        </tr>
                    `
                      )
                      .join("")}
                </tbody>
            </table>
        </div>
        <div class="mt-2">
            <button class="btn btn-outline-secondary btn-sm" onclick="copyRtspUrls('${verticalType}')">
                <i class="bi bi-clipboard"></i> Copy RTSP URLs
            </button>
        </div>
    `;
  document.getElementById("vertical-terminals-content").innerHTML =
    terminalsContent;

  // Catalog section
  const catalogContent = `
        <div class="mb-2">
            <span class="badge bg-success">${
              catalog.items.length
            } Products</span>
            <span class="badge bg-info">${
              catalog.categories?.length || 0
            } Categories</span>
        </div>
        <div class="table-responsive" style="max-height: 300px; overflow-y: auto;">
            <table class="table table-sm table-striped">
                <thead class="table-dark">
                    <tr>
                        <th>SKU</th>
                        <th>Name</th>
                        <th>Price</th>
                        <th>Category</th>
                        <th>Features</th>
                    </tr>
                </thead>
                <tbody>
                    ${catalog.items
                      .map((item) => {
                        const features = [];
                        if (item.returnable) features.push("R");
                        if (item.exchangeable) features.push("E");
                        if (item.age_restricted) features.push("21+");

                        return `
                            <tr>
                                <td><code>${item.sku}</code></td>
                                <td>${item.name}</td>
                                <td>$${item.price}</td>
                                <td><span class="badge bg-secondary">${
                                  item.category
                                }</span></td>
                                <td>${features.join(", ")}</td>
                            </tr>
                        `;
                      })
                      .join("")}
                </tbody>
            </table>
        </div>
    `;
  document.getElementById("vertical-catalog-content").innerHTML =
    catalogContent;

  // Show the details panel
  document.getElementById("vertical-details-row").style.display = "block";
  document
    .getElementById("vertical-details-row")
    .scrollIntoView({ behavior: "smooth" });
}

function hideVerticalDetails() {
  document.getElementById("vertical-details-row").style.display = "none";
  currentVerticalDetails = null;
}

function showCreateVerticalModal() {
  new bootstrap.Modal(document.getElementById("createVerticalModal")).show();
}

function generateTerminalHelper() {
  new bootstrap.Modal(document.getElementById("terminalGeneratorModal")).show();
}

async function generateTerminals() {
  const chainName = document.getElementById("genChainName").value;
  const siteCount = parseInt(document.getElementById("genSiteCount").value);
  const terminalsPerSite = parseInt(
    document.getElementById("genTerminalsPerSite").value
  );

  if (!chainName || !siteCount || !terminalsPerSite) {
    showError("Please fill all fields");
    return;
  }

  try {
    const response = await fetch("/api/verticals/generate_terminals", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        chain_name: chainName,
        site_count: siteCount,
        terminals_per_site: terminalsPerSite,
      }),
    });

    const data = await response.json();
    displayTerminalGeneratorResults(data);
  } catch (error) {
    console.error("Error generating terminals:", error);
    showError("Failed to generate terminals");
  }
}

function displayTerminalGeneratorResults(data) {
  const output = data.terminals
    .map(
      (terminal) => `
        <div class="mb-1">
            <strong>${terminal.terminal_id}</strong> - Site: ${terminal.site_id}, Camera: ${terminal.camera_id}
        </div>
    `
    )
    .join("");

  document.getElementById("terminalGeneratorOutput").innerHTML = output;
  document.getElementById("terminalGeneratorResults").style.display = "block";
}

function copyTerminalList() {
  const output = document.getElementById("terminalGeneratorOutput").innerText;
  navigator.clipboard.writeText(output).then(() => {
    showSuccess("Terminal list copied to clipboard");
  });
}

async function copyRtspUrls(verticalType) {
  try {
    const response = await fetch(`/api/verticals/${verticalType}/rtsp_urls`);
    const data = await response.json();
    const urls = data.rtsp_urls.join("\n");

    await navigator.clipboard.writeText(urls);
    showSuccess("RTSP URLs copied to clipboard");
  } catch (error) {
    console.error("Error copying RTSP URLs:", error);
    showError("Failed to copy RTSP URLs");
  }
}

async function generateSitesPreview() {
  const chainName = document.getElementById("chainName").value;
  const siteCount = parseInt(document.getElementById("siteCount").value);
  const terminalsPerSite = parseInt(
    document.getElementById("terminalsPerSite").value
  );

  if (!chainName || !siteCount || !terminalsPerSite) {
    showError("Please fill chain name and site configuration");
    return;
  }

  try {
    const response = await fetch("/api/verticals/generate_terminals", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        chain_name: chainName,
        site_count: siteCount,
        terminals_per_site: terminalsPerSite,
      }),
    });

    const data = await response.json();

    // Group terminals by site
    const siteGroups = {};
    data.terminals.forEach((terminal) => {
      if (!siteGroups[terminal.site_id]) {
        siteGroups[terminal.site_id] = [];
      }
      siteGroups[terminal.site_id].push(terminal);
    });

    const preview = Object.entries(siteGroups)
      .map(
        ([siteId, terminals]) => `
            <div class="mb-2">
                <strong>Site ${siteId}:</strong>
                <div class="ms-3">
                    ${terminals
                      .map(
                        (t) =>
                          `<div><code>${t.terminal_id}</code> (${t.camera_id})</div>`
                      )
                      .join("")}
                </div>
            </div>
        `
      )
      .join("");

    document.getElementById("sitesPreviewContent").innerHTML = preview;
    document.getElementById("sitesPreview").style.display = "block";
  } catch (error) {
    console.error("Error generating preview:", error);
    showError("Failed to generate preview");
  }
}

async function createVertical() {
  const formData = {
    vertical_type: document.getElementById("verticalType").value,
    chain_name: document.getElementById("chainName").value,
    base_rtsp_port: parseInt(document.getElementById("baseRtspPort").value),
    average_transaction_value: parseFloat(
      document.getElementById("avgTransactionValue").value
    ),
    supports_returns: document.getElementById("supportsReturns").checked,
    supports_exchanges: document.getElementById("supportsExchanges").checked,
    supports_employee_discount: document.getElementById(
      "supportsEmployeeDiscount"
    ).checked,
    employee_discount_percent: 15.0,
    sites: [],
    transaction_patterns: {},
    payment_methods: ["cash", "credit_card", "debit_card"],
    item_categories: [],
    peak_hours: [
      [11, 13],
      [17, 19],
    ],
    customer_flow_multiplier: 1.0,
    supports_loyalty: true,
  };

  // Add generated sites if preview was used
  const siteCount = parseInt(document.getElementById("siteCount").value);
  const terminalsPerSite = parseInt(
    document.getElementById("terminalsPerSite").value
  );

  if (siteCount && terminalsPerSite) {
    try {
      const terminalResponse = await fetch(
        "/api/verticals/generate_terminals",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            chain_name: formData.chain_name,
            site_count: siteCount,
            terminals_per_site: terminalsPerSite,
          }),
        }
      );
      const terminalData = await terminalResponse.json();

      // Group terminals by site and create site configurations
      const siteGroups = {};
      terminalData.terminals.forEach((terminal) => {
        if (!siteGroups[terminal.site_id]) {
          siteGroups[terminal.site_id] = {
            site_id: terminal.site_id,
            site_name: `${formData.chain_name} - Site ${terminal.site_id}`,
            terminals: [],
            timezone: "America/New_York",
          };
        }

        const terminalConfig = {
          terminal_id: terminal.terminal_id,
          terminal_name: terminal.terminal_name,
          camera_id: terminal.camera_id,
          rtsp_url: `rtsp://127.0.0.1:${formData.base_rtsp_port}/${formData.vertical_type}/${terminal.camera_id}`,
          rtsp_port: formData.base_rtsp_port,
          operator_id: terminal.operator_id,
          operator_name: terminal.operator_name,
        };

        siteGroups[terminal.site_id].terminals.push(terminalConfig);
      });

      formData.sites = Object.values(siteGroups);
    } catch (error) {
      console.error("Error generating sites:", error);
    }
  }

  try {
    const response = await fetch("/api/verticals/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(formData),
    });

    if (response.ok) {
      showSuccess("Vertical created successfully");
      bootstrap.Modal.getInstance(
        document.getElementById("createVerticalModal")
      ).hide();
      loadVerticals();
    } else {
      throw new Error("Failed to create vertical");
    }
  } catch (error) {
    console.error("Error creating vertical:", error);
    showError("Failed to create vertical");
  }
}

async function testVertical(verticalType) {
  // This would integrate with your existing test functionality
  showInfo(
    `Testing ${verticalType} - This would start test transactions and streams`
  );
}

async function exportVertical(verticalType) {
  try {
    const response = await fetch(`/api/verticals/${verticalType}`);
    const data = await response.json();

    const blob = new Blob([JSON.stringify(data, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${verticalType}_config.json`;
    a.click();
    URL.revokeObjectURL(url);

    showSuccess(`Exported ${verticalType} configuration`);
  } catch (error) {
    console.error("Error exporting vertical:", error);
    showError("Failed to export vertical");
  }
}

function refreshVerticals() {
  loadVerticals();
  showInfo("Refreshing verticals...");
}

// Utility functions
function showSuccess(message) {
  // You can implement toast notifications here
  console.log("SUCCESS:", message);
  alert(message); // Temporary - replace with proper toast
}

function showError(message) {
  console.error("ERROR:", message);
  alert("Error: " + message); // Temporary - replace with proper toast
}

function showInfo(message) {
  console.log("INFO:", message);
  alert(message); // Temporary - replace with proper toast
}
