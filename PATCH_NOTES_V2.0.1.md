# POS Simulator V2.0.1 - Patch Notes & Implementation Tracker

**Release Date:** TBD  
**Status:** In Development

## 🔧 Bug Fixes

### Notifications System

- [ ] **CRITICAL**: Additional recipients not receiving emails (only primary works)

  - **Issue**: `health_monitor.py` only sends to `smtp_test_email`, ignores `additional_recipients`
  - **Fix Location**: `app/services/health_monitor.py` - `_send_alert()`, `_send_service_notification()`, `_send_recovery_email()`
  - **Status**: Identified, ready to implement

- [ ] Save & Test buttons styling mismatch with site theme

  - **Issue**: Button styles don't match overall design system
  - **Fix Location**: `app/templates/pages/notifications.html` - CSS for `.btn` and `.btn-group`
  - **Status**: Identified

- [ ] Alert Config text doesn't follow day/night theme rules
  - **Issue**: Text visibility issues in dark/light modes
  - **Fix Location**: `app/templates/pages/notifications.html` - Add dark-theme CSS rules
  - **Status**: Identified

### Dashboard Issues

- [ ] Shows 100% uptime when not accurate

  - **Issue**: Health percentage calculation doesn't reflect actual system status
  - **Fix Location**: `app/static/js/dashboard.js` - `updateDashboardStats()` function
  - **Status**: Needs investigation

- [ ] Filter Category should be "Debug Level"

  - **Issue**: Incorrect dropdown label naming
  - **Fix Location**: Dashboard template (need to locate exact file)
  - **Status**: Needs file location

- [ ] Timeline shows "2.0 errors" but errors not visible

  - **Issue**: No modal/expandable view for error details
  - **Fix Location**: Dashboard error display component
  - **Status**: Needs UI component creation

- [ ] Data display needs better UX for troubleshooting

  - **Issue**: Hard to view and navigate data quickly
  - **Fix Location**: Multiple dashboard components
  - **Status**: Requires UX redesign

- [ ] Active Vertical shows nothing

  - **Issue**: Vertical status detection not working
  - **Fix Location**: `app/static/js/dashboard.js` or backend API
  - **Status**: Needs investigation

- [ ] No RTSP streams listed

  - **Issue**: RTSP stream enumeration failing
  - **Fix Location**: Dashboard RTSP display logic
  - **Status**: Needs investigation

- [ ] No transactions listed
  - **Issue**: Recent transactions query not returning data
  - **Fix Location**: Dashboard transactions display
  - **Status**: Needs investigation

### Debug Page Issues

- [ ] System uptime incorrect (showed 54 minutes when inaccurate)

  - **Issue**: Uptime calculation logic flawed
  - **Fix Location**: `app/templates/pages/debug.html` - `#statUptime` update logic
  - **Status**: Identified

- [ ] Transaction count shows 80 (may be inaccurate)

  - **Issue**: Transaction counting logic needs verification
  - **Fix Location**: Debug stats API endpoint
  - **Status**: Needs verification

- [ ] No warnings listed

  - **Issue**: Warning detection not implemented
  - **Fix Location**: Debug page - warnings component
  - **Status**: Feature missing

- [ ] Errors show "2 errors" but no way to view details
  - **Issue**: No error detail modal/view
  - **Fix Location**: `app/templates/pages/debug.html` - Add modal for error details
  - **Status**: Needs UI component

### Service Status Issues

- [ ] Health Monitoring shows "No Status"

  - **Issue**: Status check not implemented for health monitoring service
  - **Fix Location**: Service status API endpoint
  - **Status**: Feature missing

- [ ] File Watching shows nothing

  - **Issue**: File watchdog status not displayed
  - **Fix Location**: Service status display component
  - **Status**: Feature missing

- [ ] Missing services in status list
  - **Issue**: Should show: Transaction Service, Vertical Manager, Batch Processor, etc.
  - **Fix Location**: Service status enumeration
  - **Status**: Needs service inventory

### Recent Activity Issues

- [ ] No system alerts shown

  - **Issue**: Alert history not implemented
  - **Fix Location**: Recent activity component
  - **Status**: Feature missing

- [ ] No system resources displayed

  - **Issue**: CPU, memory, disk metrics not shown
  - **Fix Location**: System resources monitoring
  - **Status**: Feature missing

- [ ] No log stats displayed

  - **Issue**: Log statistics (errors, warnings, info counts) not shown
  - **Fix Location**: Log statistics component
  - **Status**: Feature missing

- [ ] No file watchdog stats
  - **Issue**: Watchdog activity metrics not displayed
  - **Fix Location**: File watchdog statistics
  - **Status**: Feature missing

## 🏗️ Architectural Improvements

### Code Modularity

- [ ] Reorganize code structure to: `Modules > Module Name > Code`
  - **Current**: Flat structure with mixed concerns
  - **Target**: Modular folder structure for easy navigation
  - **Impact**: All code files
  - **Status**: Planning required

### New Features

- [ ] Create dedicated Service Status Page
  - **Description**: New page listing all modules with online/offline status
  - **Location**: `app/templates/pages/services.html` (exists but needs enhancement)
  - **Status**: Enhancement needed

## 📚 Documentation

- [ ] Update Wiki with V2.0.1 changes
  - **Scope**: All bug fixes, new features, architectural changes
  - **Status**: Not started

## 🎯 Priority Order

### Phase 1: Critical Fixes (Immediate)

1. ✅ Additional recipients email fix
2. ✅ Dashboard health calculation fix
3. ⏳ Debug uptime accuracy (pending verification)
4. ⏳ Service status displays

### Phase 2: UI/UX Improvements (Short-term)

5. ✅ Button styling consistency
6. ✅ Theme-aware text colors
7. Error detail modals
8. Better data display layouts

### Phase 3: New Features (Medium-term)

9. System resources monitoring
10. Log statistics display
11. Warning detection system
12. Service status page enhancement

### Phase 4: Architecture (Long-term)

13. Code modularization
14. Component reorganization
15. Documentation updates

## 📊 Progress Tracker

**Total Items:** 24  
**Completed:** 4  
**In Progress:** 2  
**Not Started:** 18

**Completion Rate:** 17%

## ✅ Completed Changes

### 1. Additional Recipients Email Fix

**File:** `app/services/health_monitor.py`
**Changes:**

- Modified `_send_alert()` method to parse and include additional recipients from config
- Updated `_send_service_notification()` to send to all recipients
- Updated `_send_recovery_email()` to send to all recipients
- Added recipient count logging for better tracking

### 2. Notifications Button Styling

**File:** `app/templates/pages/notifications.html`
**Changes:**

- Updated `.btn-primary` and `.btn-secondary` classes to match site design system
- Removed gradient backgrounds in favor of solid colors matching `action-btn` pattern
- Added proper dark theme support for both button types
- Improved hover states with subtle transforms and shadows

### 3. Alert Config Text Theme Support

**File:** `app/templates/pages/notifications.html`
**Changes:**

- Added `.section-description` CSS class for theme-aware text
- Replaced inline styles with class-based styling
- Added dark theme color rule for proper visibility

### 4. Dashboard Health Calculation Fix

**File:** `app/static/js/dashboard.js`
**Changes:**

- Changed health calculation from config-only check to actual service status
- Now gives full credit (1.0) only when streams are active
- Gives partial credit (0.5) for configured but non-running services
- Changed default health from 100% to 0% when no verticals configured
- More accurately reflects actual system operational status

## 🔍 Pending Investigation

### Debug Page Issues

- **Uptime Calculation:** Appears correct in code but user reported inaccuracy

  - Current implementation uses `time.time() - self.start_time`
  - Start time set on service initialization
  - May need to verify this is being called early enough in app startup

- **Transaction Count:** User reported 80 transactions potentially inaccurate
  - Transactions are counted via `increment_transaction()` called in `transactions.py`
  - Count resets daily at midnight
  - Historical totals preserved across restarts
  - Need to verify transaction API is calling increment correctly

### "Filter Category" Dropdown

- Could not locate this element in dashboard or debug pages
- May have been renamed already
- Need user clarification on where this dropdown is located

---

_Last Updated: November 30, 2025_
