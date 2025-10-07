// Catalog Editor JavaScript

document.addEventListener("DOMContentLoaded", function () {
  loadCatalog();
  setupEventListeners();
});

let currentCatalog = [];
let selectedProducts = new Set();

function setupEventListeners() {
  // Search functionality
  document
    .getElementById("productSearch")
    .addEventListener("input", filterProducts);
  document
    .getElementById("categoryFilter")
    .addEventListener("change", filterProducts);
  document.getElementById("sortBy").addEventListener("change", sortProducts);
}

async function loadCatalog() {
  try {
    const response = await fetch(
      `/api/verticals/${window.verticalType}/catalog`
    );
    if (!response.ok) {
      throw new Error(`Failed to load catalog for ${window.verticalType}`);
    }

    const data = await response.json();
    currentCatalog = data.items || [];

    // Update vertical name
    const verticalName = data.chain_name || window.verticalType;
    document.getElementById(
      "vertical-name"
    ).textContent = `${verticalName} (${window.verticalType.toUpperCase()})`;

    // Populate category filter
    populateCategoryFilter();

    // Render products
    renderProducts(currentCatalog);
  } catch (error) {
    console.error("Error loading catalog:", error);
    showError("Failed to load product catalog");
  }
}

function populateCategoryFilter() {
  const categories = [
    ...new Set(currentCatalog.map((product) => product.category)),
  ];
  const categoryFilter = document.getElementById("categoryFilter");

  // Clear existing options except "All Categories"
  categoryFilter.innerHTML = '<option value="">All Categories</option>';

  // Add unique categories
  categories.forEach((category) => {
    if (category) {
      const option = document.createElement("option");
      option.value = category;
      option.textContent = category.charAt(0).toUpperCase() + category.slice(1);
      categoryFilter.appendChild(option);
    }
  });
}

function renderProducts(products) {
  const tbody = document.getElementById("products-table-body");
  const productCount = document.getElementById("product-count");

  productCount.textContent = products.length;

  if (products.length === 0) {
    tbody.innerHTML = `
            <tr>
                <td colspan="7" class="text-center py-4">
                    <i class="bi bi-inbox display-6 text-muted"></i>
                    <p class="mt-2 text-muted">No products found. Click "Add Product" to get started.</p>
                </td>
            </tr>
        `;
    return;
  }

  tbody.innerHTML = products
    .map(
      (product) => `
        <tr>
            <td>
                <input type="checkbox" class="form-check-input product-checkbox" 
                       value="${product.sku}" onchange="updateSelection()">
            </td>
            <td>
                <span class="font-monospace text-primary">${product.sku}</span>
            </td>
            <td>
                <div class="fw-bold">${product.name}</div>
                ${
                  product.description
                    ? `<small class="text-muted">${product.description}</small>`
                    : ""
                }
            </td>
            <td>
                <span class="fw-bold">$${parseFloat(product.unit_price).toFixed(
                  2
                )}</span>
            </td>
            <td>
                <span class="badge bg-secondary">${product.category}</span>
            </td>
            <td>
                <div class="feature-badges">
                    ${(product.features || "")
                      .split(",")
                      .map((feature) =>
                        feature.trim()
                          ? `<span class="badge badge-sm bg-outline-primary me-1">${feature.trim()}</span>`
                          : ""
                      )
                      .join("")}
                </div>
            </td>
            <td>
                <div class="btn-group btn-group-sm">
                    <button class="btn btn-outline-primary" onclick="editProduct('${
                      product.sku
                    }')" title="Edit">
                        <i class="bi bi-pencil"></i>
                    </button>
                    <button class="btn btn-outline-secondary" onclick="duplicateProduct('${
                      product.sku
                    }')" title="Duplicate">
                        <i class="bi bi-copy"></i>
                    </button>
                    <button class="btn btn-outline-danger" onclick="deleteProduct('${
                      product.sku
                    }')" title="Delete">
                        <i class="bi bi-trash"></i>
                    </button>
                </div>
            </td>
        </tr>
    `
    )
    .join("");
}

function filterProducts() {
  const searchTerm = document
    .getElementById("productSearch")
    .value.toLowerCase();
  const categoryFilter = document.getElementById("categoryFilter").value;

  let filtered = currentCatalog.filter((product) => {
    const matchesSearch =
      !searchTerm ||
      product.name.toLowerCase().includes(searchTerm) ||
      product.sku.toLowerCase().includes(searchTerm) ||
      product.category.toLowerCase().includes(searchTerm);

    const matchesCategory =
      !categoryFilter || product.category === categoryFilter;

    return matchesSearch && matchesCategory;
  });

  renderProducts(filtered);
}

function sortProducts() {
  const sortBy = document.getElementById("sortBy").value;

  const sorted = [...currentCatalog].sort((a, b) => {
    switch (sortBy) {
      case "name":
        return a.name.localeCompare(b.name);
      case "sku":
        return a.sku.localeCompare(b.sku);
      case "price":
        return parseFloat(a.unit_price) - parseFloat(b.unit_price);
      case "category":
        return a.category.localeCompare(b.category);
      default:
        return 0;
    }
  });

  renderProducts(sorted);
}

function addNewProduct() {
  // Clear form
  document.getElementById("productForm").reset();
  document.querySelector(".modal-title").textContent = "Add New Product";

  // Show modal
  const modal = new bootstrap.Modal(document.getElementById("productModal"));
  modal.show();
}

function editProduct(sku) {
  const product = currentCatalog.find((p) => p.sku === sku);
  if (!product) return;

  // Populate form
  document.getElementById("productSku").value = product.sku;
  document.getElementById("productName").value = product.name;
  document.getElementById("productPrice").value = product.unit_price;
  document.getElementById("productCategory").value = product.category;
  document.getElementById("productWeight").value = product.weight || 1.0;
  document.getElementById("productFeatures").value = product.features || "";
  document.getElementById("productDescription").value =
    product.description || "";

  // Update modal title
  document.querySelector(".modal-title").textContent = "Edit Product";

  // Show modal
  const modal = new bootstrap.Modal(document.getElementById("productModal"));
  modal.show();
}

function duplicateProduct(sku) {
  const product = currentCatalog.find((p) => p.sku === sku);
  if (!product) return;

  // Populate form with product data but clear SKU
  document.getElementById("productSku").value = "";
  document.getElementById("productName").value = `${product.name} (Copy)`;
  document.getElementById("productPrice").value = product.unit_price;
  document.getElementById("productCategory").value = product.category;
  document.getElementById("productWeight").value = product.weight || 1.0;
  document.getElementById("productFeatures").value = product.features || "";
  document.getElementById("productDescription").value =
    product.description || "";

  // Update modal title
  document.querySelector(".modal-title").textContent = "Duplicate Product";

  // Show modal
  const modal = new bootstrap.Modal(document.getElementById("productModal"));
  modal.show();
}

async function saveProduct() {
  const form = document.getElementById("productForm");
  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const productData = {
    sku: document.getElementById("productSku").value.trim(),
    name: document.getElementById("productName").value.trim(),
    unit_price: parseFloat(document.getElementById("productPrice").value),
    category: document.getElementById("productCategory").value,
    weight: parseFloat(document.getElementById("productWeight").value) || 1.0,
    features: document.getElementById("productFeatures").value.trim(),
    description: document.getElementById("productDescription").value.trim(),
  };

  try {
    const existingProductIndex = currentCatalog.findIndex(
      (p) => p.sku === productData.sku
    );

    if (existingProductIndex >= 0) {
      // Update existing product
      currentCatalog[existingProductIndex] = productData;
    } else {
      // Add new product
      currentCatalog.push(productData);
    }

    // Save to backend
    await saveCatalogToBackend();

    // Update UI
    populateCategoryFilter();
    renderProducts(currentCatalog);

    // Close modal
    const modal = bootstrap.Modal.getInstance(
      document.getElementById("productModal")
    );
    modal.hide();

    showSuccess(`Product ${productData.name} saved successfully!`);
  } catch (error) {
    console.error("Error saving product:", error);
    showError("Failed to save product");
  }
}

async function deleteProduct(sku) {
  if (!confirm(`Are you sure you want to delete product ${sku}?`)) {
    return;
  }

  try {
    // Remove from catalog
    currentCatalog = currentCatalog.filter((p) => p.sku !== sku);

    // Save to backend
    await saveCatalogToBackend();

    // Update UI
    populateCategoryFilter();
    renderProducts(currentCatalog);

    showSuccess(`Product ${sku} deleted successfully!`);
  } catch (error) {
    console.error("Error deleting product:", error);
    showError("Failed to delete product");
  }
}

function toggleSelectAll() {
  const selectAll = document.getElementById("selectAll");
  const checkboxes = document.querySelectorAll(".product-checkbox");

  checkboxes.forEach((checkbox) => {
    checkbox.checked = selectAll.checked;
  });

  updateSelection();
}

function updateSelection() {
  const checkboxes = document.querySelectorAll(".product-checkbox:checked");
  const deleteBtn = document.getElementById("deleteSelectedBtn");

  selectedProducts = new Set(Array.from(checkboxes).map((cb) => cb.value));

  if (selectedProducts.size > 0) {
    deleteBtn.style.display = "inline-block";
    deleteBtn.textContent = `Delete Selected (${selectedProducts.size})`;
  } else {
    deleteBtn.style.display = "none";
  }
}

async function deleteSelected() {
  if (selectedProducts.size === 0) return;

  if (
    !confirm(
      `Are you sure you want to delete ${selectedProducts.size} selected products?`
    )
  ) {
    return;
  }

  try {
    // Remove selected products
    currentCatalog = currentCatalog.filter((p) => !selectedProducts.has(p.sku));

    // Save to backend
    await saveCatalogToBackend();

    // Update UI
    populateCategoryFilter();
    renderProducts(currentCatalog);
    updateSelection();

    showSuccess(`${selectedProducts.size} products deleted successfully!`);
  } catch (error) {
    console.error("Error deleting products:", error);
    showError("Failed to delete selected products");
  }
}

async function saveCatalogToBackend() {
  const catalogData = {
    vertical_type: window.verticalType,
    items: currentCatalog,
    transaction_patterns: {},
    seasonal_multipliers: {},
  };

  const response = await fetch(
    `/api/verticals/${window.verticalType}/catalog`,
    {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(catalogData),
    }
  );

  if (!response.ok) {
    throw new Error("Failed to save catalog");
  }
}

function refreshCatalog() {
  loadCatalog();
}

function importProducts() {
  alert("Import CSV functionality - Feature coming soon!");
}

function exportProducts() {
  alert("Export CSV functionality - Feature coming soon!");
}

function goBackToVerticals() {
  window.location.href = "/multi-vertical-management";
}

// Utility functions
function showSuccess(message) {
  const toast = document.createElement("div");
  toast.className =
    "toast align-items-center text-white bg-success border-0 position-fixed top-0 end-0 m-3";
  toast.style.zIndex = "9999";
  toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" onclick="this.parentElement.parentElement.remove()"></button>
        </div>
    `;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 5000);
}

function showError(message) {
  const toast = document.createElement("div");
  toast.className =
    "toast align-items-center text-white bg-danger border-0 position-fixed top-0 end-0 m-3";
  toast.style.zIndex = "9999";
  toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" onclick="this.parentElement.parentElement.remove()"></button>
        </div>
    `;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 5000);
}
