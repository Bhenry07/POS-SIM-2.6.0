document.addEventListener("DOMContentLoaded", function () {
  // --- Terminals Management ---
  const terminalsList = document.getElementById("terminalsList");
  const addTerminalBtn = document.getElementById("addTerminalBtn");
  const saveTerminalsBtn = document.getElementById("saveTerminalsBtn");
  const saveTerminalsStatus = document.getElementById("saveTerminalsStatus");
  let terminals = [];

  function renderTerminals() {
    if (!terminalsList) return;
    terminalsList.innerHTML = "";
    terminals.forEach((t, idx) => {
      const div = document.createElement("div");
      div.className = "border rounded p-2 mb-2";
      div.innerHTML = `
        <div class="row g-2 align-items-end">
          <div class="col-md-3">
            <label class="form-label">Terminal</label>
            <input type="text" class="form-control form-control-sm" value="${
              t.terminal_id || ""
            }" data-field="terminal_id" data-idx="${idx}">
          </div>
          <div class="col-md-2">
            <label class="form-label">Site ID</label>
            <input type="text" class="form-control form-control-sm" value="${
              t.site_id || ""
            }" data-field="site_id" data-idx="${idx}">
          </div>
          <div class="col-md-2">
            <label class="form-label">Operator ID</label>
            <input type="text" class="form-control form-control-sm" value="${
              t.operator || ""
            }" data-field="operator" data-idx="${idx}">
          </div>
          <div class="col-md-3">
            <label class="form-label">Operator Name</label>
            <input type="text" class="form-control form-control-sm" value="${
              t.operator_name || ""
            }" data-field="operator_name" data-idx="${idx}">
          </div>
          <div class="col-md-2 d-flex align-items-center justify-content-end" style="min-width:110px;">
            <button class="btn btn-sm btn-danger removeTerminalBtn w-100" data-idx="${idx}" style="min-width:90px;">Remove</button>
          </div>
        </div>
      `;
      terminalsList.appendChild(div);
    });
    // Bind input events
    terminalsList.querySelectorAll("input").forEach((input) => {
      input.onchange = (e) => {
        const idx = Number(input.getAttribute("data-idx"));
        const field = input.getAttribute("data-field");
        terminals[idx][field] = input.value;
      };
    });
    // Bind remove buttons
    terminalsList.querySelectorAll(".removeTerminalBtn").forEach((btn) => {
      btn.onclick = () => {
        const idx = Number(btn.getAttribute("data-idx"));
        terminals.splice(idx, 1);
        renderTerminals();
      };
    });
    // Disable add button if 6 terminals
    if (addTerminalBtn) addTerminalBtn.disabled = terminals.length >= 6;
  }

  async function fetchTerminals() {
    try {
      const r = await fetch("/api/config/terminals");
      terminals = await r.json();
      renderTerminals();
    } catch (e) {
      terminals = [];
      renderTerminals();
    }
  }

  async function saveTerminals(safeTerminals) {
    const resp = await fetch("/api/config/terminals", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(safeTerminals),
    });
    if (!resp.ok) throw new Error("Failed to save terminals");
  }

  if (addTerminalBtn) {
    addTerminalBtn.onclick = () => {
      if (terminals.length >= 6) return;
      terminals.push({
        terminal_id: "",
        site_id: "",
        operator: "",
        operator_name: "",
      });
      renderTerminals();
    };
  }

  if (saveTerminalsBtn) {
    saveTerminalsBtn.onclick = async () => {
      saveTerminalsStatus.textContent = "";
      // Ensure all required fields are present for each terminal and filter out empty rows
      const safeTerminals = terminals
        .map((t) => ({
          terminal_id: t.terminal_id ?? "",
          site_id: t.site_id ?? "",
          operator: t.operator ?? "",
          operator_name: t.operator_name ?? "",
        }))
        .filter(
          (t) => t.terminal_id || t.site_id || t.operator || t.operator_name
        );
      try {
        // For Pydantic v2 RootModel, send as { root: [...] }
        await saveTerminals(safeTerminals);
        saveTerminalsStatus.textContent = "Saved!";
        saveTerminalsStatus.style.color = "limegreen";
        setTimeout(() => {
          saveTerminalsStatus.textContent = "";
        }, 2000);
        await refreshFormFromConfig();
      } catch (e) {
        saveTerminalsStatus.textContent = "Failed to save";
        saveTerminalsStatus.style.color = "red";
      }
    };
  }

  fetchTerminals();
});
// app/static/js/settings.js

function toInt(v, def = 0) {
  const n = parseInt(v, 10);
  return Number.isFinite(n) ? n : def;
}

async function fetchJSON(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url} -> ${r.status}`);
  return await r.json();
}

async function populateOptions() {
  // Fill selects from /api/config/options
  try {
    const opts = await fetchJSON("/api/config/options");
    const map = {
      target_proto: "target_proto",
      message_format: "message_format",
      line_timestamp: "line_timestamp",
    };
    Object.entries(map).forEach(([id, key]) => {
      const sel = document.getElementById(id);
      if (!sel || !opts[key]) return;
      sel.innerHTML = "";
      for (const val of opts[key]) {
        const opt = document.createElement("option");
        opt.value = val;
        opt.textContent = val;
        sel.appendChild(opt);
      }
    });
  } catch (e) {
    console.error(e);
    // don’t hard-fail the page
  }
}

async function refreshFormFromConfig() {
  try {
    const cfg = await fetchJSON("/api/config");

    const setVal = (name, val) => {
      const el = document.querySelector(`#settingsForm [name="${name}"]`);
      if (!el) return;
      if (
        el.tagName === "SELECT" ||
        el.type === "text" ||
        el.type === "number"
      ) {
        el.value = val ?? "";
      } else if (el.type === "checkbox") {
        el.checked = !!val;
      }
    };

    setVal("target_host", cfg.target_host);
    setVal("target_port", cfg.target_port);
    setVal("target_proto", cfg.target_proto);

    setVal("message_format", cfg.message_format);
    setVal("line_timestamp", cfg.line_timestamp);

    setVal("site_id", cfg.site_id);
    setVal("terminal_id", cfg.terminal_id);
    setVal("operator", cfg.operator);
    setVal("operator_name", cfg.operator_name);

    setVal("history_retention", cfg.history_retention);
    setVal("rate_tps", cfg.rate_tps);

    setVal("translator_compat", cfg.translator_compat);

    // Effective panel (pretty JSON)
    const eff = document.getElementById("effective");
    if (eff) eff.textContent = JSON.stringify(cfg, null, 2);
  } catch (e) {
    console.error(e);
    alert("Failed to load configuration.");
  }
}

async function saveSettings() {
  const form = document.getElementById("settingsForm");
  if (!form) return;

  const payload = {};
  const intKeys = new Set(["target_port", "history_retention", "rate_tps"]);

  for (const el of Array.from(form.elements)) {
    if (!el.name) continue;
    if (el.type === "checkbox") {
      payload[el.name] = !!el.checked;
    } else if (intKeys.has(el.name)) {
      payload[el.name] = toInt(el.value);
    } else {
      payload[el.name] = el.value;
    }
  }

  try {
    const r = await fetch("/api/config", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!r.ok) {
      const msg = await r.text();
      throw new Error(msg || `PUT /api/config -> ${r.status}`);
    }
    await refreshFormFromConfig();
  } catch (e) {
    console.error(e);
    alert("Failed to save settings.");
  }
}

async function netcheck() {
  try {
    const r = await fetch("/api/debug/netcheck");
    const data = await r.json();
    const status = data.ok ? "OK" : "FAIL";
    alert(
      `${status}: ${data.detail || ""}\nHost: ${data.host}\nPort: ${data.port}`
    );
  } catch (e) {
    console.error(e);
    alert("Netcheck failed.");
  }
}

document.getElementById("btnSave")?.addEventListener("click", saveSettings);
document.getElementById("btnNetcheck")?.addEventListener("click", netcheck);

(async () => {
  await populateOptions(); // fill selects first
  await refreshFormFromConfig(); // then set selected values
})();
