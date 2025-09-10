const tbody = document.querySelector("#histTable tbody");
const filter = document.getElementById("filter");
const apply = document.getElementById("apply");

async function load(q) {
  const r = await fetch('/api/history?limit=500' + (q ? ('&q=' + encodeURIComponent(q)) : ''));
  const data = await r.json();
  tbody.innerHTML = "";
  data.items.forEach(e => {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${new Date(e.ts).toLocaleTimeString()}</td>
                    <td><span class="badge ${e.status==='OK'?'bg-success':'bg-danger'}">${e.status}</span></td>
                    <td>${e.bytes}</td>
                    <td>${e.summary||''}</td>`;
    tbody.appendChild(tr);
  });
}
load();

apply.onclick = () => load(filter.value);
