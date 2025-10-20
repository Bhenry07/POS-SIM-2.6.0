/**
 * Centralized Debug System for POS Simulator
 * Industry Best Practices Implementation
 */

class DebugManager {
  constructor() {
    // Default debug configuration
    this.config = {
      // Component-specific debug flags
      components: {
        ui: false, // UI interactions, rendering, modal operations
        transactions: false, // Transaction processing, calculations, validation
        automation: false, // Automation tasks, scheduling, execution
        network: false, // API calls, fetch requests, responses
        rtsp: false, // RTSP streaming, video operations
        auth: false, // Authentication, sessions, permissions
        performance: false, // Performance metrics, timing, profiling
        errors: true, // Error logging (always useful in debug mode)
      },

      // Global debug settings
      global: {
        enabled: false, // Master debug switch
        level: "info", // log, info, warn, error
        timestamp: true, // Include timestamps in logs
        stackTrace: false, // Include stack traces
        persistLogs: false, // Save logs to localStorage
        maxLogEntries: 1000, // Maximum log entries to keep
        fileLogging: false, // Save debug logs to server files
        auditLogging: false, // Save transaction audit logs to server files
        showConfigPanel: false, // Show config debug panel on vertical editor pages
        showLegacyTab: false, // Show legacy features tab in navigation
      },

      // File logging settings
      fileLogging: {
        enabled: false, // Enable file-based debug logging
        batchSize: 100, // Number of logs to batch before sending
        flushInterval: 30000, // Auto-flush interval (30 seconds)
        maxFileSize: 10485760, // Max file size (10MB)
        retentionDays: 7, // How many days to keep log files
      },
    };

    // Load saved configuration from localStorage
    this.loadConfig();

    // Initialize log storage
    this.logs = [];
    this.logBuffer = []; // Buffer for file logging
    this.flushTimer = null; // Timer for auto-flushing logs

    // Bind methods to preserve context
    this.log = this.log.bind(this);
    this.info = this.info.bind(this);
    this.warn = this.warn.bind(this);
    this.error = this.error.bind(this);

    // Initialize file logging timer if enabled
    this.initFileLogging();
  }

  /**
   * Initialize file logging system
   */
  initFileLogging() {
    if (this.config.fileLogging.enabled) {
      this.startLogFlushTimer();
    }
  }

  /**
   * Start automatic log flushing timer
   */
  startLogFlushTimer() {
    if (this.flushTimer) {
      clearInterval(this.flushTimer);
    }

    this.flushTimer = setInterval(() => {
      this.flushLogsToFile();
    }, this.config.fileLogging.flushInterval);
  }

  /**
   * Stop automatic log flushing timer
   */
  stopLogFlushTimer() {
    if (this.flushTimer) {
      clearInterval(this.flushTimer);
      this.flushTimer = null;
    }
  }

  /**
   * Add log to file buffer and flush if needed
   */
  addToFileBuffer(logEntry) {
    if (!this.config.fileLogging.enabled) return;

    this.logBuffer.push(logEntry);

    // Auto-flush if buffer is full
    if (this.logBuffer.length >= this.config.fileLogging.batchSize) {
      this.flushLogsToFile();
    }
  }

  /**
   * Flush accumulated logs to server file
   */
  async flushLogsToFile() {
    if (this.logBuffer.length === 0) return;

    const logsToSend = [...this.logBuffer];
    this.logBuffer = [];

    try {
      const response = await fetch("/api/debug/logs", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          logs: logsToSend,
          source: "debug-manager",
          timestamp: new Date().toISOString(),
        }),
      });

      if (!response.ok) {
        console.error(
          "Failed to flush debug logs to file:",
          response.statusText
        );
        // Put logs back in buffer to retry later
        this.logBuffer.unshift(...logsToSend);
      }
    } catch (error) {
      console.error("Error flushing debug logs:", error);
      // Put logs back in buffer to retry later
      this.logBuffer.unshift(...logsToSend);
    }
  }

  /**
   * Manual flush of logs (useful for important events)
   */
  forceFlush() {
    this.flushLogsToFile();
  }

  /**
   * Load debug configuration from localStorage
   */
  loadConfig() {
    try {
      const saved = localStorage.getItem("pos_debug_config");
      if (saved) {
        const parsed = JSON.parse(saved);
        this.config = { ...this.config, ...parsed };
      }
    } catch (e) {
      console.warn("Failed to load debug config:", e);
    }
  }

  /**
   * Save debug configuration to localStorage
   */
  saveConfig() {
    try {
      localStorage.setItem("pos_debug_config", JSON.stringify(this.config));
    } catch (e) {
      console.warn("Failed to save debug config:", e);
    }
  }

  /**
   * Check if debugging is enabled for a component
   */
  isEnabled(component) {
    if (!this.config.global.enabled) return false;
    return this.config.components[component] === true;
  }

  /**
   * Generic logging method
   */
  _log(level, component, message, ...args) {
    // Debug the debug system itself
    const enabled = this.isEnabled(component);
    const globalEnabled = this.config.global.enabled;
    const componentEnabled = this.config.components[component];

    // Temporary debug output to console (bypassing our own filtering)
    if (message.includes("Testing") && level === "log") {
      console.warn(
        `[DEBUG-DEBUG] Component: ${component}, Enabled: ${enabled}, Global: ${globalEnabled}, Component Setting: ${componentEnabled}, Level: ${level}`
      );
    }

    // Check if logging is enabled for this component
    if (!this.isEnabled(component) && level !== "error") {
      console.warn(`[DEBUG-DEBUG] FILTERED OUT: ${component} - ${message}`);
      return;
    }

    // Create log entry
    const timestamp = this.config.global.timestamp
      ? `[${new Date().toISOString()}]`
      : "";
    const prefix = `${timestamp}[${level.toUpperCase()}][${component.toUpperCase()}]`;

    // Create structured log entry
    const logEntry = {
      timestamp: new Date().toISOString(),
      level,
      component,
      message,
      args: args.map((arg) => this._serializeArg(arg)),
      userAgent: navigator.userAgent,
      url: window.location.href,
      sessionId: this.getSessionId(),
    };

    // Log to console
    const consoleMethod = console[level] || console.log;
    consoleMethod(`${prefix}`, message, ...args);

    // Store log entry if persistence is enabled
    if (this.config.global.persistLogs) {
      this.logs.push(logEntry);

      // Trim logs if we exceed max entries
      if (this.logs.length > this.config.global.maxLogEntries) {
        this.logs = this.logs.slice(-this.config.global.maxLogEntries);
      }
    }

    // Add to file logging buffer if enabled
    if (this.config.fileLogging.enabled) {
      this.addToFileBuffer(logEntry);
    }

    // Include stack trace if enabled and error level
    if (this.config.global.stackTrace && level === "error") {
      console.trace();
    }
  }

  /**
   * Get or create session ID for log correlation
   */
  getSessionId() {
    if (!this.sessionId) {
      this.sessionId =
        "sess_" + Date.now() + "_" + Math.random().toString(36).substr(2, 9);
    }
    return this.sessionId;
  }

  /**
   * Serialize arguments for storage (handle objects, functions, etc.)
   */
  _serializeArg(arg) {
    try {
      if (typeof arg === "function") return "[Function]";
      if (arg instanceof Error) return arg.toString();
      if (typeof arg === "object") return JSON.stringify(arg, null, 2);
      return String(arg);
    } catch (e) {
      return "[Unserializable]";
    }
  }

  /**
   * Component-specific logging methods
   */
  log(component, message, ...args) {
    this._log("log", component, message, ...args);
  }

  info(component, message, ...args) {
    this._log("info", component, message, ...args);
  }

  warn(component, message, ...args) {
    this._log("warn", component, message, ...args);
  }

  error(component, message, ...args) {
    this._log("error", component, message, ...args);
  }

  /**
   * Performance timing utilities
   */
  time(component, label) {
    if (!this.isEnabled("performance")) return;
    console.time(`[${component.toUpperCase()}] ${label}`);
  }

  timeEnd(component, label) {
    if (!this.isEnabled("performance")) return;
    console.timeEnd(`[${component.toUpperCase()}] ${label}`);
  }

  /**
   * Group logging for complex operations
   */
  group(component, label) {
    if (!this.isEnabled(component)) return;
    console.group(`[${component.toUpperCase()}] ${label}`);
  }

  groupEnd() {
    console.groupEnd();
  }

  /**
   * Toggle debug for specific component
   */
  toggleComponent(component, enabled) {
    if (this.config.components.hasOwnProperty(component)) {
      console.warn(`[DEBUG-DEBUG] Toggling ${component} to ${enabled}`);
      this.config.components[component] = enabled;
      this.saveConfig();
      console.warn(
        `[DEBUG-DEBUG] After toggle, ${component} is now: ${this.config.components[component]}`
      );
      this.info(
        "debug",
        `Debug ${enabled ? "enabled" : "disabled"} for component: ${component}`
      );
    }
  }

  /**
   * Toggle global debug mode
   */
  toggleGlobal(enabled) {
    this.config.global.enabled = enabled;
    this.saveConfig();
    console.log(
      `[DEBUG] Global debug mode ${enabled ? "enabled" : "disabled"}`
    );
  }

  /**
   * Toggle file logging
   */
  async toggleFileLogging(enabled) {
    this.config.fileLogging.enabled = enabled;
    this.saveConfig();

    if (enabled) {
      this.startLogFlushTimer();
      console.log("[DEBUG] File logging enabled");
    } else {
      this.stopLogFlushTimer();
      // Flush any remaining logs before stopping
      await this.flushLogsToFile();
      console.log("[DEBUG] File logging disabled");
    }
  }

  /**
   * Toggle transaction audit logging
   */
  async toggleAuditLogging(enabled) {
    this.config.global.auditLogging = enabled;
    this.saveConfig();

    try {
      await fetch("/api/debug/audit_enabled", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ audit_enabled: enabled }),
      });
      console.log(
        `[DEBUG] Transaction audit logging ${enabled ? "enabled" : "disabled"}`
      );
    } catch (error) {
      console.error("Failed to update audit logging:", error);
    }
  }

  /**
   * Get audit logging status from server
   */
  async getAuditStatus() {
    try {
      const response = await fetch("/api/debug/audit_enabled");
      const data = await response.json();
      return data.audit_enabled;
    } catch (error) {
      console.error("Failed to get audit status:", error);
      return false;
    }
  }

  /**
   * Get current configuration (for UI)
   */
  getConfig() {
    return { ...this.config };
  }

  /**
   * Update configuration (for UI)
   */
  updateConfig(newConfig) {
    this.config = { ...this.config, ...newConfig };
    this.saveConfig();
  }

  /**
   * Export logs (for debugging/support)
   */
  exportLogs() {
    return {
      config: this.config,
      logs: this.logs,
      exportedAt: new Date().toISOString(),
      userAgent: navigator.userAgent,
      url: window.location.href,
    };
  }

  /**
   * Clear stored logs
   */
  clearLogs() {
    this.logs = [];
    if (this.config.global.persistLogs) {
      localStorage.removeItem("pos_debug_logs");
    }
    this.info("debug", "Debug logs cleared");
  }
}

// Create global debug instance
window.debugManager = new DebugManager();

// Convenience methods for quick access
window.debug = {
  ui: (msg, ...args) => debugManager.log("ui", msg, ...args),
  transactions: (msg, ...args) =>
    debugManager.log("transactions", msg, ...args),
  automation: (msg, ...args) => debugManager.log("automation", msg, ...args),
  network: (msg, ...args) => debugManager.log("network", msg, ...args),
  rtsp: (msg, ...args) => debugManager.log("rtsp", msg, ...args),
  auth: (msg, ...args) => debugManager.log("auth", msg, ...args),
  performance: (msg, ...args) => debugManager.log("performance", msg, ...args),
  error: (component, msg, ...args) =>
    debugManager.error(component, msg, ...args),
  time: (component, label) => debugManager.time(component, label),
  timeEnd: (component, label) => debugManager.timeEnd(component, label),
};

console.log(
  "[DEBUG SYSTEM] Debug manager initialized. Use window.debug.* for logging."
);

// === EXISTING DEBUG FUNCTIONALITY === //

async function fetchAuditEnabled() {
  const r = await fetch("/api/debug/audit_enabled");
  const data = await r.json();
  return data.audit_enabled;
}

async function setAuditEnabled(val) {
  await fetch("/api/debug/audit_enabled", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ audit_enabled: val }),
  });
}

function updateAuditToggleUI(enabled) {
  const toggle = document.getElementById("auditEnabledToggle");
  const status = document.getElementById("auditEnabledStatus");
  if (toggle) toggle.checked = !!enabled;
  if (status) status.textContent = enabled ? "ON" : "OFF";
  status.className = enabled ? "fw-bold text-success" : "fw-bold text-danger";
}

document.addEventListener("DOMContentLoaded", async () => {
  // Initialize debug UI
  initDebugUI();

  // Existing audit toggle functionality
  const toggle = document.getElementById("auditEnabledToggle");
  if (toggle) {
    toggle.onchange = async function () {
      await setAuditEnabled(this.checked);
      updateAuditToggleUI(this.checked);
    };
    const enabled = await fetchAuditEnabled();
    updateAuditToggleUI(enabled);
  }
});

/**
 * Initialize Debug UI Controls
 */
function initDebugUI() {
  // Target the specific debug manager container in the grid layout
  const debugContainer = document.getElementById("debugManagerContainer");

  // Fallback to body if container not found (for other pages)
  if (!debugContainer) return;

  // Check if debug UI already exists
  if (document.getElementById("debugManagerUI")) return;

  const debugUI = document.createElement("div");
  debugUI.id = "debugManagerUI";
  debugUI.className = "debug-section-card";
  debugUI.innerHTML = `
      <h3 class="debug-section-title">
        <i class="bi bi-sliders"></i> Debug Configuration
      </h3>
      
      <!-- Global Debug Toggle -->
      <div class="mb-4 p-3" style="background: rgba(102, 126, 234, 0.1); border-left: 4px solid #667eea; border-radius: 12px;">
        <div class="d-flex align-items-center justify-content-between">
          <div>
            <div class="form-check form-switch">
              <input class="form-check-input" type="checkbox" id="globalDebugToggle" style="width: 3em; height: 1.5em;">
              <label class="form-check-label ms-2 fw-bold" for="globalDebugToggle" style="font-size: 1.1rem;">
                Master Debug Mode <span id="globalDebugStatus" class="badge bg-secondary ms-2">OFF</span>
              </label>
            </div>
            <small class="text-muted ms-5">Enable debugging for all system components</small>
          </div>
        </div>
      </div>
      
      <!-- Component Debug Toggles -->
      <div class="row g-4">
        <div class="col-md-6">
          <h5 style="color: #ffffff; font-weight: 600; margin-bottom: 1rem;">
            <i class="bi bi-toggles"></i> Component Flags
          </h5>
          <div id="componentToggles" style="display: flex; flex-direction: column; gap: 0.75rem;">
            <!-- Component toggles will be inserted here -->
          </div>
        </div>
        <div class="col-md-6">
          <h5 style="color: #ffffff; font-weight: 600; margin-bottom: 1rem;">
            <i class="bi bi-gear"></i> Debug Features
          </h5>
          <div style="display: flex; flex-direction: column; gap: 0.75rem;">
            <div class="form-check" style="padding: 0.75rem; background: rgba(255, 255, 255, 0.03); border-radius: 8px;">
              <input class="form-check-input" type="checkbox" id="timestampToggle">
              <label class="form-check-label" for="timestampToggle">
                <i class="bi bi-clock"></i> Include Timestamps
              </label>
            </div>
            <div class="form-check" style="padding: 0.75rem; background: rgba(255, 255, 255, 0.03); border-radius: 8px;">
              <input class="form-check-input" type="checkbox" id="stackTraceToggle">
              <label class="form-check-label" for="stackTraceToggle">
                <i class="bi bi-stack"></i> Stack Traces on Errors
              </label>
            </div>
            <div class="form-check" style="padding: 0.75rem; background: rgba(255, 255, 255, 0.03); border-radius: 8px;">
              <input class="form-check-input" type="checkbox" id="persistLogsToggle">
              <label class="form-check-label" for="persistLogsToggle">
                <i class="bi bi-save"></i> Persist Logs
              </label>
            </div>
            <div class="form-check" style="padding: 0.75rem; background: rgba(255, 255, 255, 0.03); border-radius: 8px;">
              <input class="form-check-input" type="checkbox" id="fileLoggingToggle">
              <label class="form-check-label" for="fileLoggingToggle">
                <i class="bi bi-file-text"></i> File Logging
              </label>
            </div>
            <div class="form-check" style="padding: 0.75rem; background: rgba(255, 255, 255, 0.03); border-radius: 8px;">
              <input class="form-check-input" type="checkbox" id="auditLoggingToggle">
              <label class="form-check-label" for="auditLoggingToggle">
                <i class="bi bi-clipboard-data"></i> Transaction Audit Logging
              </label>
            </div>
            <div class="form-check" style="padding: 0.75rem; background: rgba(255, 255, 255, 0.03); border-radius: 8px;">
              <input class="form-check-input" type="checkbox" id="showConfigPanelToggle">
              <label class="form-check-label" for="showConfigPanelToggle">
                <i class="bi bi-file-code"></i> Show Config Debug Panel
              </label>
              <br>
              <small class="text-muted ms-4" style="font-size: 0.75rem;">Displays raw JSON on vertical editor pages</small>
            </div>
            <div class="form-check" style="padding: 0.75rem; background: rgba(255, 255, 255, 0.03); border-radius: 8px;">
              <input class="form-check-input" type="checkbox" id="showLegacyTabToggle">
              <label class="form-check-label" for="showLegacyTabToggle">
                <i class="bi bi-archive"></i> Show Legacy Tab
              </label>
              <br>
              <small class="text-muted ms-4" style="font-size: 0.75rem;">Show legacy features in navigation</small>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Debug Actions -->
      <div class="mt-4 p-3" style="background: rgba(255, 255, 255, 0.02); border-radius: 12px; border: 1px solid rgba(255, 255, 255, 0.05);">
        <h5 style="color: #ffffff; font-weight: 600; margin-bottom: 1rem;">
          <i class="bi bi-lightning"></i> Quick Actions
        </h5>
        <div style="display: flex; gap: 0.75rem; flex-wrap: wrap;">
          <button class="btn btn-primary" id="exportLogsBtn">
            <i class="bi bi-download"></i> Export Logs
          </button>
          <button class="btn btn-warning" id="clearLogsBtn">
            <i class="bi bi-trash"></i> Clear Logs
          </button>
          <button class="btn btn-info" id="testAllBtn">
            <i class="bi bi-play-circle"></i> Test All
          </button>
        </div>
      </div>
      
      <!-- Live Log Display -->
      <div class="mt-4">
        <h5 style="color: #ffffff; font-weight: 600; margin-bottom: 1rem;">
          <i class="bi bi-terminal"></i> Live Debug Output
        </h5>
        <div id="liveDebugOutput" style="background: rgba(15, 23, 42, 0.8); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 12px; padding: 1rem; height: 200px; overflow-y: auto; font-family: 'Courier New', monospace; font-size: 0.875rem; color: #a8e063;">
          <div style="color: rgba(255, 255, 255, 0.5);">Debug output will appear here...</div>
        </div>
      </div>
  `;

  // Insert debug UI into the designated container
  debugContainer.appendChild(debugUI);

  // Initialize debug controls
  setupDebugControls();
  updateDebugUI();
}

/**
 * Setup Debug Control Event Handlers
 */
function setupDebugControls() {
  const config = debugManager.getConfig();

  // Global debug toggle
  const globalToggle = document.getElementById("globalDebugToggle");
  if (globalToggle) {
    globalToggle.checked = config.global.enabled;
    globalToggle.addEventListener("change", function () {
      debugManager.toggleGlobal(this.checked);
      updateDebugUI();
    });
  }

  // Component toggles
  const componentContainer = document.getElementById("componentToggles");
  if (componentContainer) {
    Object.keys(config.components).forEach((component) => {
      const div = document.createElement("div");
      div.className = "form-check mb-1";
      div.innerHTML = `
        <input class="form-check-input" type="checkbox" id="${component}Toggle" 
               ${config.components[component] ? "checked" : ""}>
        <label class="form-check-label" for="${component}Toggle">
          ${component.charAt(0).toUpperCase() + component.slice(1)}
        </label>
      `;
      componentContainer.appendChild(div);

      // Add event listener
      const toggle = div.querySelector("input");
      toggle.addEventListener("change", function () {
        debugManager.toggleComponent(component, this.checked);
        updateDebugUI();
      });
    });
  }

  // Settings toggles
  const timestampToggle = document.getElementById("timestampToggle");
  const stackTraceToggle = document.getElementById("stackTraceToggle");
  const persistLogsToggle = document.getElementById("persistLogsToggle");

  if (timestampToggle) {
    timestampToggle.checked = config.global.timestamp;
    timestampToggle.addEventListener("change", function () {
      const newConfig = {
        global: { ...config.global, timestamp: this.checked },
      };
      debugManager.updateConfig(newConfig);
    });
  }

  if (stackTraceToggle) {
    stackTraceToggle.checked = config.global.stackTrace;
    stackTraceToggle.addEventListener("change", function () {
      const newConfig = {
        global: { ...config.global, stackTrace: this.checked },
      };
      debugManager.updateConfig(newConfig);
    });
  }

  if (persistLogsToggle) {
    persistLogsToggle.checked = config.global.persistLogs;
    persistLogsToggle.addEventListener("change", function () {
      const newConfig = {
        global: { ...config.global, persistLogs: this.checked },
      };
      debugManager.updateConfig(newConfig);
    });
  }

  // File logging toggle
  const fileLoggingToggle = document.getElementById("fileLoggingToggle");
  if (fileLoggingToggle) {
    fileLoggingToggle.checked = debugManager.fileLoggingEnabled || false;
    fileLoggingToggle.addEventListener("change", function () {
      debugManager.toggleFileLogging(this.checked);
    });
  }

  // Audit logging toggle
  const auditLoggingToggle = document.getElementById("auditLoggingToggle");
  if (auditLoggingToggle) {
    // Initialize with current audit status
    debugManager
      .getAuditStatus()
      .then((enabled) => {
        auditLoggingToggle.checked = enabled;
      })
      .catch(() => {
        auditLoggingToggle.checked = false;
      });

    auditLoggingToggle.addEventListener("change", function () {
      debugManager.toggleAuditLogging(this.checked);
    });
  }

  // Show Config Panel toggle
  const showConfigPanelToggle = document.getElementById(
    "showConfigPanelToggle"
  );
  if (showConfigPanelToggle) {
    showConfigPanelToggle.checked = config.global.showConfigPanel || false;
    showConfigPanelToggle.addEventListener("change", function () {
      const newConfig = {
        global: { ...config.global, showConfigPanel: this.checked },
      };
      debugManager.updateConfig(newConfig);
      console.log(
        `[DEBUG] Config debug panel ${this.checked ? "enabled" : "disabled"}`
      );
    });
  }

  // Show Legacy Tab toggle
  const showLegacyTabToggle = document.getElementById("showLegacyTabToggle");
  if (showLegacyTabToggle) {
    showLegacyTabToggle.checked = config.global.showLegacyTab || false;
    showLegacyTabToggle.addEventListener("change", function () {
      const newConfig = {
        global: { ...config.global, showLegacyTab: this.checked },
      };
      debugManager.updateConfig(newConfig);
      console.log(
        `[DEBUG] Legacy tab ${this.checked ? "enabled" : "disabled"}`
      );
      // Reload page to show/hide the legacy tab in navigation
      if (confirm("Page will reload to apply navigation changes. Continue?")) {
        location.reload();
      }
    });
  }

  // Action buttons
  const exportBtn = document.getElementById("exportLogsBtn");
  const clearBtn = document.getElementById("clearLogsBtn");
  const testBtn = document.getElementById("testAllBtn");

  if (exportBtn) {
    exportBtn.addEventListener("click", exportDebugLogs);
  }

  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      if (confirm("Are you sure you want to clear all debug logs?")) {
        debugManager.clearLogs();
        updateLiveOutput("Debug logs cleared");
      }
    });
  }

  if (testBtn) {
    testBtn.addEventListener("click", testAllComponents);
  }

  // Setup live output capture
  setupLiveOutput();
}

/**
 * Update Debug UI to reflect current state
 */
function updateDebugUI() {
  const config = debugManager.getConfig();

  // Update global status badge
  const statusBadge = document.getElementById("globalDebugStatus");
  if (statusBadge) {
    statusBadge.textContent = config.global.enabled ? "ON" : "OFF";
    statusBadge.className = config.global.enabled
      ? "badge bg-success"
      : "badge bg-secondary";
  }

  // Update audit status dot
  const auditDot = document.getElementById("auditStatusDot");
  const auditStatus = document.getElementById("auditEnabledStatus");
  if (auditDot && auditStatus) {
    debugManager
      .getAuditStatus()
      .then((enabled) => {
        if (enabled) {
          auditDot.classList.add("active");
          auditStatus.textContent = "Enabled";
          auditStatus.style.color = "#56ab2f";
        } else {
          auditDot.classList.remove("active");
          auditStatus.textContent = "Disabled";
          auditStatus.style.color = "#6c757d";
        }
      })
      .catch(() => {
        auditDot.classList.remove("active");
        auditStatus.textContent = "Unknown";
        auditStatus.style.color = "#6c757d";
      });
  }
}

/**
 * Setup live output capture to display in UI
 */
function setupLiveOutput() {
  const originalConsoleLog = console.log;
  const originalConsoleError = console.error;
  const originalConsoleWarn = console.warn;
  const originalConsoleInfo = console.info;

  function updateLiveOutput(message, level = "log") {
    const output = document.getElementById("liveDebugOutput");
    if (!output) return;

    const timestamp = new Date().toLocaleTimeString();
    const levelClass =
      {
        log: "text-light",
        info: "text-info",
        warn: "text-warning",
        error: "text-danger",
      }[level] || "text-light";

    const div = document.createElement("div");
    div.className = levelClass;
    div.innerHTML = `<span class="text-muted">${timestamp}</span> ${message}`;

    output.appendChild(div);
    output.scrollTop = output.scrollHeight;

    // Keep only last 50 entries
    while (output.children.length > 50) {
      output.removeChild(output.firstChild);
    }
  }

  // Intercept console messages that contain debug prefixes
  console.log = function (...args) {
    originalConsoleLog.apply(console, args);
    const message = args.join(" ");
    if (
      message.includes("[DEBUG]") ||
      message.includes("[UI]") ||
      message.includes("[AUTOMATION]")
    ) {
      updateLiveOutput(message, "log");
    }
  };

  console.error = function (...args) {
    originalConsoleError.apply(console, args);
    const message = args.join(" ");
    if (message.includes("[DEBUG]") || message.includes("[ERROR]")) {
      updateLiveOutput(message, "error");
    }
  };

  console.warn = function (...args) {
    originalConsoleWarn.apply(console, args);
    const message = args.join(" ");
    if (message.includes("[DEBUG]") || message.includes("[WARN]")) {
      updateLiveOutput(message, "warn");
    }
  };

  console.info = function (...args) {
    originalConsoleInfo.apply(console, args);
    const message = args.join(" ");
    if (message.includes("[DEBUG]") || message.includes("[INFO]")) {
      updateLiveOutput(message, "info");
    }
  };

  // Store reference for potential restoration
  window.originalConsole = {
    log: originalConsoleLog,
    error: originalConsoleError,
    warn: originalConsoleWarn,
    info: originalConsoleInfo,
  };
}

/**
 * Export debug logs as downloadable file
 */
function exportDebugLogs() {
  const logs = debugManager.exportLogs();
  const blob = new Blob([JSON.stringify(logs, null, 2)], {
    type: "application/json",
  });
  const url = URL.createObjectURL(blob);

  const a = document.createElement("a");
  a.href = url;
  a.download = `pos-debug-logs-${new Date()
    .toISOString()
    .slice(0, 19)
    .replace(/:/g, "-")}.json`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);

  debug.ui("Debug logs exported");
}

/**
 * Test all debug components
 */
function testAllComponents() {
  const config = debugManager.getConfig();

  console.log("[DEBUG] Testing enabled components...");

  // Only test components that are actually enabled
  if (config.components.ui) {
    debug.ui("Testing UI component logging");
  }
  if (config.components.transactions) {
    debug.transactions("Testing transaction component logging");
  }
  if (config.components.automation) {
    debug.automation("Testing automation component logging");
  }
  if (config.components.network) {
    debug.network("Testing network component logging");
  }
  if (config.components.rtsp) {
    debug.rtsp("Testing RTSP component logging");
  }
  if (config.components.auth) {
    debug.auth("Testing auth component logging");
  }
  if (config.components.performance) {
    debug.performance("Testing performance component logging");
  }

  // Always test error logging (since errors are always shown)
  debug.error("test", "Testing error logging - this should always appear");

  console.log("[DEBUG] Component tests completed for enabled components only");
}
const outQuick = document.getElementById("outQuick");
const outProbe = document.getElementById("outProbe");

function show(el, obj) {
  el.textContent = JSON.stringify(obj, null, 2);
}

document.getElementById("btnPing").onclick = async () => {
  const r = await fetch("/api/debug/ping");
  show(outQuick, await r.json());
};

document.getElementById("btnResolve").onclick = async () => {
  const r = await fetch("/api/debug/resolve");
  show(outQuick, await r.json());
};

document.getElementById("btnNetcheck").onclick = async () => {
  const r = await fetch("/api/debug/netcheck");
  show(outQuick, await r.json());
};

document.getElementById("btnProbe").onclick = async () => {
  const body = {
    host: document.getElementById("phost").value || undefined,
    port: Number(document.getElementById("pport").value || 0) || undefined,
    proto: document.getElementById("pproto").value,
    timeout: Number(document.getElementById("ptimeout").value || 3.0),
    data: document.getElementById("pdata").value,
  };
  const r = await fetch("/api/debug/probe", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  show(outProbe, await r.json());
};

// =====================================================
// Debug Stats Real-time Updates
// =====================================================

let debugStatsUpdateInterval = null;

/**
 * Start real-time updates for debug stats cards
 */
function startDebugStatsUpdates() {
  // Update immediately
  updateDebugStats();
  
  // Then update every 5 seconds
  if (debugStatsUpdateInterval) {
    clearInterval(debugStatsUpdateInterval);
  }
  
  debugStatsUpdateInterval = setInterval(updateDebugStats, 5000);
  console.log("[DEBUG] Started real-time stats updates (5 second interval)");
}

/**
 * Stop real-time updates
 */
function stopDebugStatsUpdates() {
  if (debugStatsUpdateInterval) {
    clearInterval(debugStatsUpdateInterval);
    debugStatsUpdateInterval = null;
    console.log("[DEBUG] Stopped real-time stats updates");
  }
}

/**
 * Update debug statistics cards
 */
async function updateDebugStats() {
  try {
    const response = await fetch('/api/debug/stats');
    const data = await response.json();
    
    if (data.error) {
      console.error('[DEBUG] Failed to fetch stats:', data.error);
      return;
    }
    
    // Update uptime
    const uptimeElement = document.getElementById('statUptime');
    const uptimeLabelElement = document.querySelector('#statUptime').nextElementSibling;
    if (uptimeElement) {
      animateStatValue(uptimeElement, data.uptime.value);
    }
    if (uptimeLabelElement) {
      uptimeLabelElement.innerHTML = `<i class="bi bi-arrow-up"></i> ${data.uptime.label}`;
    }
    
    // Update requests
    const requestsElement = document.getElementById('statRequests');
    const requestsLabelElement = document.querySelector('#statRequests').nextElementSibling;
    if (requestsElement) {
      animateStatValue(requestsElement, data.requests.value.toLocaleString());
    }
    if (requestsLabelElement) {
      requestsLabelElement.innerHTML = `<i class="bi bi-arrow-up"></i> ${data.requests.label}`;
    }
    
    // Update warnings
    const warningsElement = document.getElementById('statWarnings');
    const warningsLabelElement = document.querySelector('#statWarnings').nextElementSibling;
    if (warningsElement) {
      animateStatValue(warningsElement, data.warnings.value);
    }
    if (warningsLabelElement) {
      warningsLabelElement.innerHTML = `<i class="bi bi-dash-circle"></i> ${data.warnings.label}`;
    }
    
    // Update errors
    const errorsElement = document.getElementById('statErrors');
    const errorsLabelElement = document.querySelector('#statErrors').nextElementSibling;
    if (errorsElement) {
      animateStatValue(errorsElement, data.errors.value);
    }
    if (errorsLabelElement) {
      errorsLabelElement.innerHTML = `<i class="bi bi-${data.errors.value === 0 ? 'check-circle' : 'x-circle'}"></i> ${data.errors.label}`;
    }
    
    // Update stat card colors based on values
    updateStatCardStyles(data);
    
  } catch (error) {
    console.error('[DEBUG] Error updating stats:', error);
  }
}

/**
 * Animate stat value changes with smooth transitions
 */
function animateStatValue(element, newValue) {
  if (!element) return;
  
  const currentValue = element.textContent;
  if (currentValue === newValue.toString()) return; // No change
  
  // Add a brief highlight animation
  element.style.transform = 'scale(1.05)';
  element.style.transition = 'all 0.3s ease';
  
  setTimeout(() => {
    element.textContent = newValue;
    element.style.transform = 'scale(1)';
  }, 150);
}

/**
 * Update stat card visual styles based on current values
 */
function updateStatCardStyles(data) {
  // Update uptime card based on status
  const uptimeCard = document.querySelector('#statUptime').closest('.stat-card');
  if (uptimeCard) {
    const iconWrapper = uptimeCard.querySelector('.stat-icon');
    if (iconWrapper) {
      if (data.uptime.label === 'Issues') {
        iconWrapper.className = 'stat-icon icon-red';
      } else if (data.uptime.label === 'Starting') {
        iconWrapper.className = 'stat-icon icon-amber';
      } else {
        iconWrapper.className = 'stat-icon icon-blue';
      }
    }
  }
  
  // Update warnings card color
  const warningsCard = document.querySelector('#statWarnings').closest('.stat-card');
  if (warningsCard) {
    const iconWrapper = warningsCard.querySelector('.stat-icon');
    if (iconWrapper) {
      if (data.warnings.value > 10) {
        iconWrapper.className = 'stat-icon icon-red';
      } else if (data.warnings.value > 0) {
        iconWrapper.className = 'stat-icon icon-amber';
      } else {
        iconWrapper.className = 'stat-icon icon-green';
      }
    }
  }
  
  // Update errors card color
  const errorsCard = document.querySelector('#statErrors').closest('.stat-card');
  if (errorsCard) {
    const iconWrapper = errorsCard.querySelector('.stat-icon');
    if (iconWrapper) {
      if (data.errors.value > 5) {
        iconWrapper.className = 'stat-icon icon-red';
      } else if (data.errors.value > 0) {
        iconWrapper.className = 'stat-icon icon-amber';
      } else {
        iconWrapper.className = 'stat-icon icon-green';
      }
    }
  }
}

/**
 * Initialize debug stats when debug page loads
 */
function initDebugStatsUpdates() {
  // Check if we're on the debug page
  if (window.location.pathname === '/debug' || window.location.pathname.includes('debug')) {
    startDebugStatsUpdates();
    
    // Stop updates when leaving the page
    window.addEventListener('beforeunload', stopDebugStatsUpdates);
    
    // Stop updates when switching debug tabs (if not on main tab)
    document.addEventListener('click', (e) => {
      if (e.target.classList.contains('debug-tab') && e.target.dataset.section !== 'configuration') {
        stopDebugStatsUpdates();
      } else if (e.target.classList.contains('debug-tab') && e.target.dataset.section === 'configuration') {
        startDebugStatsUpdates();
      }
    });
  }
}

// Initialize stats updates when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initDebugStatsUpdates);
} else {
  initDebugStatsUpdates();
}
