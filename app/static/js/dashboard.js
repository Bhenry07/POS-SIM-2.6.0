let paused = false;
const tbody = document.querySelector("#liveTable tbody");
const wsStatus = document.getElementById("wsStatus");
const pps = document.getElementById("pps");
const copyBtn = document.getElementById("copyBtn");
const pauseBtn = document.getElementById("pauseBtn");
const targetStatus = document.getElementById("targetStatus");

async function loadCfg() {
  const r = await fetch('/api/config'); 
  const cfg = await r.json();
  targetStatus.textContent = `${cfg.target_host}:${cfg.target_port} / ${cfg.protocol} / ${cfg.message_format}`;
}
loadCfg();

let countLast = 0;
setInterval(() => { pps.textContent = `${countLast} pkt/s`; countLast = 0; }, 1000);

const ws = new WebSocket((location.protocol === "https:" ? "wss://" : "ws://") + location.host + "/ws/live");
ws.onopen = () => { wsStatus.className = "badge bg-success"; wsStatus.textContent = "WS: Connected"; };
ws.onclose = () => { wsStatus.className = "badge bg-danger"; wsStatus.textContent = "WS: Closed"; };
ws.onmessage = (ev) => {
  countLast++;
  if (paused) return;
  const e = JSON.parse(ev.data);
  const tr = document.createElement("tr");
  tr.innerHTML = `<td>${new Date(e.ts).toLocaleTimeString()}</td>
                  <td><span class="badge ${e.status==='OK'?'bg-success':'bg-danger'}">${e.status}</span></td>
                  <td>${e.bytes}</td>
                  <td>${e.dest}</td>
                  <td>${e.summary||''}</td>`;
  tbody.appendChild(tr);
  tr.scrollIntoView(false);
};

pauseBtn.onclick = () => { paused = !paused; pauseBtn.textContent = paused ? "Resume" : "Pause"; };
copyBtn.onclick = () => {
  const rows = [...tbody.querySelectorAll("tr")]
      .map(tr => [...tr.children].map(td => td.textContent).join("\t")).join("\n");
  navigator.clipboard.writeText(rows);
};

async function loadCfg(){
  const r = await fetch('/api/config/effective');  // <- was /api/config
  const cfg = await r.json();
  targetStatus.textContent = `${cfg.target_host}:${cfg.target_port} / ${cfg.protocol} / ${cfg.message_format}`;
}
