/**
 * Vertical Creation Wizard JavaScript
 * Handles the step-by-step creation of new verticals
 */

// Wizard state
let currentStep = 1;
let totalSteps = 5;
let wizardData = {
  verticalType: '',
  chainName: '',
  baseRtspPort: 8554,
  averageTransaction: 850,
  lineTimestamp: 'EPOCH',
  sites: [],
  connectionSettings: {
    host: '192.168.1.53',
    port: 8554,
    protocol: 'TCP',
    messageFormat: 'TEXT',
    baseFrequency: 30,
    randomization: 20,
    enableControl: true
  }
};

let siteCounter = 0;
let terminalCounter = 0;

// Initialize wizard
document.addEventListener('DOMContentLoaded', function() {
  console.log('Wizard initializing...');
  
  setTimeout(() => {
    // Ensure we start at step 1
    currentStep = 1;
    
    // Reset all steps
    document.querySelectorAll('.step-content').forEach(content => {
      content.classList.remove('active');
    });
    
    // Show step 1
    document.getElementById('step1').classList.add('active');
    
    updateStepDisplay();
    addInitialSite();
    addFormListeners();
    
    console.log('Wizard initialized on step:', currentStep);
  }, 100);
});

/**
 * Select vertical type
 */
function selectVerticalType(type) {
  console.log('Selecting vertical type:', type);
  
  // Remove previous selection
  document.querySelectorAll('.vertical-type-card').forEach(card => {
    card.classList.remove('selected');
  });
  
  // Add selection to clicked card
  const selectedCard = document.querySelector(`[data-type="${type}"]`);
  if (selectedCard) {
    selectedCard.classList.add('selected');
    console.log('Card selected:', selectedCard);
  } else {
    console.error('Card not found for type:', type);
  }
  
  // Store selection
  wizardData.verticalType = type;
  console.log('Wizard data updated:', wizardData);
  
  // Update existing terminal dropdowns with correct options
  updateTerminalTypeDropdowns();
  
  // Enable next button
  updateNextButton();
}

/**
 * Update all terminal type dropdowns based on selected vertical type
 */
function updateTerminalTypeDropdowns() {
  const terminalTypes = {
    banking: ['Teller', 'ATM', 'Manager'],
    qsr: ['Register', 'Drive-Thru', 'Kiosk'],
    retail: ['Checkout', 'Self-Checkout', 'Customer Service']
  };
  
  const types = terminalTypes[wizardData.verticalType] || ['Terminal'];
  const typeOptions = types.map(type => `<option value="${type}">${type}</option>`).join('');
  
  // Update all existing terminal type dropdowns
  document.querySelectorAll('.terminal-type').forEach(dropdown => {
    const currentValue = dropdown.value;
    dropdown.innerHTML = typeOptions;
    
    // Try to maintain the current selection if it exists in the new options
    if (types.includes(currentValue)) {
      dropdown.value = currentValue;
    }
  });
}

/**
 * Move to next step
 */
function nextStep() {
  if (!validateCurrentStep()) {
    return;
  }
  
  if (currentStep < totalSteps) {
    currentStep++;
    updateStepDisplay();
  } else {
    // Final step - create vertical
    createVertical();
  }
}

/**
 * Move to previous step
 */
function previousStep() {
  if (currentStep > 1) {
    currentStep--;
    updateStepDisplay();
  }
}

/**
 * Update step display and navigation
 */
function updateStepDisplay() {
  // Update progress indicators
  document.querySelectorAll('.progress-step').forEach((step, index) => {
    const stepNumber = index + 1;
    step.classList.remove('active', 'completed');
    
    if (stepNumber < currentStep) {
      step.classList.add('completed');
      step.querySelector('.step-indicator').innerHTML = '<i class="bi bi-check"></i>';
    } else if (stepNumber === currentStep) {
      step.classList.add('active');
      step.querySelector('.step-indicator').textContent = stepNumber;
    } else {
      step.querySelector('.step-indicator').textContent = stepNumber;
    }
  });
  
  // Update content visibility
  document.querySelectorAll('.step-content').forEach((content, index) => {
    content.classList.remove('active');
    if (index + 1 === currentStep) {
      content.classList.add('active');
    }
  });
  
  // Update navigation buttons
  const prevBtn = document.getElementById('prevBtn');
  const nextBtn = document.getElementById('nextBtn');
  
  prevBtn.style.display = currentStep > 1 ? 'block' : 'none';
  
  if (currentStep === totalSteps) {
    nextBtn.innerHTML = '<i class="bi bi-check-circle"></i> Create Vertical';
    nextBtn.className = 'btn btn-success';
  } else {
    nextBtn.innerHTML = 'Next <i class="bi bi-arrow-right"></i>';
    nextBtn.className = 'btn btn-primary';
  }
  
  // Update next button state
  updateNextButton();
  
  // Update form data when navigating
  if (currentStep === 5) {
    updateSummary();
  }
}

/**
 * Validate current step
 */
function validateCurrentStep() {
  switch(currentStep) {
    case 1:
      if (!wizardData.verticalType) {
        showToast('Please select a vertical type', 'warning');
        return false;
      }
      break;
      
    case 2:
      const chainName = document.getElementById('chainName').value.trim();
      const baseRtspPort = parseInt(document.getElementById('baseRtspPort').value);
      const averageTransaction = parseFloat(document.getElementById('averageTransaction').value);
      
      if (!chainName) {
        showToast('Please enter a chain/business name', 'warning');
        document.getElementById('chainName').focus();
        return false;
      }
      
      if (!baseRtspPort || baseRtspPort < 1024 || baseRtspPort > 65535) {
        showToast('Please enter a valid RTSP port (1024-65535)', 'warning');
        document.getElementById('baseRtspPort').focus();
        return false;
      }
      
      if (!averageTransaction || averageTransaction <= 0) {
        showToast('Please enter a valid average transaction value', 'warning');
        document.getElementById('averageTransaction').focus();
        return false;
      }
      
      // Store data
      wizardData.chainName = chainName;
      wizardData.baseRtspPort = baseRtspPort;
      wizardData.averageTransaction = averageTransaction;
      wizardData.lineTimestamp = document.getElementById('lineTimestamp').value;
      break;
      
    case 3:
      // Collect sites data
      wizardData.sites = collectSitesData();
      if (wizardData.sites.length === 0) {
        showToast('Please add at least one site with terminals', 'warning');
        return false;
      }
      
      // Check if all sites have at least one terminal
      const sitesWithoutTerminals = wizardData.sites.filter(site => site.terminals.length === 0);
      if (sitesWithoutTerminals.length > 0) {
        showToast('All sites must have at least one terminal', 'warning');
        return false;
      }
      break;
      
    case 4:
      const host = document.getElementById('destinationHost').value.trim();
      const port = parseInt(document.getElementById('destinationPort').value);
      
      if (!host) {
        showToast('Please enter a destination host/IP', 'warning');
        document.getElementById('destinationHost').focus();
        return false;
      }
      
      if (!port || port < 1 || port > 65535) {
        showToast('Please enter a valid port (1-65535)', 'warning');
        document.getElementById('destinationPort').focus();
        return false;
      }
      
      // Store connection settings
      wizardData.connectionSettings = {
        host: host,
        port: port,
        protocol: document.getElementById('protocol').value,
        messageFormat: document.getElementById('messageFormat').value,
        baseFrequency: parseInt(document.getElementById('baseFrequency').value) || 30,
        randomization: parseInt(document.getElementById('randomization').value) || 20,
        enableControl: document.getElementById('enableTransactionControl').checked
      };
      break;
  }
  
  return true;
}

/**
 * Update next button state
 */
function updateNextButton() {
  const nextBtn = document.getElementById('nextBtn');
  let canProceed = false;
  
  switch(currentStep) {
    case 1:
      canProceed = !!wizardData.verticalType;
      break;
    case 2:
      canProceed = document.getElementById('chainName').value.trim() !== '';
      break;
    default:
      canProceed = true;
  }
  
  nextBtn.disabled = !canProceed;
}

/**
 * Add event listeners for form validation
 */
function addFormListeners() {
  // Add input listeners for real-time validation
  const inputs = ['chainName', 'baseRtspPort', 'averageTransaction'];
  inputs.forEach(id => {
    const element = document.getElementById(id);
    if (element) {
      element.addEventListener('input', updateNextButton);
    }
  });
}

/**
 * Add new site
 */
function addNewSite() {
  siteCounter++;
  const siteId = `site_${siteCounter}`;
  
  const siteHtml = `
    <div class="site-card" id="${siteId}">
      <div class="d-flex justify-content-between align-items-center mb-3">
        <h6 class="mb-0">Site ${siteCounter}</h6>
        <button class="btn btn-outline-danger btn-sm" onclick="removeSite('${siteId}')">
          <i class="bi bi-trash"></i>
        </button>
      </div>
      
      <div class="row mb-3">
        <div class="col-md-6">
          <label class="form-label">Site Name *</label>
          <input type="text" class="form-control site-name" placeholder="e.g., Main Branch" required>
        </div>
        <div class="col-md-6">
          <label class="form-label">Site ID *</label>
          <input type="text" class="form-control site-id" placeholder="e.g., FNB001" required>
        </div>
      </div>
      
      <div class="d-flex justify-content-between align-items-center mb-2">
        <h6 class="mb-0">Terminals</h6>
        <button class="btn btn-outline-success btn-sm" onclick="addTerminalToSite('${siteId}')">
          <i class="bi bi-plus"></i> Add Terminal
        </button>
      </div>
      
      <div class="terminal-list" id="${siteId}_terminals">
        <!-- Terminals will be added here -->
      </div>
    </div>
  `;
  
  document.getElementById('sitesContainer').insertAdjacentHTML('beforeend', siteHtml);
  addTerminalToSite(siteId); // Add one terminal by default
}

/**
 * Remove site
 */
function removeSite(siteId) {
  if (document.querySelectorAll('.site-card').length <= 1) {
    showToast('You must have at least one site', 'warning');
    return;
  }
  
  document.getElementById(siteId).remove();
}

/**
 * Add terminal to site
 */
function addTerminalToSite(siteId) {
  terminalCounter++;
  const terminalId = `terminal_${terminalCounter}`;
  
  const terminalTypes = {
    banking: ['Teller', 'ATM', 'Manager'],
    qsr: ['Register', 'Drive-Thru', 'Kiosk'],
    retail: ['Checkout', 'Self-Checkout', 'Customer Service']
  };
  
  const types = terminalTypes[wizardData.verticalType] || ['Terminal'];
  const typeOptions = types.map(type => `<option value="${type}">${type}</option>`).join('');
  
  const terminalHtml = `
    <div class="terminal-item" id="${terminalId}">
      <div class="row flex-grow-1">
        <div class="col-md-4">
          <input type="text" class="form-control form-control-sm terminal-name" placeholder="Terminal Name">
        </div>
        <div class="col-md-3">
          <input type="text" class="form-control form-control-sm terminal-id" placeholder="Terminal ID">
        </div>
        <div class="col-md-3">
          <select class="form-select form-select-sm terminal-type">
            ${typeOptions}
          </select>
        </div>
        <div class="col-md-2 text-end">
          <button class="btn btn-outline-danger btn-sm" onclick="removeTerminal('${terminalId}')">
            <i class="bi bi-trash"></i>
          </button>
        </div>
      </div>
    </div>
  `;
  
  document.getElementById(`${siteId}_terminals`).insertAdjacentHTML('beforeend', terminalHtml);
}

/**
 * Remove terminal
 */
function removeTerminal(terminalId) {
  const terminalElement = document.getElementById(terminalId);
  const terminalsList = terminalElement.parentElement;
  
  if (terminalsList.children.length <= 1) {
    showToast('Each site must have at least one terminal', 'warning');
    return;
  }
  
  terminalElement.remove();
}

/**
 * Add initial site when wizard loads
 */
function addInitialSite() {
  addNewSite();
}

/**
 * Collect sites data from form
 */
function collectSitesData() {
  const sites = [];
  document.querySelectorAll('.site-card').forEach(siteCard => {
    const siteName = siteCard.querySelector('.site-name').value.trim();
    const siteId = siteCard.querySelector('.site-id').value.trim();
    
    if (siteName && siteId) {
      const terminals = [];
      siteCard.querySelectorAll('.terminal-item').forEach(terminalItem => {
        const terminalName = terminalItem.querySelector('.terminal-name').value.trim();
        const terminalId = terminalItem.querySelector('.terminal-id').value.trim();
        const terminalType = terminalItem.querySelector('.terminal-type').value;
        
        if (terminalName && terminalId) {
          terminals.push({
            terminal_name: terminalName,
            terminal_id: terminalId,
            terminal_type: terminalType,
            operator_name: 'System User', // Default operator
            rtsp_url: '', // Will be generated
            video_file: '' // Default empty
          });
        }
      });
      
      if (terminals.length > 0) {
        sites.push({
          site_name: siteName,
          site_id: siteId,
          terminals: terminals
        });
      }
    }
  });
  
  return sites;
}

/**
 * Update summary display
 */
function updateSummary() {
  // Basic information
  document.getElementById('summaryType').textContent = wizardData.verticalType.toUpperCase();
  document.getElementById('summaryChainName').textContent = wizardData.chainName;
  document.getElementById('summaryRtspPort').textContent = wizardData.baseRtspPort;
  document.getElementById('summaryAvgTransaction').textContent = wizardData.averageTransaction;
  
  // Sites and terminals
  const siteCount = wizardData.sites.length;
  const terminalCount = wizardData.sites.reduce((total, site) => total + site.terminals.length, 0);
  
  document.getElementById('summarySiteCount').textContent = siteCount;
  document.getElementById('summaryTerminalCount').textContent = terminalCount;
  
  // Sites list
  const sitesList = wizardData.sites.map(site => 
    `<small>• ${site.site_name} (${site.terminals.length} terminals)</small>`
  ).join('<br>');
  document.getElementById('summarySitesList').innerHTML = sitesList;
  
  // Connection settings
  const conn = wizardData.connectionSettings;
  document.getElementById('summaryDestination').textContent = `${conn.host}:${conn.port}`;
  document.getElementById('summaryProtocol').textContent = conn.protocol;
  document.getElementById('summaryFormat').textContent = conn.messageFormat;
  document.getElementById('summaryFrequency').textContent = conn.baseFrequency;
}

/**
 * Create the vertical
 */
async function createVertical() {
  try {
    showToast('Creating vertical configuration...', 'info');
    
    // Build complete configuration
    const config = {
      vertical_type: wizardData.verticalType,
      chain_name: wizardData.chainName,
      base_rtsp_port: wizardData.baseRtspPort,
      average_transaction_value: wizardData.averageTransaction,
      line_timestamp: wizardData.lineTimestamp,
      sites: wizardData.sites.map((site, siteIndex) => ({
        ...site,
        terminals: site.terminals.map((terminal, terminalIndex) => ({
          ...terminal,
          camera_id: `${site.site_id}_${terminal.terminal_id}`,
          rtsp_port: wizardData.baseRtspPort + (siteIndex * 10) + terminalIndex,
          rtsp_url: `rtsp://127.0.0.1:${wizardData.baseRtspPort + (siteIndex * 10) + terminalIndex}/${wizardData.verticalType}/${site.site_id}_${terminal.terminal_id}`
        }))
      })),
      transaction_control: {
        enabled: wizardData.connectionSettings.enableControl,
        base_frequency: wizardData.connectionSettings.baseFrequency,
        randomization_percentage: wizardData.connectionSettings.randomization,
        destination: {
          host: wizardData.connectionSettings.host,
          port: wizardData.connectionSettings.port,
          protocol: wizardData.connectionSettings.protocol,
          message_format: wizardData.connectionSettings.messageFormat
        }
      },
      transaction_patterns: getDefaultTransactionPatterns(wizardData.verticalType),
      payment_methods: getDefaultPaymentMethods(wizardData.verticalType),
      item_categories: getDefaultItemCategories(wizardData.verticalType),
      peak_hours: getDefaultPeakHours(wizardData.verticalType)
    };
    
    console.log('Creating vertical with config:', config);
    
    // Create the vertical
    const response = await fetch(`/api/verticals/${wizardData.verticalType}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('access_token')}`
      },
      body: JSON.stringify(config)
    });
    
    if (response.ok) {
      showToast('Vertical created successfully!', 'success');
      
      // Redirect to the new vertical's configuration page
      setTimeout(() => {
        window.location.href = `/vertical-config-editor/${wizardData.verticalType}`;
      }, 1500);
    } else {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to create vertical');
    }
    
  } catch (error) {
    console.error('Error creating vertical:', error);
    showToast(`Error creating vertical: ${error.message}`, 'error');
  }
}

/**
 * Reset wizard to step 1
 */
function resetWizard() {
  currentStep = 1;
  wizardData = {
    verticalType: '',
    chainName: '',
    baseRtspPort: 8554,
    averageTransaction: 850,
    lineTimestamp: 'EPOCH',
    sites: [],
    connectionSettings: {
      host: '192.168.1.53',
      port: 8554,
      protocol: 'TCP',
      messageFormat: 'TEXT',
      baseFrequency: 30,
      randomization: 20,
      enableControl: true
    }
  };
  
  // Clear any selections
  document.querySelectorAll('.vertical-type-card').forEach(card => {
    card.classList.remove('selected');
  });
  
  updateStepDisplay();
  console.log('Wizard reset to step 1');
}

/**
 * Cancel wizard
 */
function cancelWizard() {
  if (confirm('Are you sure you want to cancel? All progress will be lost.')) {
    window.location.href = '/dashboard';
  }
}

/**
 * Get default transaction patterns for vertical type
 */
function getDefaultTransactionPatterns(verticalType) {
  const patterns = {
    banking: {
      "Account Inquiry": 30.0,
      "Cash Withdrawal": 40.0,
      "Deposit": 20.0,
      "Transfer": 10.0
    },
    qsr: {
      "Individual Meal": 60.0,
      "Family Meal": 25.0,
      "Large Order": 10.0,
      "Beverage Only": 5.0
    },
    retail: {
      "Small Purchase": 50.0,
      "Medium Purchase": 30.0,
      "Large Purchase": 15.0,
      "Return/Exchange": 5.0
    }
  };
  return patterns[verticalType] || patterns.retail;
}

/**
 * Get default payment methods for vertical type
 */
function getDefaultPaymentMethods(verticalType) {
  const methods = {
    banking: ["credit_card", "cash", "check"],
    qsr: ["credit_card", "cash", "mobile_pay", "gift_card"],
    retail: ["credit_card", "cash", "mobile_pay", "gift_card", "store_credit"]
  };
  return methods[verticalType] || methods.retail;
}

/**
 * Get default item categories for vertical type
 */
function getDefaultItemCategories(verticalType) {
  const categories = {
    banking: ["Cash Services", "Account Services", "Loan Services", "Investment Services"],
    qsr: ["Burgers", "Chicken", "Sides", "Beverages", "Desserts"],
    retail: ["Clothing", "Electronics", "Home & Garden", "Books", "Accessories"]
  };
  return categories[verticalType] || categories.retail;
}

/**
 * Get default peak hours for vertical type
 */
function getDefaultPeakHours(verticalType) {
  const hours = {
    banking: [
      [9, 17], [9, 17], [9, 17], [9, 17], [9, 18]
    ],
    qsr: [
      [11, 13], [17, 19], [11, 13], [17, 19], [11, 13], [17, 19], 
      [11, 13], [17, 19], [11, 13], [17, 20], [11, 14], [17, 20], 
      [12, 14], [17, 19]
    ],
    retail: [
      [10, 21], [10, 21], [10, 21], [10, 21], [10, 22],
      [9, 22], [11, 20]
    ]
  };
  return hours[verticalType] || hours.retail;
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info', title = null) {
  // Use the global toast function if available (but not this function itself!)
  if (typeof window.globalShowToast === 'function') {
    window.globalShowToast(message, type, title);
  } else if (typeof toastr !== 'undefined') {
    // Use toastr if available
    toastr[type](message, title);
  } else {
    // Fallback to console and alert
    console.log(`${type.toUpperCase()}: ${message}`);
    if (type === 'error' || type === 'warning') {
      alert(`${type.toUpperCase()}: ${message}`);
    }
  }
}