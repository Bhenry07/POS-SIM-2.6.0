// Recorder Configuration Generator

let cameraCount = 0;
let dataPortCount = 0;

// Toggle Collapsible Section
function toggleSection(button) {
  const section = button.closest(".collapsible-section");
  section.classList.toggle("collapsed");
}

// Add Camera
function addCamera() {
  cameraCount++;
  const container = document.getElementById("camerasContainer");

  // Remove empty state if it exists
  if (container.querySelector(".empty-state")) {
    container.innerHTML = "";
  }

  const card = document.createElement("div");
  card.className = "item-card";
  card.dataset.cameraId = cameraCount;
  card.innerHTML = `
    <div class="item-header">
      <div class="item-title">Camera ${cameraCount}</div>
      <button class="btn-remove" onclick="removeCamera(${cameraCount})">
        <i class="bi bi-x-lg"></i>
      </button>
    </div>
    <div class="form-row cols-3">
      <div class="form-field">
        <label>Name</label>
        <input type="text" name="camera-name-${cameraCount}" placeholder="Camera ${cameraCount}">
      </div>
      <div class="form-field">
        <label>IP Address</label>
        <input type="text" name="camera-ip-${cameraCount}" placeholder="192.168.1.100">
      </div>
      <div class="form-field">
        <label>Port</label>
        <input type="number" name="camera-port-${cameraCount}" placeholder="554">
      </div>
    </div>
    <div class="form-row cols-3">
      <div class="form-field">
        <label>Username</label>
        <input type="text" name="camera-username-${cameraCount}" placeholder="admin">
      </div>
      <div class="form-field">
        <label>Password</label>
        <input type="password" name="camera-password-${cameraCount}" placeholder="password">
      </div>
      <div class="form-field">
        <label>RTSP Path</label>
        <input type="text" name="camera-rtsppath-${cameraCount}" placeholder="/stream1">
      </div>
    </div>
    <div class="form-row cols-4">
      <div class="form-field">
        <label>Protocol</label>
        <select name="camera-protocol-${cameraCount}">
          <option value="rtsp">RTSP</option>
          <option value="http">HTTP</option>
          <option value="onvif">ONVIF</option>
        </select>
      </div>
      <div class="form-field">
        <label>Codec</label>
        <select name="camera-codec-${cameraCount}">
          <option value="h264">H.264</option>
          <option value="h265">H.265</option>
          <option value="mjpeg">MJPEG</option>
        </select>
      </div>
      <div class="form-field">
        <label>Resolution</label>
        <input type="text" name="camera-resolution-${cameraCount}" placeholder="1920x1080">
      </div>
      <div class="form-field">
        <label style="opacity: 0;">Enabled</label>
        <div style="display: flex; align-items: center; gap: 0.5rem;">
          <input type="checkbox" name="camera-enabled-${cameraCount}" checked>
          <label style="margin: 0; font-size: 0.75rem;">Enabled</label>
        </div>
      </div>
    </div>
  `;

  container.appendChild(card);
  showToast("Camera added successfully");
}

// Remove Camera
function removeCamera(id) {
  const card = document.querySelector(`[data-camera-id="${id}"]`);
  if (card) {
    card.remove();

    // Show empty state if no cameras left
    const container = document.getElementById("camerasContainer");
    if (container.children.length === 0) {
      container.innerHTML = `
        <div class="empty-state">
          <i class="bi bi-camera-video"></i>
          <p>No cameras configured</p>
        </div>
      `;
    }

    showToast("Camera removed");
  }
}

// Add Data Port
function addDataPort() {
  dataPortCount++;
  const container = document.getElementById("dataportsContainer");

  // Remove empty state if it exists
  if (container.querySelector(".empty-state")) {
    container.innerHTML = "";
  }

  const card = document.createElement("div");
  card.className = "item-card";
  card.dataset.dataportId = dataPortCount;
  card.innerHTML = `
    <div class="item-header">
      <div class="item-title">Data Port ${dataPortCount}</div>
      <button class="btn-remove" onclick="removeDataPort(${dataPortCount})">
        <i class="bi bi-x-lg"></i>
      </button>
    </div>
    <div class="form-row cols-3">
      <div class="form-field">
        <label>Name</label>
        <input type="text" name="dataport-name-${dataPortCount}" placeholder="POS Port ${dataPortCount}">
      </div>
      <div class="form-field">
        <label>TCP Port</label>
        <input type="number" name="dataport-tcpport-${dataPortCount}" placeholder="8000">
      </div>
      <div class="form-field">
        <label>Brand</label>
        <input type="text" name="dataport-brand-${dataPortCount}" placeholder="Generic">
      </div>
    </div>
    <div class="form-row cols-3">
      <div class="form-field">
        <label>Model</label>
        <input type="text" name="dataport-model-${dataPortCount}" placeholder="POS">
      </div>
      <div class="form-field">
        <label>Protocol</label>
        <select name="dataport-protocol-${dataPortCount}">
          <option value="tcp">TCP</option>
          <option value="udp">UDP</option>
          <option value="serial">Serial</option>
        </select>
      </div>
      <div class="form-field">
        <label style="opacity: 0;">Enabled</label>
        <div style="display: flex; align-items: center; gap: 0.5rem;">
          <input type="checkbox" name="dataport-enabled-${dataPortCount}" checked>
          <label style="margin: 0; font-size: 0.75rem;">Enabled</label>
        </div>
      </div>
    </div>
  `;

  container.appendChild(card);
  showToast("Data port added successfully");
}

// Remove Data Port
function removeDataPort(id) {
  const card = document.querySelector(`[data-dataport-id="${id}"]`);
  if (card) {
    card.remove();

    // Show empty state if no data ports left
    const container = document.getElementById("dataportsContainer");
    if (container.children.length === 0) {
      container.innerHTML = `
        <div class="empty-state">
          <i class="bi bi-hdd-network"></i>
          <p>No data ports configured</p>
        </div>
      `;
    }

    showToast("Data port removed");
  }
}

// Import from App
async function importFromApp() {
  try {
    const response = await fetch("/api/recorder-config/import-cameras");
    if (!response.ok) throw new Error("Failed to import cameras");

    const data = await response.json();
    console.log("Imported data:", data);
    console.log("Number of cameras:", data.cameras?.length || 0);

    // Clear existing cameras
    document.getElementById("camerasContainer").innerHTML = "";
    cameraCount = 0;

    // Set global IP if available (from first camera)
    if (data.cameras && data.cameras.length > 0 && data.cameras[0].ip) {
      document.getElementById("globalCameraIp").value = data.cameras[0].ip;
      console.log("Set global IP to:", data.cameras[0].ip);
    }

    // Add imported cameras
    if (data.cameras && data.cameras.length > 0) {
      console.log("Adding cameras to container...");
      data.cameras.forEach((camera) => {
        cameraCount++;
        const container = document.getElementById("camerasContainer");

        const card = document.createElement("div");
        card.className = "item-card";
        card.dataset.cameraId = cameraCount;
        card.innerHTML = `
          <div class="item-header">
            <div class="item-title">${
              camera.name || `Camera ${cameraCount}`
            }</div>
            <button class="btn-remove" onclick="removeCamera(${cameraCount})">
              <i class="bi bi-x-lg"></i>
            </button>
          </div>
          <div class="form-row cols-3">
            <div class="form-field">
              <label>Name</label>
              <input type="text" name="camera-name-${cameraCount}" value="${
          camera.name || ""
        }">
            </div>
            <div class="form-field">
              <label>IP Address</label>
              <input type="text" name="camera-ip-${cameraCount}" value="${
          camera.ip || ""
        }">
            </div>
            <div class="form-field">
              <label>Port</label>
              <input type="number" name="camera-port-${cameraCount}" value="${
          camera.port || "554"
        }">
            </div>
          </div>
          <div class="form-row cols-3">
            <div class="form-field">
              <label>Username</label>
              <input type="text" name="camera-username-${cameraCount}" value="${
          camera.username || ""
        }">
            </div>
            <div class="form-field">
              <label>Password</label>
              <input type="password" name="camera-password-${cameraCount}" value="${
          camera.password || ""
        }">
            </div>
            <div class="form-field">
              <label>RTSP Path</label>
              <input type="text" name="camera-rtsppath-${cameraCount}" value="${
          camera.rtsp_path || ""
        }">
            </div>
          </div>
          <div class="form-row cols-4">
            <div class="form-field">
              <label>Protocol</label>
              <select name="camera-protocol-${cameraCount}">
                <option value="rtsp" selected>RTSP</option>
                <option value="http">HTTP</option>
                <option value="onvif">ONVIF</option>
              </select>
            </div>
            <div class="form-field">
              <label>Codec</label>
              <select name="camera-codec-${cameraCount}">
                <option value="h264" selected>H.264</option>
                <option value="h265">H.265</option>
                <option value="mjpeg">MJPEG</option>
              </select>
            </div>
            <div class="form-field">
              <label>Resolution</label>
              <input type="text" name="camera-resolution-${cameraCount}" value="1920x1080">
            </div>
            <div class="form-field">
              <label style="opacity: 0;">Enabled</label>
              <div style="display: flex; align-items: center; gap: 0.5rem;">
                <input type="checkbox" name="camera-enabled-${cameraCount}" checked>
                <label style="margin: 0; font-size: 0.75rem;">Enabled</label>
              </div>
            </div>
          </div>
        `;

        container.appendChild(card);
      });
    }

    // Clear existing data ports
    document.getElementById("dataportsContainer").innerHTML = "";
    dataPortCount = 0;

    // Add imported data ports
    if (data.dataports && data.dataports.length > 0) {
      data.dataports.forEach((port) => {
        dataPortCount++;
        const container = document.getElementById("dataportsContainer");

        const card = document.createElement("div");
        card.className = "item-card";
        card.dataset.dataportId = dataPortCount;
        card.innerHTML = `
          <div class="item-header">
            <div class="item-title">${
              port.name || `Data Port ${dataPortCount}`
            }</div>
            <button class="btn-remove" onclick="removeDataPort(${dataPortCount})">
              <i class="bi bi-x-lg"></i>
            </button>
          </div>
          <div class="form-row cols-3">
            <div class="form-field">
              <label>Name</label>
              <input type="text" name="dataport-name-${dataPortCount}" value="${
          port.name || ""
        }">
            </div>
            <div class="form-field">
              <label>TCP Port</label>
              <input type="number" name="dataport-tcpport-${dataPortCount}" value="${
          port.tcp_port || ""
        }">
            </div>
            <div class="form-field">
              <label>Brand</label>
              <input type="text" name="dataport-brand-${dataPortCount}" value="${
          port.brand || ""
        }">
            </div>
          </div>
          <div class="form-row cols-3">
            <div class="form-field">
              <label>Model</label>
              <input type="text" name="dataport-model-${dataPortCount}" value="${
          port.model || ""
        }">
            </div>
            <div class="form-field">
              <label>Protocol</label>
              <select name="dataport-protocol-${dataPortCount}">
                <option value="tcp" selected>TCP</option>
                <option value="udp">UDP</option>
                <option value="serial">Serial</option>
              </select>
            </div>
            <div class="form-field">
              <label style="opacity: 0;">Enabled</label>
              <div style="display: flex; align-items: center; gap: 0.5rem;">
                <input type="checkbox" name="dataport-enabled-${dataPortCount}" checked>
                <label style="margin: 0; font-size: 0.75rem;">Enabled</label>
              </div>
            </div>
          </div>
        `;

        container.appendChild(card);
      });
    }

    showToast(
      `Imported ${data.cameras?.length || 0} cameras and ${
        data.dataports?.length || 0
      } data ports`
    );
  } catch (error) {
    console.error("Import error:", error);
    showToast("Failed to import from app", true);
  }
}

// Update all camera IPs
function updateAllCameraIPs(newIP) {
  const container = document.getElementById("camerasContainer");
  const cameraCards = container.querySelectorAll(".item-card");

  cameraCards.forEach((card) => {
    const cameraId = card.dataset.cameraId;
    const ipInput = card.querySelector(`input[name="camera-ip-${cameraId}"]`);
    if (ipInput) {
      ipInput.value = newIP;
    }
  });
}

// Clear global IP
function clearGlobalIP() {
  document.getElementById("globalCameraIp").value = "";
}

// Handle File Upload
async function handleFileUpload(event) {
  const file = event.target.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append("file", file);

  try {
    const response = await fetch("/api/recorder-config/parse-xml", {
      method: "POST",
      body: formData,
    });

    if (!response.ok) throw new Error("Failed to parse XML");

    const data = await response.json();

    // Show XML loaded status
    const statusElement = document.getElementById("xmlLoadedStatus");
    if (statusElement) {
      statusElement.style.display = "flex";
    }

    // Populate cameras
    if (data.cameras && data.cameras.length > 0) {
      document.getElementById("camerasContainer").innerHTML = "";
      cameraCount = 0;

      data.cameras.forEach((camera) => {
        cameraCount++;
        const container = document.getElementById("camerasContainer");

        const card = document.createElement("div");
        card.className = "item-card";
        card.dataset.cameraId = cameraCount;
        card.innerHTML = `
          <div class="item-header">
            <div class="item-title">${
              camera.name || `Camera ${cameraCount}`
            }</div>
            <button class="btn-remove" onclick="removeCamera(${cameraCount})">
              <i class="bi bi-x-lg"></i>
            </button>
          </div>
          <div class="form-row cols-3">
            <div class="form-field">
              <label>Name</label>
              <input type="text" name="camera-name-${cameraCount}" value="${
          camera.name || ""
        }">
            </div>
            <div class="form-field">
              <label>IP Address</label>
              <input type="text" name="camera-ip-${cameraCount}" value="${
          camera.ip || ""
        }">
            </div>
            <div class="form-field">
              <label>Port</label>
              <input type="number" name="camera-port-${cameraCount}" value="${
          camera.port || "554"
        }">
            </div>
          </div>
          <div class="form-row cols-3">
            <div class="form-field">
              <label>Username</label>
              <input type="text" name="camera-username-${cameraCount}" value="${
          camera.username || ""
        }">
            </div>
            <div class="form-field">
              <label>Password</label>
              <input type="password" name="camera-password-${cameraCount}" value="${
          camera.password || ""
        }">
            </div>
            <div class="form-field">
              <label>RTSP Path</label>
              <input type="text" name="camera-rtsppath-${cameraCount}" value="${
          camera.rtsp_path || ""
        }">
            </div>
          </div>
          <div class="form-row cols-4">
            <div class="form-field">
              <label>Protocol</label>
              <select name="camera-protocol-${cameraCount}">
                <option value="rtsp" selected>RTSP</option>
                <option value="http">HTTP</option>
                <option value="onvif">ONVIF</option>
              </select>
            </div>
            <div class="form-field">
              <label>Codec</label>
              <select name="camera-codec-${cameraCount}">
                <option value="h264" selected>H.264</option>
                <option value="h265">H.265</option>
                <option value="mjpeg">MJPEG</option>
              </select>
            </div>
            <div class="form-field">
              <label>Resolution</label>
              <input type="text" name="camera-resolution-${cameraCount}" value="${
          camera.resolution || "1920x1080"
        }">
            </div>
            <div class="form-field">
              <label style="opacity: 0;">Enabled</label>
              <div style="display: flex; align-items: center; gap: 0.5rem;">
                <input type="checkbox" name="camera-enabled-${cameraCount}" ${
          camera.enabled ? "checked" : ""
        }>
                <label style="margin: 0; font-size: 0.75rem;">Enabled</label>
              </div>
            </div>
          </div>
        `;

        container.appendChild(card);
      });
    }

    // Populate data ports
    if (data.dataports && data.dataports.length > 0) {
      document.getElementById("dataportsContainer").innerHTML = "";
      dataPortCount = 0;

      data.dataports.forEach((port) => {
        dataPortCount++;
        const container = document.getElementById("dataportsContainer");

        const card = document.createElement("div");
        card.className = "item-card";
        card.dataset.dataportId = dataPortCount;
        card.innerHTML = `
          <div class="item-header">
            <div class="item-title">${
              port.name || `Data Port ${dataPortCount}`
            }</div>
            <button class="btn-remove" onclick="removeDataPort(${dataPortCount})">
              <i class="bi bi-x-lg"></i>
            </button>
          </div>
          <div class="form-row cols-3">
            <div class="form-field">
              <label>Name</label>
              <input type="text" name="dataport-name-${dataPortCount}" value="${
          port.name || ""
        }">
            </div>
            <div class="form-field">
              <label>TCP Port</label>
              <input type="number" name="dataport-tcpport-${dataPortCount}" value="${
          port.tcp_port || ""
        }">
            </div>
            <div class="form-field">
              <label>Brand</label>
              <input type="text" name="dataport-brand-${dataPortCount}" value="${
          port.brand || "Generic"
        }">
            </div>
          </div>
          <div class="form-row cols-3">
            <div class="form-field">
              <label>Model</label>
              <input type="text" name="dataport-model-${dataPortCount}" value="${
          port.model || "POS"
        }">
            </div>
            <div class="form-field">
              <label>Protocol</label>
              <select name="dataport-protocol-${dataPortCount}">
                <option value="tcp" selected>TCP</option>
                <option value="udp">UDP</option>
                <option value="serial">Serial</option>
              </select>
            </div>
            <div class="form-field">
              <label style="opacity: 0;">Enabled</label>
              <div style="display: flex; align-items: center; gap: 0.5rem;">
                <input type="checkbox" name="dataport-enabled-${dataPortCount}" ${
          port.enabled ? "checked" : ""
        }>
                <label style="margin: 0; font-size: 0.75rem;">Enabled</label>
              </div>
            </div>
          </div>
        `;

        container.appendChild(card);
      });
    }

    // Populate system config
    if (data.system) {
      if (data.system.serial)
        document.getElementById("system-serial").value = data.system.serial;
      if (data.system.name)
        document.getElementById("system-name").value = data.system.name;
      if (data.system.release)
        document.getElementById("system-release").value = data.system.release;
      if (data.system.execmode)
        document.getElementById("system-execmode").value = data.system.execmode;
      if (data.system.maxusers)
        document.getElementById("system-maxusers").value = data.system.maxusers;
      if (data.system.maxdefinedusers)
        document.getElementById("system-maxdefinedusers").value =
          data.system.maxdefinedusers;
      if (data.system.motionsamplestime)
        document.getElementById("system-motionsamplestime").value =
          data.system.motionsamplestime;
      if (data.system.passwdminchar)
        document.getElementById("system-passwdminchar").value =
          data.system.passwdminchar;
      if (data.system.timejumpthreshold)
        document.getElementById("system-timejumpthreshold").value =
          data.system.timejumpthreshold;
      document.getElementById("system-enabledeepath2").checked =
        data.system.enabledeepath2 || false;
      document.getElementById("system-disablelocalusers").checked =
        data.system.disablelocalusers || false;
      document.getElementById("system-enablehwcriticalalerts").checked =
        data.system.enablehwcriticalalerts || false;
      document.getElementById("system-enabletimejumpthreshold").checked =
        data.system.enabletimejumpthreshold || false;
    }

    // Populate network config
    if (data.network) {
      if (data.network.videoport)
        document.getElementById("network-videoport").value =
          data.network.videoport;
      if (data.network.publicaddress)
        document.getElementById("network-publicaddress").value =
          data.network.publicaddress;
      if (data.network.publicport)
        document.getElementById("network-publicport").value =
          data.network.publicport;
      if (data.network.smtpserver)
        document.getElementById("network-smtpserver").value =
          data.network.smtpserver;
      if (data.network.smtpaddress)
        document.getElementById("network-smtpaddress").value =
          data.network.smtpaddress;
      if (data.network.emailuserid)
        document.getElementById("network-emailuserid").value =
          data.network.emailuserid;
      if (data.network.emailsecurity)
        document.getElementById("network-emailsecurity").value =
          data.network.emailsecurity;
      document.getElementById("network-usedns").checked =
        data.network.usedns || false;
      document.getElementById("network-useencryptedsockets").checked =
        data.network.useencryptedsockets || false;
      document.getElementById("network-rtspenable").checked =
        data.network.rtspenable || false;
    }

    // Populate time settings
    if (data.time) {
      if (data.time.timezone)
        document.getElementById("time-timezone").value = data.time.timezone;
      if (data.time.syncmethod)
        document.getElementById("time-syncmethod").value = data.time.syncmethod;
      if (data.time.ntpaddress)
        document.getElementById("time-ntpaddress").value = data.time.ntpaddress;
      if (data.time.shutdowndelay)
        document.getElementById("time-shutdowndelay").value =
          data.time.shutdowndelay;
      document.getElementById("time-syncenabled").checked =
        data.time.syncenabled || false;
      document.getElementById("time-ntpenabled").checked =
        data.time.ntpenabled || false;
    }

    // Populate storage config
    if (data.storage) {
      if (data.storage.sleepmodepercentage)
        document.getElementById("storage-sleepmodepercentage").value =
          data.storage.sleepmodepercentage;
      document.getElementById("storage-autodisks").checked =
        data.storage.autodisks || false;
      document.getElementById("storage-enablesleepmode").checked =
        data.storage.enablesleepmode || false;
    }

    // Populate regional settings
    if (data.regional) {
      document.getElementById("regional-autorecording").checked =
        data.regional.autorecording || false;
      document.getElementById("regional-seproban").checked =
        data.regional.seproban || false;
      document.getElementById("regional-sira").checked =
        data.regional.sira || false;
    }

    // Populate statistics
    if (data.statistics) {
      if (data.statistics.retentiondays)
        document.getElementById("stats-retentiondays").value =
          data.statistics.retentiondays;
      if (data.statistics.samplingsec)
        document.getElementById("stats-samplingsec").value =
          data.statistics.samplingsec;
    }

    showToast("XML file loaded successfully");
  } catch (error) {
    console.error("Upload error:", error);
    showToast("Failed to load XML file", true);
  }
}

// Save Changes - updates the in-memory XML without downloading
async function saveChanges() {
  // Collect camera data
  const cameras = [];
  document.querySelectorAll("[data-camera-id]").forEach((card) => {
    const id = card.dataset.cameraId;
    cameras.push({
      name: document.querySelector(`[name="camera-name-${id}"]`)?.value || "",
      ip: document.querySelector(`[name="camera-ip-${id}"]`)?.value || "",
      port:
        document.querySelector(`[name="camera-port-${id}"]`)?.value || "554",
      username:
        document.querySelector(`[name="camera-username-${id}"]`)?.value || "",
      password:
        document.querySelector(`[name="camera-password-${id}"]`)?.value || "",
      rtsp_path:
        document.querySelector(`[name="camera-rtsppath-${id}"]`)?.value || "",
    });
  });

  // Collect data ports
  const dataports = [];
  document.querySelectorAll("[data-dataport-id]").forEach((card) => {
    const id = card.dataset.dataportId;
    dataports.push({
      port: document.querySelector(`[name="dataport-port-${id}"]`)?.value || "",
      type: document.querySelector(`[name="dataport-type-${id}"]`)?.value || "",
      enabled:
        document.querySelector(`[name="dataport-enabled-${id}"]`)?.checked ||
        false,
    });
  });

  // Collect system config
  const system = {
    name: document.getElementById("system-name")?.value || "",
    release: document.getElementById("system-release")?.value || "",
    execmode: document.getElementById("system-execmode")?.value || "record",
    timezone: document.getElementById("system-timezone")?.value || "",
    maxusers: document.getElementById("system-maxusers")?.value || "",
  };

  try {
    const response = await fetch("/api/recorder-config/save", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        cameras,
        dataports,
        system,
      }),
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("Save failed:", errorText);

      if (errorText.includes("No XML file uploaded")) {
        showToast(
          "Please upload an XML file first using 'Load XML' button",
          true
        );
        return;
      }

      throw new Error(errorText);
    }

    showToast("Changes saved successfully!");
  } catch (error) {
    console.error("Save error:", error);
    showToast("Failed to save changes", true);
  }
}

// Generate Config
async function generateConfig() {
  // Collect camera data
  const cameras = [];
  document.querySelectorAll("[data-camera-id]").forEach((card) => {
    const id = card.dataset.cameraId;
    cameras.push({
      name: document.querySelector(`[name="camera-name-${id}"]`)?.value || "",
      ip: document.querySelector(`[name="camera-ip-${id}"]`)?.value || "",
      port:
        document.querySelector(`[name="camera-port-${id}"]`)?.value || "554",
      username:
        document.querySelector(`[name="camera-username-${id}"]`)?.value || "",
      password:
        document.querySelector(`[name="camera-password-${id}"]`)?.value || "",
      rtsp_path:
        document.querySelector(`[name="camera-rtsppath-${id}"]`)?.value || "",
      protocol:
        document.querySelector(`[name="camera-protocol-${id}"]`)?.value ||
        "rtsp",
      codec:
        document.querySelector(`[name="camera-codec-${id}"]`)?.value || "h264",
      resolution:
        document.querySelector(`[name="camera-resolution-${id}"]`)?.value ||
        "1920x1080",
      enabled:
        document.querySelector(`[name="camera-enabled-${id}"]`)?.checked ||
        false,
    });
  });

  // Collect data port data
  const dataports = [];
  document.querySelectorAll("[data-dataport-id]").forEach((card) => {
    const id = card.dataset.dataportId;
    dataports.push({
      name: document.querySelector(`[name="dataport-name-${id}"]`)?.value || "",
      tcp_port:
        document.querySelector(`[name="dataport-tcpport-${id}"]`)?.value || "",
      brand:
        document.querySelector(`[name="dataport-brand-${id}"]`)?.value ||
        "Generic",
      model:
        document.querySelector(`[name="dataport-model-${id}"]`)?.value || "POS",
      protocol:
        document.querySelector(`[name="dataport-protocol-${id}"]`)?.value ||
        "tcp",
      enabled:
        document.querySelector(`[name="dataport-enabled-${id}"]`)?.checked ||
        false,
    });
  });

  // Collect system config
  const system = {
    name: document.getElementById("system-name")?.value || "",
    release: document.getElementById("system-release")?.value || "",
    execmode: document.getElementById("system-execmode")?.value || "record",
    timezone: document.getElementById("system-timezone")?.value || "",
    maxusers: document.getElementById("system-maxusers")?.value || "",
  };

  // Debug logging
  console.log("Generating config with:");
  console.log("Cameras:", cameras);
  console.log("Data Ports:", dataports);
  console.log("System:", system);

  try {
    const response = await fetch("/api/recorder-config/generate", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        cameras,
        dataports,
        system,
      }),
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("Generate failed:", errorText);

      // Show specific error for missing XML
      if (errorText.includes("No XML file uploaded")) {
        showToast(
          "Please upload an XML file first using 'Load XML' button",
          true
        );
        return;
      }

      throw new Error("Failed to generate config");
    }

    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "recorder_config.xml";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);

    showToast("Configuration generated successfully");
  } catch (error) {
    console.error("Generate error:", error);
    showToast("Failed to generate configuration", true);
  }
}

// Clear All
function clearAll() {
  if (!confirm("Are you sure you want to clear all configuration data?"))
    return;

  // Clear cameras
  document.getElementById("camerasContainer").innerHTML = `
    <div class="empty-state">
      <i class="bi bi-camera-video"></i>
      <p>No cameras configured</p>
    </div>
  `;
  cameraCount = 0;

  // Clear data ports
  document.getElementById("dataportsContainer").innerHTML = `
    <div class="empty-state">
      <i class="bi bi-hdd-network"></i>
      <p>No data ports configured</p>
    </div>
  `;
  dataPortCount = 0;

  // Clear system config
  document.getElementById("system-name").value = "";
  document.getElementById("system-release").value = "";
  document.getElementById("system-execmode").value = "record";
  document.getElementById("system-timezone").value = "";
  document.getElementById("system-maxusers").value = "";

  showToast("All configuration data cleared");
}

// Show Toast
function showToast(message, isError = false) {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.className = "toast" + (isError ? " error" : "");
  toast.classList.add("show");

  setTimeout(() => {
    toast.classList.remove("show");
  }, 3000);
}
