async function fetchAuditEnabled() {
  const r = await fetch("/api/debug/audit_enabled");
  const data = await r.json();
  return data.audit_enabled;
}

async function setAuditEnabled(val) {
  await fetch("/api/debug/audit_enabled", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ audit_enabled: val })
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
  // ...existing code...
  // Audit toggle
  const toggle = document.getElementById("auditEnabledToggle");
  if (toggle) {
    toggle.onchange = async function() {
      await setAuditEnabled(this.checked);
      updateAuditToggleUI(this.checked);
    };
    const enabled = await fetchAuditEnabled();
    updateAuditToggleUI(enabled);
  }
});
const outQuick = document.getElementById("outQuick");
const outProbe = document.getElementById("outProbe");

function show(el, obj){ el.textContent = JSON.stringify(obj, null, 2); }

document.getElementById("btnPing").onclick = async ()=>{
  const r = await fetch('/api/debug/ping'); show(outQuick, await r.json());
};

document.getElementById("btnResolve").onclick = async ()=>{
  const r = await fetch('/api/debug/resolve'); show(outQuick, await r.json());
};

document.getElementById("btnNetcheck").onclick = async ()=>{
  const r = await fetch('/api/debug/netcheck'); show(outQuick, await r.json());
};

document.getElementById("btnProbe").onclick = async ()=>{
  const body = {
    host: document.getElementById("phost").value || undefined,
    port: Number(document.getElementById("pport").value || 0) || undefined,
    proto: document.getElementById("pproto").value,
    timeout: Number(document.getElementById("ptimeout").value || 3.0),
    data: document.getElementById("pdata").value
  };
  const r = await fetch('/api/debug/probe', {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify(body)
  });
  show(outProbe, await r.json());
};
