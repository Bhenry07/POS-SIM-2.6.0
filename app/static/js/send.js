// --- state ---
let catalog = [];
let filtered = [];
let cart = []; // [{sku,name,unit_price,qty}]
let discountPercent = 0;

const TAX_RATE = 0.065;

// --- DOM refs ---
const catTable = document.querySelector("#catTableSend tbody");
const cartTable = document.querySelector("#cartTable tbody");
const filterInput = document.getElementById("catFilter");
const refreshCatBtn = document.getElementById("refreshCat");
const subtotalEl = document.getElementById("subtotal");
const taxEl = document.getElementById("tax");
const grandEl = document.getElementById("grandTotal");
const terminalSelect = document.getElementById("terminalSelect");

const btnCash = document.getElementById("btnPayCash");
const btnCredit = document.getElementById("btnPayCredit");
const btnGift = document.getElementById("btnPayGift");
const btnNewTxn = document.getElementById("btnNewTxn");

let discountBtns = [];

const txnJson = document.getElementById("txnJson");
const sendJsonBtn = document.getElementById("sendJsonBtn");
const sendResult = document.getElementById("sendResult");

// --- helpers ---
function money(x) {
  return "$" + Number(x || 0).toFixed(2);
}

function renderCatalog() {
  catTable.innerHTML = "";
  filtered.forEach((it) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${it.sku}</td>
      <td>${it.name}</td>
      <td class="text-end">${money(it.price)}</td>
      <td class="text-center"><input type="number" class="form-control form-control-sm qty" value="1" min="1" style="width:80px"></td>
      <td><button class="btn btn-sm btn-outline-primary add">ADD</button></td>
    `;
    const qtyEl = tr.querySelector(".qty");
    tr.querySelector(".add").onclick = () => {
      const qty = Math.max(1, Number(qtyEl.value || 1));
      addToCart({ ...it, qty });
    };
    catTable.appendChild(tr);
  });
}

function renderCart() {
  cartTable.innerHTML = "";
  let subtotal = 0;
  cart.forEach((it, idx) => {
    const lineTotal = it.qty * it.unit_price;
    if (!it.void) subtotal += lineTotal;
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td${
        it.void ? ' style="text-decoration:line-through;color:#b00;"' : ""
      }>${it.name}</td>
      <td class="text-center">
        <div class="input-group input-group-sm" style="width:110px">
          <button class="btn btn-outline-secondary minus">-</button>
          <input class="form-control text-center qty" type="number" min="1" value="${
            it.qty
          }">
          <button class="btn btn-outline-secondary plus">+</button>
        </div>
      </td>
      <td class="text-end">${money(it.unit_price)}</td>
      <td class="text-end">${money(lineTotal)}</td>
      <td>
        <button class="btn btn-sm btn-outline-danger del">x</button>
        <button class="btn btn-sm btn-outline-warning void">${
          it.void ? "Unvoid" : "Void"
        }</button>
      </td>
    `;
    tr.querySelector(".minus").onclick = () => {
      it.qty = Math.max(1, it.qty - 1);
      renderCart();
    };
    tr.querySelector(".plus").onclick = () => {
      it.qty += 1;
      renderCart();
    };
    tr.querySelector(".qty").onchange = (e) => {
      it.qty = Math.max(1, Number(e.target.value || 1));
      renderCart();
    };
    tr.querySelector(".del").onclick = () => {
      cart.splice(idx, 1);
      renderCart();
    };
    tr.querySelector(".void").onclick = () => {
      it.void = !it.void;
      renderCart();
    };
    cartTable.appendChild(tr);
  });
  // Apply discount if set
  let discount = 0;
  if (discountPercent > 0) {
    discount = subtotal * (discountPercent / 100);
  }
  const tax = (subtotal - discount) * TAX_RATE;
  const total = subtotal - discount + tax;
  subtotalEl.textContent = money(subtotal - discount);
  taxEl.textContent = money(tax);
  grandEl.textContent = money(total);

  // Show discount visually in the UI (fixed location)
  let discountSummary = document.getElementById("discountSummary");
  if (discountSummary) {
    if (discountPercent > 0 && discount > 0) {
      discountSummary.innerHTML = `Discount: <span style="color:#0d6efd;font-weight:bold;">-${money(
        discount
      )}</span> (${discountPercent}%)`;
    } else {
      discountSummary.innerHTML = "";
    }
  }

  // Highlight the selected discount button
  if (discountBtns && discountBtns.length) {
    discountBtns.forEach((btn) => {
      const val = parseFloat(btn.getAttribute("data-discount"));
      if (val === discountPercent) {
        btn.classList.add("active");
      } else {
        btn.classList.remove("active");
      }
    });
  }
}

function addToCart(item) {
  const found = cart.find((x) => x.sku === item.sku);
  if (found) {
    found.qty += item.qty;
  } else {
    cart.push({
      sku: item.sku,
      name: item.name,
      unit_price: Number(item.price),
      qty: item.qty,
    });
  }
  renderCart();
}

async function loadCatalog() {
  const r = await fetch("/api/catalog");
  catalog = await r.json();
  filtered = catalog.slice();
  renderCatalog();
}

async function loadTerminals() {
  try {
    const r = await fetch("/api/config/terminals");
    const terminals = await r.json();

    // Clear existing options
    terminalSelect.innerHTML = "";

    // Add default option
    const defaultOption = document.createElement("option");
    defaultOption.value = "";
    defaultOption.textContent = "Default Terminal";
    terminalSelect.appendChild(defaultOption);

    // Add terminal options
    terminals.forEach((terminal) => {
      const option = document.createElement("option");
      option.value = terminal.terminal_id;
      option.textContent = `${terminal.terminal_id} (${terminal.site_id})`;
      terminalSelect.appendChild(option);
    });
  } catch (e) {
    console.error("Failed to load terminals:", e);
  }
}

function applyFilter() {
  const q = (filterInput.value || "").toLowerCase();
  filtered = catalog.filter(
    (it) =>
      (it.sku || "").toLowerCase().includes(q) ||
      (it.name || "").toLowerCase().includes(q)
  );
  renderCatalog();
}

// Build a transaction from current cart, send to backend
async function sendCart(paymentMethod) {
  if (cart.length === 0) {
    alert("Cart is empty");
    return;
  }
  const items = cart.map((it) => ({
    sku: it.sku,
    qty: it.qty,
    void: !!it.void,
  }));
  const body = {
    items,
    payment_method: paymentMethod,
  };

  // Add terminal if selected
  if (terminalSelect && terminalSelect.value) {
    body.terminal = terminalSelect.value;
  }

  // Always send discount if present
  let subtotal = cart.reduce((sum, it) => sum + it.qty * it.unit_price, 0);
  if (discountPercent > 0) {
    body.discount = (subtotal * (discountPercent / 100)).toFixed(2);
  } else {
    body.discount = 0;
  }
  const r = await fetch("/api/transactions/from_items", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await r.json();
  if (!r.ok) {
    alert("Send failed: " + (data.detail || JSON.stringify(data)));
    return;
  }
  // on success, clear cart and discount
  cart = [];
  discountPercent = 0;
  // Remove highlight from discount buttons
  if (discountBtns && discountBtns.length)
    discountBtns.forEach((b) => b.classList.remove("active"));
  renderCart();
}

// --- discount events ---
function setupDiscountButtons() {
  discountBtns = Array.from(document.querySelectorAll(".btn-discount"));
  discountBtns.forEach((btn) => {
    btn.addEventListener("click", function () {
      const val = parseFloat(btn.getAttribute("data-discount"));
      discountPercent = val;
      // Highlight selected button
      discountBtns.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      renderCart();
    });
  });
}

// --- robust event binding for payment and discount buttons ---
function setupPaymentAndDiscountButtons() {
  // Payment buttons
  const btnCash = document.getElementById("btnPayCash");
  const btnCredit = document.getElementById("btnPayCredit");
  const btnGift = document.getElementById("btnPayGift");
  const btnNewTxn = document.getElementById("btnNewTxn");
  if (btnCash)
    btnCash.onclick = () => {
      console.log("Pay Cash clicked");
      sendCart("Cash");
    };
  if (btnCredit)
    btnCredit.onclick = () => {
      console.log("Pay Credit clicked");
      sendCart("Credit");
    };
  if (btnGift)
    btnGift.onclick = () => {
      console.log("Pay Gift Card clicked");
      sendCart("Gift Card");
    };
  if (btnNewTxn)
    btnNewTxn.onclick = async () => {
      console.log("New Transaction (Cancel) clicked");
      if (cart.length > 0) {
        const items = cart.map((it) => ({ sku: it.sku, qty: it.qty }));
        const body = {
          items,
          payment_method: "Cancel",
        };
        // Add terminal if selected
        if (terminalSelect && terminalSelect.value) {
          body.terminal = terminalSelect.value;
        }
        await fetch("/api/transactions/from_items", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        });
      }
      cart = [];
      renderCart();
    };
  // Discount buttons
  discountBtns = Array.from(document.querySelectorAll(".btn-discount"));
  discountBtns.forEach((btn) => {
    btn.onclick = () => {
      const val = parseFloat(btn.getAttribute("data-discount"));
      discountPercent = val;
      // Highlight selected button
      discountBtns.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      console.log("Discount button clicked:", val);
      renderCart();
    };
  });
}

console.log("Script loaded");

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", function () {
    console.log("DOM loaded");
    setupPaymentAndDiscountButtons();
  });
} else {
  console.log("DOM loaded (immediate)");
  setupPaymentAndDiscountButtons();
}

// --- events ---
filterInput.oninput = applyFilter;
refreshCatBtn.onclick = loadCatalog;

btnCash.onclick = () => sendCart("Cash");
btnCredit.onclick = () => sendCart("Credit");
if (btnGift) btnGift.onclick = () => sendCart("Gift Card");

// New Transaction: send cancellation event to backend, then clear cart
btnNewTxn.onclick = async () => {
  if (cart.length > 0) {
    // Send cancellation event
    const items = cart.map((it) => ({ sku: it.sku, qty: it.qty }));
    const body = {
      items,
      payment_method: "Cancel",
    };
    // Add terminal if selected
    if (terminalSelect && terminalSelect.value) {
      body.terminal = terminalSelect.value;
    }
    await fetch("/api/transactions/from_items", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  }
  cart = [];
  renderCart();
};

sendJsonBtn.onclick = async () => {
  try {
    const body = JSON.parse(txnJson.value);
    const r = await fetch("/api/transactions/send", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await r.json();
    sendResult.textContent =
      (data.status || "") + (data.bytes ? ` (${data.bytes} bytes)` : "");
  } catch (e) {
    sendResult.textContent = "ERROR: " + e;
  }
};

// --- init ---
loadCatalog();
loadTerminals();
renderCart();

// Manual JSON sender (improved errors)
sendJsonBtn.onclick = async () => {
  try {
    const body = JSON.parse(txnJson.value);
    const r = await fetch("/api/transactions/send", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });

    let msg = "";
    if (r.headers.get("content-type")?.includes("application/json")) {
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
    alert(
      "Invalid JSON.\n\nTip: remove trailing commas and make sure the text starts with { and ends with }."
    );
  }
};
