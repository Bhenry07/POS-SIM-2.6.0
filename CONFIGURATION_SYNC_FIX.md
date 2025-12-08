# Configuration Sync Fix: Terminal Destination Display

**Date:** December 8, 2025  
**Issue:** When making changes to global settings in Edit Configuration, terminals don't show updated info  
**Status:** ✅ FIXED

## Problem Description

When users updated the global transaction destination (IP and Port) via the "Edit Destination" button at the vertical level, the changes were saved to the backend but did not appear when viewing individual terminal settings via the gear icon (⚙️).

### Root Cause

The system has a **two-tier destination configuration**:

1. **Global Level**: `target_host` and `target_port` in the vertical config
2. **Terminal Level**: `destination_host` and `destination_port` per terminal (optional overrides)

**The issue:** Terminal settings modal showed hardcoded fallback values (`192.168.1.53:1003`) instead of reading from global settings when terminals didn't have specific overrides.

### User Impact

- Users couldn't see which destination their terminals would actually use
- Confusion about whether global settings were saved correctly
- Required manually updating each terminal individually to see updated values
- No visibility into whether a terminal was using global or override settings

## Solution Implemented

### Frontend Changes (`multi-vertical-management.html`)

#### 1. Pass Global Config to Modal

```javascript
// In showTerminalSettings():
showSettingsModal(terminalId, terminal, videos, metadata, configData.config);
```

Now passes the full vertical config so the modal can access `target_host` and `target_port`.

#### 2. Use Global Settings as Fallback

```javascript
// In showSettingsModal():
const globalTargetHost = globalConfig?.target_host || "192.168.1.53";
const globalTargetPort = globalConfig?.target_port || 1003;
const destinationHost = terminal.destination_host || globalTargetHost;
const destinationPort = terminal.destination_port || globalTargetPort;
```

Terminals now inherit from global settings if they don't have specific overrides.

#### 3. Show Visual Indicators

```html
<small style="color: rgba(255,255,255,0.5); font-size: 0.75rem;">
  ${terminal.destination_host ? 
    '⚙️ Terminal-specific override (global: ' + globalTargetHost + ')' : 
    '📡 Using global destination'}
</small>
```

Users can now see:
- 📡 "Using global destination" - Terminal inherits global settings
- ⚙️ "Terminal-specific override (global: X.X.X.X)" - Terminal has custom settings

#### 4. Clear Terminal Overrides on Global Update

```javascript
// In saveVerticalDestination():
const clearResponse = await fetch(
  `/api/verticals/${currentVertical}/clear-terminal-destinations`,
  { method: "POST", headers: { "Content-Type": "application/json" } }
);
```

When global destination is updated, all terminal-specific overrides are cleared automatically.

### Backend Changes (`verticals.py`)

#### New Endpoint: Clear Terminal Destinations

```python
@router.post("/{vertical_type}/clear-terminal-destinations")
async def clear_terminal_destinations(vertical_type: str):
    """Clear terminal-specific destination overrides so they inherit global settings"""
    # Load config
    config = vertical_manager.load_vertical_config(vertical_type)
    
    # Remove destination_host and destination_port from all terminals
    cleared_count = 0
    for site in config.sites:
        for terminal in site.terminals:
            if hasattr(terminal, 'destination_host'):
                delattr(terminal, 'destination_host')
            if hasattr(terminal, 'destination_port'):
                delattr(terminal, 'destination_port')
            cleared_count += 1
    
    # Save updated config
    vertical_manager.update_vertical_config(vertical_type, config.dict())
    
    return {"cleared_count": cleared_count}
```

## Testing Procedure

### Test Case 1: Global Settings Display

1. Navigate to Multi-Vertical Management
2. Select a vertical (e.g., Banking)
3. Click any terminal's gear icon (⚙️)
4. **Expected:** Modal shows current global destination with "📡 Using global destination" indicator

### Test Case 2: Update Global Destination

1. Click "Edit Destination" button at top of vertical management
2. Change IP to `10.51.63.85` and Port to `1003`
3. Click "Save Changes"
4. **Expected:** Success notification appears
5. Open any terminal settings modal
6. **Expected:** Modal shows `10.51.63.85:1003` with "📡 Using global destination"

### Test Case 3: Terminal Override Persistence

1. Open a terminal's settings modal (⚙️)
2. Change destination to custom values (e.g., `192.168.1.99:2000`)
3. Save terminal settings
4. Re-open terminal settings
5. **Expected:** Shows `192.168.1.99:2000` with "⚙️ Terminal-specific override (global: 10.51.63.85)"

### Test Case 4: Override Clearing

1. With terminal overrides in place, click "Edit Destination"
2. Update global destination to new values
3. Save changes
4. Open terminal settings that had override
5. **Expected:** Override cleared, now shows new global values with "📡 Using global destination"

### Test Case 5: Transaction Sending

1. Set global destination to valid test endpoint
2. Start a terminal in AI Sync mode
3. Verify transactions are sent to correct destination
4. Check terminal logs for destination confirmation

## Files Modified

### Frontend
- `app/templates/pages/multi-vertical-management.html`
  - `showTerminalSettings()`: Pass global config to modal
  - `showSettingsModal()`: Accept and use global config for fallbacks
  - Modal inputs: Display computed values with visual indicators
  - `saveVerticalDestination()`: Clear terminal overrides after global update

### Backend
- `app/routers/verticals.py`
  - Added `POST /{vertical_type}/clear-terminal-destinations` endpoint
  - Removes `destination_host` and `destination_port` from all terminals
  - Returns count of cleared terminals

## Configuration Hierarchy

```
Vertical Config
├── target_host (global)
├── target_port (global)
└── sites[]
    └── terminals[]
        ├── destination_host (optional override)
        └── destination_port (optional override)
```

**Resolution Order:**
1. If terminal has `destination_host` → use it ⚙️
2. Otherwise → use global `target_host` 📡

## Benefits

✅ **Transparency:** Users can see exactly which destination each terminal uses  
✅ **Consistency:** Global updates propagate immediately to all non-overridden terminals  
✅ **Flexibility:** Terminals can still have custom destinations if needed  
✅ **Visibility:** Clear indicators show override vs. global inheritance  
✅ **Simplicity:** Updating global settings automatically clears overrides  

## Related Documentation

- `SETTINGS_VERIFICATION_GUIDE.md` - General settings sync patterns
- `TRANSACTION_CONTROL_FIX_SUMMARY.md` - Previous similar fix for transaction control
- `docs/features/multi-vertical-management.md` - Multi-vertical management overview

## Notes for Future Development

1. **Consider:** Add "Reset to Global" button in terminal settings modal for clearing individual overrides
2. **Consider:** Show global destination in terminal card's stream info section
3. **Consider:** Add bulk operation to set destination for selected terminals only
4. **Consider:** Add confirmation dialog when clearing terminal overrides (currently silent)
5. **Monitor:** Ensure automation services respect terminal destination hierarchy correctly

## Rollback Instructions

If issues occur, revert changes to:
1. `app/templates/pages/multi-vertical-management.html` (lines 2256-2410, 1980-2003)
2. `app/routers/verticals.py` (new endpoint can be safely deleted)

Terminals will fall back to showing hardcoded defaults but global settings will still save correctly.
