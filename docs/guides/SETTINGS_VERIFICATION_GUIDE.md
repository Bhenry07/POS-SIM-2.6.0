# Settings Page Verification Guide

## Purpose

This document outlines the systematic approach to verify that all settings pages properly load, save, and persist configuration values. It serves as a checklist for future development and debugging.

---

## The Problem (Case Study: Transaction Control Settings)

### Issue Summary

Configuration settings were not persisting after save, and the UI showed stale/incorrect values on page reload.

### Root Causes Identified

#### 1. **Duplicate Data Storage Locations**

The application stored the same configuration in multiple places:

- **Root level**: `target_host`, `target_port`, `target_proto`, `message_format`
- **Nested**: `transaction_control.destination.host`, `.port`, `.protocol`, `.format`

**Problem**: These two locations were not kept in sync, causing inconsistencies.

#### 2. **Frontend Loading from Wrong Source**

- Connection tab fields loaded from root-level fields (`currentConfig.target_port`)
- Transaction Control tab fields loaded from nested fields (`transaction_control.destination.port`)
- Backend API sometimes returned one location updated but not the other

#### 3. **Timing Issues in Data Loading**

```javascript
// WRONG: Called before currentConfig was loaded
document.addEventListener("DOMContentLoaded", function () {
  if (currentConfig && currentConfig.transaction_control) {
    loadTransactionControlData(currentConfig.transaction_control);
  }
});

// RIGHT: Called AFTER currentConfig is fetched from API
async function loadVerticalData() {
  const data = await fetch(`/api/verticals/${verticalType}`);
  currentConfig = data.config;

  // NOW load the settings
  if (currentConfig && currentConfig.transaction_control) {
    loadTransactionControlData(currentConfig.transaction_control);
  }
}
```

#### 4. **Backend Not Syncing Fields**

Backend saved data to one location but didn't update the other, causing drift over time.

---

## The Solution

### Frontend Fixes

#### 1. **Prioritize the Authoritative Source**

Always read from `transaction_control.destination` first, fallback to root level:

```javascript
function populateVerticalForm() {
  // Priority: transaction_control.destination > root level
  const tcDest = currentConfig.transaction_control?.destination;

  document.getElementById("hostIp").value =
    tcDest?.host || currentConfig.target_host || "127.0.0.1";
  document.getElementById("port").value =
    tcDest?.port || currentConfig.target_port || 1003;
  document.getElementById("protocol").value = (
    tcDest?.protocol ||
    currentConfig.target_proto ||
    "TCP"
  ).toUpperCase();
  document.getElementById("messageFormat").value = (
    tcDest?.format ||
    currentConfig.message_format ||
    "TEXT"
  ).toUpperCase();
}
```

#### 2. **Sync Both Locations on Save**

When saving, update BOTH locations to maintain backwards compatibility:

```javascript
function saveTransactionControlData() {
  currentConfig.transaction_control.destination = {
    host: document.getElementById("destinationHost").value,
    port: parseInt(document.getElementById("destinationPort").value),
    protocol: document.getElementById("destinationProtocol").value,
    format: document.getElementById("messageFormat").value,
    endpoint: document.getElementById("destinationEndpoint").value,
  };

  // Also sync root-level fields for backwards compatibility
  currentConfig.target_host =
    currentConfig.transaction_control.destination.host;
  currentConfig.target_port =
    currentConfig.transaction_control.destination.port;
  currentConfig.target_proto =
    currentConfig.transaction_control.destination.protocol;
  currentConfig.message_format =
    currentConfig.transaction_control.destination.format;
}
```

#### 3. **Load Settings at the Right Time**

Call settings population functions AFTER config is loaded:

```javascript
async function loadVerticalData() {
  // 1. Fetch config from API
  const response = await fetch(`/api/verticals/${verticalType}`);
  const data = await response.json();
  currentConfig = data.config;

  // 2. Populate all form fields
  populateVerticalForm();
  populateTerminalsTab();
  populateCatalogTab();

  // 3. Load transaction control data NOW (after currentConfig exists)
  if (currentConfig && currentConfig.transaction_control) {
    loadTransactionControlData(currentConfig.transaction_control);
  }

  // 4. Load other specialized data
  if (currentConfig && currentConfig.bad_actors) {
    loadBadActorsData(currentConfig.bad_actors);
  }
}
```

### Backend Fixes

#### Bidirectional Sync in update_vertical_config

```python
def update_vertical_config(self, vertical_type: str, config_data: Dict) -> bool:
    """Update configuration for a vertical"""
    try:
        # Normalize connection fields between top-level and transaction_control.destination
        tc = config_data.get("transaction_control", {})
        dest = tc.get("destination", {}) if tc else {}

        # Sync all connection fields bidirectionally
        # Priority: transaction_control.destination is the source of truth
        if dest:
            # If transaction_control.destination exists, sync FROM it TO root level
            config_data["target_host"] = dest.get("host", config_data.get("target_host", "127.0.0.1"))
            config_data["target_port"] = dest.get("port", config_data.get("target_port", 1003))
            config_data["target_proto"] = dest.get("protocol", config_data.get("target_proto", "TCP"))
            config_data["message_format"] = dest.get("format", config_data.get("message_format", "TEXT"))
        else:
            # If no destination, create it from root level
            dest = {
                "host": config_data.get("target_host", "127.0.0.1"),
                "port": config_data.get("target_port", 1003),
                "protocol": config_data.get("target_proto", "TCP"),
                "format": config_data.get("message_format", "TEXT"),
                "endpoint": "/api/transactions"
            }
            tc["destination"] = dest

        config_data["transaction_control"] = tc

        # Save to disk
        config_path = self.verticals_dir / vertical_type / "config.json"
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, indent=2)

        # Clear cache
        self._config_cache.pop(vertical_type, None)

        return True
    except Exception as e:
        logger.error(f"Error updating vertical config: {e}")
        return False
```

---

## Verification Checklist

Use this checklist for ALL settings pages:

### 1. **Data Flow Verification**

- [ ] **Load Test**: Open the page and verify all fields show correct values from backend
- [ ] **Save Test**: Change values, click save, verify no errors
- [ ] **Persistence Test**: Refresh page, verify changed values are still displayed
- [ ] **API Test**: Use debug panel or API call to verify data is saved to disk correctly

### 2. **Frontend Code Checks**

- [ ] **Loading Timing**: Settings load functions are called AFTER `currentConfig` is set
- [ ] **Field Mapping**: All UI input fields have corresponding config properties
- [ ] **Reading Priority**: Code reads from the authoritative/nested location first
- [ ] **Save Completeness**: Save function captures ALL form field values
- [ ] **Sync Logic**: If duplicate storage exists, both locations are synced on save

### 3. **Backend Code Checks**

- [ ] **API Endpoint**: PUT/POST endpoint exists for saving settings
- [ ] **Cache Clearing**: Config cache is cleared after save
- [ ] **Field Sync**: Duplicate fields are synchronized bidirectionally
- [ ] **Validation**: Input validation exists to prevent invalid data
- [ ] **Error Handling**: Errors are logged and returned to frontend

### 4. **Debug Tools**

- [ ] **Debug Panel**: Implement a togglable debug panel showing saved config
- [ ] **Console Logging**: Add `console.log()` statements for save operations
- [ ] **Backend Logging**: Verify backend logs show successful saves
- [ ] **File Inspection**: Check config.json files directly on disk

---

## Settings Pages to Verify

### High Priority (Core Functionality)

- [x] **Vertical Config Editor - Transaction Control Tab**

  - Status: Fixed (transaction_control.destination fields)
  - File: `app/templates/pages/vertical-config-editor.html`
  - Backend: `app/services/vertical_manager.py::update_vertical_config()`

- [ ] **Vertical Config Editor - Connection Tab**

  - Fields: host, port, protocol, message_format, timestamp
  - File: `app/templates/pages/vertical-config-editor.html`

- [ ] **Vertical Config Editor - Vertical Tab**

  - Fields: chain_name, rtsp_port, avg_transaction_value
  - File: `app/templates/pages/vertical-config-editor.html`

- [ ] **Vertical Config Editor - Bad Actors Tab**
  - Complex nested data structure
  - File: `app/templates/pages/vertical-config-editor.html`

### Medium Priority

- [ ] **Main Settings Page**

  - File: `app/templates/pages/settings.html`
  - Backend: `app/routers/config.py`

- [ ] **Automation Scheduler**

  - File: `app/templates/pages/automation.html`
  - Backend: `app/routers/automation.py`

- [ ] **RTSP Stream Manager**
  - File: `app/templates/pages/rtsp.html`
  - Backend: `app/routers/rtsp.py`

### Lower Priority

- [ ] **Catalog Editor**

  - File: `app/templates/pages/catalog.html`
  - Backend: `app/routers/catalog.py`

- [ ] **Catalog Editor (Per-Vertical)**
  - File: `app/templates/pages/catalog-editor.html`
  - Backend: `app/routers/verticals.py::update_vertical_catalog()`

---

## Testing Scripts

### PowerShell Test Script Template

```powershell
# Test settings save/load cycle
Write-Host "`n=== SETTINGS VERIFICATION TEST ===" -ForegroundColor Yellow

# 1. Load current config
Write-Host "`n1. Loading current config..." -ForegroundColor Cyan
$initial = Invoke-RestMethod -Uri 'http://localhost:8090/api/ENDPOINT' -Method Get
Write-Host "   Current value: $($initial.field_name)"

# 2. Update value
Write-Host "`n2. Updating value..." -ForegroundColor Cyan
$initial.field_name = "test_value"
$body = $initial | ConvertTo-Json -Depth 20 -Compress
Invoke-RestMethod -Uri 'http://localhost:8090/api/ENDPOINT' -Method PUT -Body $body -ContentType 'application/json' | Out-Null

# 3. Wait and reload
Start-Sleep -Seconds 1
Write-Host "`n3. Reloading to verify..." -ForegroundColor Cyan
$final = Invoke-RestMethod -Uri 'http://localhost:8090/api/ENDPOINT' -Method Get

# 4. Verify
if ($final.field_name -eq "test_value") {
    Write-Host "`n✓ SUCCESS: Value persisted!" -ForegroundColor Green
} else {
    Write-Host "`n✗ FAILED: Value did not persist!" -ForegroundColor Red
    Write-Host "   Expected: test_value" -ForegroundColor Red
    Write-Host "   Got: $($final.field_name)" -ForegroundColor Red
}
```

---

## Common Pitfalls

### 1. **Async/Await Issues**

```javascript
// WRONG: Not waiting for config to load
function loadData() {
  fetch("/api/config").then((resp) => (currentConfig = resp.config));
  populateForm(); // currentConfig might still be null!
}

// RIGHT: Wait for promise to resolve
async function loadData() {
  const resp = await fetch("/api/config");
  const data = await resp.json();
  currentConfig = data.config;
  populateForm(); // Now currentConfig is guaranteed to be set
}
```

### 2. **Case Sensitivity**

```javascript
// Backend returns "TCP" but field has "tcp"
config.protocol = "TCP";
document.getElementById("protocol").value = config.protocol.toUpperCase();
```

### 3. **Missing Null Checks**

```javascript
// WRONG: Will throw error if transaction_control is undefined
const port = currentConfig.transaction_control.destination.port;

// RIGHT: Use optional chaining
const port = currentConfig.transaction_control?.destination?.port || 1003;
```

### 4. **Not Clearing Cache**

```python
# Backend must clear cache after save
self._config_cache.pop(vertical_type, None)
```

---

## Future Improvements

### 1. **Eliminate Duplicate Storage**

Long-term goal: Remove root-level fields (`target_host`, `target_port`, etc.) and use only the nested structure.

**Migration plan:**

1. Keep sync logic for backwards compatibility
2. Update all code to read from nested location
3. Add migration script to move old configs
4. Remove root-level fields in a major version update

### 2. **Automated Testing**

Create automated tests that:

- Load each settings page
- Change all field values
- Save and verify persistence
- Check API responses match UI state

### 3. **Configuration Schema Validation**

Use Pydantic models or JSON Schema to:

- Validate config structure on load
- Prevent invalid data from being saved
- Auto-migrate old config formats

### 4. **Real-time Debug Panel**

Enhance debug panel to:

- Show live form values vs. saved values side-by-side
- Highlight fields that have unsaved changes
- Show last save timestamp
- Display config diff before/after save

---

## Contact & Maintenance

**Last Updated**: October 8, 2025  
**Issue Reference**: Transaction Control Settings Not Persisting  
**Files Modified**:

- `app/templates/pages/vertical-config-editor.html`
- `app/services/vertical_manager.py`

**Key Contributors**: This guide was created during troubleshooting session for transaction control settings persistence issue.

---

## Quick Reference

### Debug Commands

```powershell
# Check config on disk
Get-Content "data\verticals\VERTICAL_NAME\config.json" | ConvertFrom-Json | Select-Object field_name

# Test API directly
Invoke-RestMethod -Uri 'http://localhost:8090/api/verticals/VERTICAL_NAME' -Method Get

# Watch backend logs
Get-Content "logs\app.log" -Wait -Tail 50
```

### Common Fix Patterns

1. **Fields not loading**: Check timing - load after config fetch completes
2. **Fields not saving**: Check save function captures all inputs
3. **Values not persisting**: Check backend syncs all duplicate locations
4. **UI shows wrong values**: Check reading from correct config location
