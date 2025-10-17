// --- state ---
let catalog = [];
let filtered = [];
let cart = []; // [{sku,name,unit_price,qty}]
let discountPercent = 0;
let currentVertical = null;
let verticalTerminals = [];
let verticalCatalog = [];

const TAX_RATE = 0.13; // Match backend tax rate

// --- DOM refs (will be initialized on DOMContentLoaded) ---
let catTable, cartTable, filterInput, subtotalEl, taxEl, grandEl;
let terminalSelect, verticalSelect;
let btnCash, btnCredit, btnGift, btnNewTxn, btnVoid, btnManagerOverride;
let discountBtns = [];
let txnJson, sendJsonBtn, sendResult;

// Initialize DOM references
function initDOMRefs() {
  catTable = document.querySelector("#catTableSend tbody");
  cartTable = document.querySelector("#cartTable tbody");
  filterInput = document.getElementById("catFilter");
  subtotalEl = document.getElementById("subtotal");
  taxEl = document.getElementById("tax");
  grandEl = document.getElementById("grandTotal");
  terminalSelect = document.getElementById("terminalSelect");
  verticalSelect = document.getElementById("verticalSelect");

  btnCash = document.getElementById("btnPayCash");
  btnCredit = document.getElementById("btnPayCredit");
  btnGift = document.getElementById("btnPayGift");
  btnNewTxn = document.getElementById("btnNewTxn");
  btnVoid = document.getElementById("btnVoid");
  btnManagerOverride = document.getElementById("btnManagerOverride");

  txnJson = document.getElementById("txnJson");
  sendJsonBtn = document.getElementById("sendJsonBtn");
  sendResult = document.getElementById("sendResult");

  console.log("DOM refs initialized:", {
    catTable: !!catTable,
    cartTable: !!cartTable,
    filterInput: !!filterInput,
  });
}

// --- helpers ---
function money(x) {
  // Ensure x is a valid number and handle edge cases
  const num = Number(x || 0);
  if (isNaN(num) || !isFinite(num)) {
    return "$0.00";
  }
  return "$" + num.toFixed(2);
}

function renderCatalog() {
  console.log("Rendering catalog with", filtered.length, "items");
  if (!catTable) {
    console.error("catTable element not found!");
    return;
  }
  catTable.innerHTML = "";
  filtered.forEach((it) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td class="ps-3">${it.sku}</td>
      <td>${it.name}</td>
      <td class="text-end">${money(it.price)}</td>
      <td class="text-center"><input type="number" class="form-control form-control-sm qty" value="1" min="1" style="width:80px"></td>
      <td class="text-center"><button class="btn btn-sm btn-outline-primary add">ADD</button></td>
    `;
    const qtyEl = tr.querySelector(".qty");
    tr.querySelector(".add").onclick = () => {
      const qty = Math.max(1, Number(qtyEl.value || 1));
      addToCart({ ...it, qty });
    };
    catTable.appendChild(tr);
  });
  console.log("Catalog table now has", catTable.children.length, "rows");
}

function renderCart() {
  cartTable.innerHTML = "";
  cart.forEach((it, idx) => {
    const lineTotal = it.qty * it.unit_price;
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

  // Calculate accurate totals with proper rounding
  const rawSubtotal = cart.reduce((sum, it) => {
    if (it.void) return sum;
    return sum + it.qty * it.unit_price;
  }, 0);

  // Round subtotal to 2 decimal places
  const subtotal = Math.round(rawSubtotal * 100) / 100;

  // Apply discount if set
  let discount = 0;
  if (discountPercent > 0) {
    discount = Math.round(subtotal * (discountPercent / 100) * 100) / 100;
  }

  // Calculate tax on subtotal after discount
  const subtotalAfterDiscount = Math.round((subtotal - discount) * 100) / 100;
  const tax = Math.round(subtotalAfterDiscount * TAX_RATE * 100) / 100;
  const total = Math.round((subtotalAfterDiscount + tax) * 100) / 100;

  // Display the subtotal after discount with validation
  const displaySubtotal =
    isNaN(subtotalAfterDiscount) || subtotalAfterDiscount < 0
      ? 0
      : subtotalAfterDiscount;
  const displayTax = isNaN(tax) || tax < 0 ? 0 : tax;
  const displayTotal = isNaN(total) || total < 0 ? 0 : total;

  subtotalEl.textContent = money(displaySubtotal);
  taxEl.textContent = money(displayTax);
  grandEl.textContent = money(displayTotal);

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
  try {
    console.log("Loading catalog...");
    const r = await fetch("/api/catalog");
    catalog = await r.json();
    console.log("Catalog loaded:", catalog.length, "items");
    filtered = catalog.slice();
    renderCatalog();
    console.log("Catalog rendered");
  } catch (e) {
    console.error("Failed to load catalog:", e);
  }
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

// --- init ---
// Wait for DOM to be ready before initializing
document.addEventListener("DOMContentLoaded", function () {
  console.log("DOM Content Loaded - Initializing Send page...");
  initDOMRefs();

  // --- events ---
  filterInput.oninput = applyFilter;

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

  // Load data
  loadCatalog();
  loadTerminals();
  loadVerticals();
  renderCart();
});

// Check for vertical selection from session storage (from verticals page)
if (sessionStorage.getItem("selectedVertical")) {
  const selectedVertical = sessionStorage.getItem("selectedVertical");
  const selectedTerminal = sessionStorage.getItem("selectedTerminal");

  setTimeout(() => {
    verticalSelect.value = selectedVertical;
    onVerticalChange();
    if (selectedTerminal) {
      setTimeout(() => {
        terminalSelect.value = selectedTerminal;
      }, 500);
    }
  }, 1000);

  // Clear session storage
  sessionStorage.removeItem("selectedVertical");
  sessionStorage.removeItem("selectedTerminal");
}

// Enhanced POS Features
async function loadVerticals() {
  try {
    const response = await fetch("/api/verticals/");
    const data = await response.json();

    verticalSelect.innerHTML = '<option value="">All Verticals</option>';
    data.verticals.forEach((vertical) => {
      const option = document.createElement("option");
      option.value = vertical.vertical_type;
      option.textContent = `${
        vertical.chain_name
      } (${vertical.vertical_type.toUpperCase()})`;
      verticalSelect.appendChild(option);
    });
  } catch (error) {
    console.error("Error loading verticals:", error);
  }
}

verticalSelect.onchange = onVerticalChange;

async function onVerticalChange() {
  const selectedVertical = verticalSelect.value;

  if (!selectedVertical) {
    // Load all terminals and catalog
    loadTerminals();
    loadCatalog();
    currentVertical = null;
    return;
  }

  try {
    // Load vertical-specific terminals and catalog
    const [terminalsResponse, catalogResponse] = await Promise.all([
      fetch(`/api/verticals/${selectedVertical}/terminals`),
      fetch(`/api/verticals/${selectedVertical}/catalog`),
    ]);

    const terminalsData = await terminalsResponse.json();
    const catalogData = await catalogResponse.json();

    currentVertical = selectedVertical;
    verticalTerminals = terminalsData.terminals;
    verticalCatalog = catalogData.items;

    // Update terminals dropdown
    terminalSelect.innerHTML = "";
    verticalTerminals.forEach((terminal) => {
      const option = document.createElement("option");
      option.value = terminal.terminal_id;
      option.textContent = `${terminal.terminal_id} (${terminal.site_id}) - ${terminal.operator_name}`;
      terminalSelect.appendChild(option);
    });

    // Update catalog
    catalog = verticalCatalog.map((item) => ({
      sku: item.sku,
      name: item.name,
      price: item.price,
      category: item.category,
      description: item.description,
      returnable: item.returnable,
      exchangeable: item.exchangeable,
    }));

    filtered = [...catalog];
    renderCatalog();
  } catch (error) {
    console.error("Error loading vertical data:", error);
  }
}

// Enhanced transaction types
async function processTransaction(paymentMethod, transactionType = "sale") {
  try {
    const items = cart.map((c) => ({ sku: c.sku, qty: c.qty }));
    if (
      items.length === 0 &&
      !["balance_inquiry", "deposit", "withdrawal", "transfer"].includes(
        transactionType
      )
    ) {
      alert("Cart is empty!");
      return;
    }

    const selectedTerminal = terminalSelect.value;
    if (!selectedTerminal) {
      alert("Please select a terminal!");
      return;
    }

    let endpoint = "/api/transactions/from_items";
    let payload = {
      items: items,
      payment_method: paymentMethod,
      terminal: selectedTerminal,
      discount:
        (cart.reduce((sum, c) => sum + c.unit_price * c.qty, 0) *
          discountPercent) /
        100,
    };

    // Handle different transaction types
    switch (transactionType) {
      case "return":
        endpoint = "/api/transactions/return";
        payload = {
          items: items.map((item) => ({ ...item, reason: "customer_request" })),
          terminal: selectedTerminal,
          employee_id: "001",
          employee_name: "Manager",
        };
        break;

      case "exchange":
        endpoint = "/api/transactions/exchange";
        if (items.length >= 2) {
          payload = {
            returned_items: [items[0]],
            new_items: [items[1]],
            terminal: selectedTerminal,
            employee_id: "001",
            employee_name: "Manager",
          };
        } else {
          alert("Exchange requires at least 2 items in cart (returned + new)");
          return;
        }
        break;

      case "employee":
        endpoint = "/api/transactions/employee_purchase";
        payload = {
          items: items,
          employee_id: "001",
          employee_name: "Store Employee",
          discount_percent: 15.0,
          terminal: selectedTerminal,
          payment_method: paymentMethod,
        };
        break;

      // QSR Transaction Types
      case "dine_in":
        endpoint = "/api/transactions/qsr/dine_in";
        payload = {
          items: items,
          table_number: prompt("Enter table number:") || "T1",
          customer_name: prompt("Customer name (optional):") || "Guest",
          terminal: selectedTerminal,
          payment_method: paymentMethod,
          employee_id: "001",
          employee_name: "QSR Staff",
        };
        break;

      case "takeout":
        endpoint = "/api/transactions/qsr/takeout";
        payload = {
          items: items,
          customer_name: prompt("Customer name:") || "Guest",
          phone_number: prompt("Phone number (optional):") || "",
          terminal: selectedTerminal,
          payment_method: paymentMethod,
          employee_id: "001",
          employee_name: "QSR Staff",
        };
        break;

      case "delivery":
        endpoint = "/api/transactions/qsr/delivery";
        payload = {
          items: items,
          customer_name: prompt("Customer name:") || "Guest",
          phone_number: prompt("Phone number:") || "555-0123",
          delivery_address: prompt("Delivery address:") || "123 Main St",
          delivery_instructions:
            prompt("Delivery instructions (optional):") || "",
          terminal: selectedTerminal,
          payment_method: paymentMethod,
          employee_id: "001",
          employee_name: "QSR Staff",
        };
        break;

      case "drive_thru":
        endpoint = "/api/transactions/qsr/drive_thru";
        payload = {
          items: items,
          lane_number: 1,
          car_make_model: prompt("Car make/model (optional):") || "",
          terminal: selectedTerminal,
          payment_method: paymentMethod,
          employee_id: "001",
          employee_name: "QSR Staff",
        };
        break;

      // Retail Transaction Types
      case "return_to_gift_card":
        endpoint = "/api/transactions/retail/return_to_gift_card";
        payload = {
          items: items.map((item) => ({ ...item, reason: "customer_request" })),
          original_transaction_id:
            prompt("Original transaction ID:") || Date.now().toString(),
          gift_card_number: prompt("Gift card number:") || "GC" + Date.now(),
          terminal: selectedTerminal,
          employee_id: "001",
          employee_name: "Retail Staff",
        };
        break;

      case "return_without_receipt":
        endpoint = "/api/transactions/retail/return_without_receipt";
        payload = {
          items: items,
          customer_id: prompt("Customer ID (required):") || "123456789",
          id_type: "drivers_license",
          manager_approval: true,
          terminal: selectedTerminal,
          employee_id: "001",
          employee_name: "Manager",
        };
        break;

      case "split_payment":
        endpoint = "/api/transactions/retail/split_payment";
        const totalAmount = cart.reduce(
          (sum, c) => sum + c.unit_price * c.qty,
          0
        );
        const amount1 = parseFloat(
          prompt(
            `Total: $${totalAmount.toFixed(2)}. Enter first payment amount:`
          ) || totalAmount / 2
        );
        const amount2 = totalAmount - amount1;
        payload = {
          items: items,
          payments: [
            { method: "gift_card", amount: amount1, card_number: "GC123456" },
            {
              method: paymentMethod.toLowerCase().replace(" ", "_"),
              amount: amount2,
              last_four: "1234",
            },
          ],
          terminal: selectedTerminal,
          employee_id: "001",
          employee_name: "Retail Staff",
        };
        break;

      // Banking Transaction Types
      case "deposit":
        endpoint = "/api/transactions/banking/deposit";
        const depositAmount = parseFloat(
          prompt("Enter deposit amount:") || "100.00"
        );
        payload = {
          account_number: prompt("Account number:") || "123456789",
          deposit_type: prompt("Deposit type (cash/check):", "cash") || "cash",
          amount: depositAmount,
          customer_id_verified: true,
          terminal: selectedTerminal,
          employee_id: "T001",
          employee_name: "Bank Teller",
        };
        break;

      case "withdrawal":
        endpoint = "/api/transactions/banking/withdrawal";
        const withdrawAmount = parseFloat(
          prompt("Enter withdrawal amount (multiples of $20):") || "100.00"
        );
        payload = {
          account_number: prompt("Account number:") || "123456789",
          amount: withdrawAmount,
          customer_id_verified: true,
          denomination_preference: { twenties: withdrawAmount / 20 },
          terminal: selectedTerminal,
          employee_id: "T001",
          employee_name: "Bank Teller",
        };
        break;

      case "transfer":
        endpoint = "/api/transactions/banking/transfer";
        const transferAmount = parseFloat(
          prompt("Enter transfer amount:") || "500.00"
        );
        payload = {
          from_account: prompt("From account:") || "123456789",
          to_account: prompt("To account:") || "987654321",
          transfer_type:
            prompt("Transfer type (internal/external/wire):", "internal") ||
            "internal",
          amount: transferAmount,
          memo: prompt("Memo (optional):") || "Transfer",
          terminal: selectedTerminal,
          employee_id: "T001",
          employee_name: "Bank Teller",
        };
        break;

      case "balance_inquiry":
        endpoint = "/api/transactions/banking/balance_inquiry";
        payload = {
          account_number: prompt("Account number:") || "123456789",
          inquiry_type: "balance",
          include_pending: true,
          terminal: selectedTerminal,
          employee_id: "T001",
          employee_name: "Bank Teller",
        };
        break;

      default:
        // Standard sale transaction
        break;
    }

    const response = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await response.json();

    if (response.ok) {
      sendResult.textContent = `${transactionType.toUpperCase()} SUCCESS: ${
        data.status || ""
      } (${data.bytes || 0} bytes)`;
      sendResult.className = "alert alert-success";

      // Clear cart after successful transaction (except for balance inquiries)
      if (transactionType !== "balance_inquiry") {
        cart = [];
        discountPercent = 0;
        updateDiscountButtons();
        renderCart();
      }
    } else {
      throw new Error(data.detail || data.message || "Transaction failed");
    }
  } catch (error) {
    console.error("Transaction error:", error);
    sendResult.textContent = `ERROR: ${error.message}`;
    sendResult.className = "alert alert-danger";
  }
}

// Update payment button handlers to support transaction types
btnCash.onclick = () => {
  const txnType = document.querySelector('input[name="txnType"]:checked').value;
  processTransaction("Cash", txnType);
};

btnCredit.onclick = () => {
  const txnType = document.querySelector('input[name="txnType"]:checked').value;
  processTransaction("Credit Card", txnType);
};

btnGift.onclick = () => {
  const txnType = document.querySelector('input[name="txnType"]:checked').value;
  processTransaction("Gift Card", txnType);
};

// Void transaction
btnVoid.onclick = async () => {
  if (!confirm("Are you sure you want to void this transaction?")) return;

  try {
    const response = await fetch("/api/transactions/void", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        original_transaction_id: Date.now().toString(),
        void_reason: "customer_request",
        terminal: terminalSelect.value,
        employee_id: "001",
        manager_override: true,
      }),
    });

    const data = await response.json();
    if (response.ok) {
      sendResult.textContent = `VOID SUCCESS: ${data.status}`;
      sendResult.className = "alert alert-warning";
    } else {
      throw new Error(data.detail || "Void failed");
    }
  } catch (error) {
    sendResult.textContent = `VOID ERROR: ${error.message}`;
    sendResult.className = "alert alert-danger";
  }
};

// Manager override
btnManagerOverride.onclick = () => {
  const managerCode = prompt("Enter manager override code:");
  if (managerCode === "1234") {
    alert("Manager override accepted");
    // Enable special functions or reset limits
  } else {
    alert("Invalid manager code");
  }
};

// Enhanced discount handling for employee discounts
document.addEventListener("DOMContentLoaded", function () {
  // Check for URL parameters (vertical selection from verticals page)
  const urlParams = new URLSearchParams(window.location.search);
  const preSelectedVertical = urlParams.get("vertical");

  if (preSelectedVertical && verticalSelect) {
    // Set the vertical selection after a short delay to ensure options are loaded
    setTimeout(() => {
      const option = Array.from(verticalSelect.options).find(
        (opt) => opt.value.toLowerCase() === preSelectedVertical.toLowerCase()
      );
      if (option) {
        verticalSelect.value = option.value;
        // Trigger change event to load terminals and catalog
        verticalSelect.dispatchEvent(new Event("change"));
        console.log(`Pre-selected vertical: ${preSelectedVertical}`);
      }
    }, 500);
  }

  // Add employee discount button handler
  document.addEventListener("click", function (e) {
    if (
      e.target.classList.contains("btn-discount") &&
      e.target.dataset.discount === "employee"
    ) {
      // Check if we're in employee transaction mode
      const txnType = document.querySelector(
        'input[name="txnType"]:checked'
      ).value;
      if (txnType === "employee") {
        discountPercent = 15; // Standard employee discount
        updateDiscountButtons();
        renderCart();

        e.target.classList.add("active");
        e.target.textContent = "Employee 15%";
      } else {
        alert("Switch to Employee transaction type to apply employee discount");
      }
    }
  });

  // Transaction type change handler
  document.querySelectorAll('input[name="txnType"]').forEach((radio) => {
    radio.addEventListener("change", function () {
      // Reset discounts when switching transaction types
      if (this.value !== "employee") {
        discountPercent = 0;
        updateDiscountButtons();
        renderCart();
      }

      // Update UI based on transaction type
      updateUIForTransactionType(this.value);
    });
  });
});

function updateUIForTransactionType(txnType) {
  const discountButtons = document.querySelectorAll(".btn-discount");
  const paymentButtons = document.querySelectorAll(
    "#btnPayCash, #btnPayCredit, #btnPayGift"
  );

  // Reset all discount buttons
  discountButtons.forEach((btn) => {
    btn.classList.remove("active");
    if (btn.dataset.discount === "employee") {
      btn.textContent = "Emp. Discount";
    }
  });

  // Update payment button text based on transaction type
  paymentButtons.forEach((btn) => {
    const originalText = btn.textContent.replace(
      /^(Return|Exchange|Employee) /,
      ""
    );

    switch (txnType) {
      case "return":
        btn.textContent = `Return ${originalText}`;
        break;
      case "exchange":
        btn.textContent = `Exchange ${originalText}`;
        break;
      case "employee":
        btn.textContent = `Employee ${originalText}`;
        break;
      default:
        btn.textContent = originalText;
    }
  });
}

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
