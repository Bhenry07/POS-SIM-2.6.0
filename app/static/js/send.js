// --- state ---
let catalog = [];
let filtered = [];
let cart = []; // [{sku,name,unit_price,qty}]

const TAX_RATE = 0.065;

// --- DOM refs ---
const catTable = document.querySelector("#catTableSend tbody");
const cartTable = document.querySelector("#cartTable tbody");
const filterInput = document.getElementById("catFilter");
const refreshCatBtn = document.getElementById("refreshCat");
const subtotalEl = document.getElementById("subtotal");
const taxEl = document.getElementById("tax");
const grandEl = document.getElementById("grandTotal");
const btnCash = document.getElementById("btnPayCash");
const btnCredit = document.getElementById("btnPayCredit");
const btnNewTxn = document.getElementById("btnNewTxn");

const txnJson = document.getElementById("txnJson");
const sendJsonBtn = document.getElementById("sendJsonBtn");
const sendResult = document.getElementById("sendResult");

// --- helpers ---
function money(x){ return "$" + (Number(x||0).toFixed(2)); }

function renderCatalog(){
  catTable.innerHTML = "";
  filtered.forEach(it=>{
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${it.sku}</td>
      <td>${it.name}</td>
      <td class="text-end">${money(it.price)}</td>
      <td class="text-center"><input type="number" class="form-control form-control-sm qty" value="1" min="1" style="width:80px"></td>
      <td><button class="btn btn-sm btn-outline-primary add">ADD</button></td>
    `;
    const qtyEl = tr.querySelector(".qty");
    tr.querySelector(".add").onclick = ()=>{
      const qty = Math.max(1, Number(qtyEl.value||1));
      addToCart({...it, qty});
    };
    catTable.appendChild(tr);
  });
}

function renderCart(){
  cartTable.innerHTML = "";
  let subtotal = 0;
  cart.forEach((it, idx)=>{
    const lineTotal = it.qty * it.unit_price;
    subtotal += lineTotal;
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${it.name}</td>
      <td class="text-center">
        <div class="input-group input-group-sm" style="width:110px">
          <button class="btn btn-outline-secondary minus">-</button>
          <input class="form-control text-center qty" type="number" min="1" value="${it.qty}">
          <button class="btn btn-outline-secondary plus">+</button>
        </div>
      </td>
      <td class="text-end">${money(it.unit_price)}</td>
      <td class="text-end">${money(lineTotal)}</td>
      <td><button class="btn btn-sm btn-outline-danger del">x</button></td>
    `;
    tr.querySelector(".minus").onclick = ()=>{ it.qty = Math.max(1, it.qty-1); renderCart(); };
    tr.querySelector(".plus").onclick = ()=>{ it.qty += 1; renderCart(); };
    tr.querySelector(".qty").onchange = e=>{ it.qty = Math.max(1, Number(e.target.value||1)); renderCart(); };
    tr.querySelector(".del").onclick = ()=>{ cart.splice(idx,1); renderCart(); };
    cartTable.appendChild(tr);
  });
  const tax = subtotal * TAX_RATE;
  const total = subtotal + tax;
  subtotalEl.textContent = money(subtotal);
  taxEl.textContent = money(tax);
  grandEl.textContent = money(total);
}

function addToCart(item){
  const found = cart.find(x=>x.sku===item.sku);
  if (found){ found.qty += item.qty; }
  else { cart.push({sku:item.sku, name:item.name, unit_price:Number(item.price), qty:item.qty}); }
  renderCart();
}

async function loadCatalog(){
  const r = await fetch('/api/catalog'); catalog = await r.json();
  filtered = catalog.slice();
  renderCatalog();
}

function applyFilter(){
  const q = (filterInput.value||"").toLowerCase();
  filtered = catalog.filter(it =>
    (it.sku||"").toLowerCase().includes(q) || (it.name||"").toLowerCase().includes(q)
  );
  renderCatalog();
}

// Build a transaction from current cart, send to backend
async function sendCart(paymentMethod){
  if (cart.length===0){ alert("Cart is empty"); return; }
  const items = cart.map(it=>({sku: it.sku, qty: it.qty}));
  const body = {
    items,
    payment_method: paymentMethod,
    // POS identity, store/terminal/operator/operator_name are pulled from server settings
  };
  const r = await fetch('/api/transactions/from_items', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify(body)
  });
  const data = await r.json();
  if (!r.ok){
    alert("Send failed: " + (data.detail || JSON.stringify(data)));
    return;
  }
  // on success, clear cart
  cart = [];
  renderCart();
}

// --- events ---
filterInput.oninput = applyFilter;
refreshCatBtn.onclick = loadCatalog;
btnCash.onclick = ()=> sendCart("Cash");
btnCredit.onclick = ()=> sendCart("Credit");
btnNewTxn.onclick = ()=> { cart = []; renderCart(); };

sendJsonBtn.onclick = async ()=>{
  try {
    const body = JSON.parse(txnJson.value);
    const r = await fetch('/api/transactions/send', {
      method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body)
    });
    const data = await r.json();
    sendResult.textContent = (data.status||"") + (data.bytes ? ` (${data.bytes} bytes)` : "");
  } catch (e){
    sendResult.textContent = "ERROR: " + e;
  }
};

// --- init ---
loadCatalog();
renderCart();

// Manual JSON sender (improved errors)
sendJsonBtn.onclick = async () => {
  try {
    const body = JSON.parse(txnJson.value);
    const r = await fetch('/api/transactions/send', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(body)
    });

    let msg = "";
    if (r.headers.get('content-type')?.includes('application/json')) {
      const data = await r.json();
      msg = (data.status || "") + (data.bytes ? ` (${data.bytes} bytes)` : "");
    } else {
      msg = await r.text();
    }

    if (!r.ok) {
      sendResult.textContent = "ERROR: " + (msg || r.status);
      alert("Send failed:\n" + (msg || r.status));
      return;
    }

    sendResult.textContent = msg || "OK";
  } catch (e) {
    sendResult.textContent = "ERROR: " + e;
    alert("Invalid JSON.\n\nTip: remove trailing commas and make sure the text starts with { and ends with }.");
  }
};