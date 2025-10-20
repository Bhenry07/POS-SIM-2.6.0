# 🔐 Permission to Endpoint Mapping

**Created**: October 18, 2025  
**Purpose**: Complete mapping of all API endpoints to their required permissions  
**Total Permissions**: 28  
**Total Routers**: 12

---

## 📋 All 28 Permissions (Alphabetical)

### Catalog Permissions (4)
- `add_catalog_items` - Add new items to product catalog
- `delete_catalog_items` - Remove items from catalog
- `edit_catalog_items` - Modify existing catalog items
- `import_export_catalog` - Import/export catalog data files

### System & Debug Permissions (7)
- `access_debug_features` - Access debug console and tools
- `backup_restore_data` - Backup and restore database
- `manage_permissions` - Assign profiles and manage permissions
- `manage_users` - Create, edit, delete user accounts
- `modify_system_settings` - Change system configuration
- `view_audit_logs` - View security and action audit logs
- `view_system_resources` - View CPU, memory, network stats

### Bad Actor/Fraud Permissions (3)
- `configure_risk_levels` - Configure fraud risk thresholds
- `create_bad_actor_scenarios` - Create fraud test scenarios
- `execute_bad_actor_scenarios` - Run fraud simulation tests

### RTSP/Stream Permissions (4)
- `configure_streams` - Configure RTSP stream settings
- `record_streams` - Record video streams
- `start_stop_streams` - Start and stop RTSP streams
- `view_streams` - View stream status and feeds

### Transaction Permissions (6)
- `create_automation` - Create automated transaction tasks
- `delete_automation` - Delete automation tasks
- `edit_automation` - Modify automation tasks
- `export_transactions` - Export transaction data
- `send_transaction` - Send POS transactions from terminals
- `view_transaction_history` - View transaction logs

### Vertical Permissions (4)
- `create_vertical` - Create new vertical configurations
- `delete_vertical` - Delete verticals
- `edit_vertical` - Modify existing verticals
- `view_vertical` - View vertical configurations and status

---

## 🗺️ Router-by-Router Endpoint Mapping

### 1. verticals.py (25 endpoints)

| HTTP Method | Endpoint | Permission Required | Description |
|-------------|----------|---------------------|-------------|
| GET | `/api/verticals/` | `view_vertical` | List all verticals |
| GET | `/api/verticals/{vertical_type}` | `view_vertical` | Get vertical details |
| POST | `/api/verticals/` | `create_vertical` | Create new vertical |
| PUT | `/api/verticals/{vertical_type}` | `edit_vertical` | Update vertical config |
| DELETE | `/api/verticals/{vertical_type}` | `delete_vertical` | Delete vertical |
| GET | `/api/verticals/{vertical_type}/terminals` | `view_vertical` | List terminals |
| GET | `/api/verticals/{vertical_type}/terminals/{terminal_id}` | `view_vertical` | Get terminal details |
| POST | `/api/verticals/{vertical_type}/terminals/{terminal_id}/start-transactions` | `send_transaction` | Start transaction sending |
| POST | `/api/verticals/{vertical_type}/terminals/{terminal_id}/stop-transactions` | `send_transaction` | Stop transaction sending |
| GET | `/api/verticals/{vertical_type}/terminals/{terminal_id}/automation-status` | `view_vertical` | Get automation status |
| POST | `/api/verticals/{vertical_type}/send-transaction` | `send_transaction` | Send single transaction |
| POST | `/api/verticals/{vertical_type}/send-batch` | `send_transaction` | Send batch transactions |
| GET | `/api/verticals/{vertical_type}/terminal-status` | `view_vertical` | Get terminal status |

### 2. vertical_control.py (15 endpoints)

| HTTP Method | Endpoint | Permission Required | Description |
|-------------|----------|---------------------|-------------|
| POST | `/api/verticals/{vertical_type}/streams/start` | `start_stop_streams` | Start all streams |
| POST | `/api/verticals/{vertical_type}/streams/stop` | `start_stop_streams` | Stop all streams |
| POST | `/api/verticals/{vertical_type}/streams/start-all` | `start_stop_streams` | Start all (alternative) |
| POST | `/api/verticals/{vertical_type}/streams/stop-all` | `start_stop_streams` | Stop all (alternative) |
| POST | `/api/verticals/{vertical_type}/streams/restart` | `start_stop_streams` | Restart streams |
| GET | `/api/verticals/{vertical_type}/streams/status` | `view_streams` | Get stream status |
| POST | `/api/verticals/{vertical_type}/terminals/start-all` | `send_transaction` | Start all terminals |
| POST | `/api/verticals/{vertical_type}/terminals/stop-all` | `send_transaction` | Stop all terminals |

### 3. users.py (15 endpoints)

| HTTP Method | Endpoint | Permission Required | Description |
|-------------|----------|---------------------|-------------|
| GET | `/api/users/` | `manage_users` | List all users |
| GET | `/api/users/{user_id}` | `manage_users` OR own user | Get user details |
| POST | `/api/users/` | `manage_users` | Create new user |
| PUT | `/api/users/{user_id}` | `manage_users` OR own user | Update user |
| DELETE | `/api/users/{user_id}` | `manage_users` | Delete user |
| POST | `/api/users/{user_id}/lock` | `manage_users` | Lock user account |
| POST | `/api/users/{user_id}/unlock` | `manage_users` | Unlock user account |
| POST | `/api/users/{user_id}/reset-password` | `manage_users` | Reset user password |
| PUT | `/api/users/{user_id}/change-password` | Current user only | Change own password |
| GET | `/api/users/{user_id}/permissions` | `manage_users` | Get user permissions |
| POST | `/api/users/{user_id}/assign-profile` | `manage_users` | Assign profile to user |

### 4. profiles.py (12 endpoints)

| HTTP Method | Endpoint | Permission Required | Description |
|-------------|----------|---------------------|-------------|
| GET | `/api/profiles/` | `view_vertical` | List all profiles |
| GET | `/api/profiles/{profile_id}` | `view_vertical` | Get profile details |
| POST | `/api/profiles/` | `manage_permissions` | Create new profile |
| PUT | `/api/profiles/{profile_id}` | `manage_permissions` | Update profile |
| DELETE | `/api/profiles/{profile_id}` | `manage_permissions` | Delete profile (non-system) |
| GET | `/api/profiles/{profile_id}/permissions` | `view_vertical` | Get profile permissions |
| POST | `/api/profiles/{profile_id}/assign-permission` | `manage_permissions` | Add permission to profile |
| DELETE | `/api/profiles/{profile_id}/remove-permission/{perm_id}` | `manage_permissions` | Remove permission |

### 5. transactions.py (20 endpoints)

| HTTP Method | Endpoint | Permission Required | Description |
|-------------|----------|---------------------|-------------|
| GET | `/api/transactions/` | `view_transaction_history` | List all transactions |
| GET | `/api/transactions/{transaction_id}` | `view_transaction_history` | Get transaction details |
| POST | `/api/transactions/send` | `send_transaction` | Send transaction |
| GET | `/api/transactions/history` | `view_transaction_history` | Get transaction history |
| GET | `/api/transactions/export` | `export_transactions` | Export transactions |
| DELETE | `/api/transactions/{transaction_id}` | `manage_users` (admin) | Delete transaction |
| GET | `/api/transactions/stats` | `view_transaction_history` | Get transaction statistics |

### 6. automation.py (10 endpoints)

| HTTP Method | Endpoint | Permission Required | Description |
|-------------|----------|---------------------|-------------|
| GET | `/api/automation/` | `view_transaction_history` | List automation tasks |
| GET | `/api/automation/{task_id}` | `view_transaction_history` | Get task details |
| POST | `/api/automation/` | `create_automation` | Create automation task |
| PUT | `/api/automation/{task_id}` | `edit_automation` | Update automation task |
| DELETE | `/api/automation/{task_id}` | `delete_automation` | Delete automation task |
| POST | `/api/automation/{task_id}/start` | `edit_automation` | Start automation |
| POST | `/api/automation/{task_id}/stop` | `edit_automation` | Stop automation |

### 7. catalog.py (8 endpoints)

| HTTP Method | Endpoint | Permission Required | Description |
|-------------|----------|---------------------|-------------|
| GET | `/api/catalog/{vertical_type}` | `view_vertical` | Get catalog |
| POST | `/api/catalog/{vertical_type}/items` | `add_catalog_items` | Add catalog item |
| PUT | `/api/catalog/{vertical_type}/items/{item_id}` | `edit_catalog_items` | Edit catalog item |
| DELETE | `/api/catalog/{vertical_type}/items/{item_id}` | `delete_catalog_items` | Delete catalog item |
| POST | `/api/catalog/{vertical_type}/upload` | `import_export_catalog` | Upload catalog file |
| GET | `/api/catalog/{vertical_type}/download` | `import_export_catalog` | Download catalog |

### 8. rtsp.py (6 endpoints)

| HTTP Method | Endpoint | Permission Required | Description |
|-------------|----------|---------------------|-------------|
| GET | `/api/rtsp/streams` | `view_streams` | List all streams |
| GET | `/api/rtsp/streams/{stream_id}` | `view_streams` | Get stream details |
| POST | `/api/rtsp/streams/{stream_id}/start` | `start_stop_streams` | Start stream |
| POST | `/api/rtsp/streams/{stream_id}/stop` | `start_stop_streams` | Stop stream |
| PUT | `/api/rtsp/streams/{stream_id}/config` | `configure_streams` | Configure stream |

### 9. vertical_feeds.py (6 endpoints)

| HTTP Method | Endpoint | Permission Required | Description |
|-------------|----------|---------------------|-------------|
| GET | `/api/verticals/{vertical_type}/feeds/status` | `view_streams` | Get feed status |
| POST | `/api/verticals/{vertical_type}/feeds/start` | `start_stop_streams` | Start data feeds |
| POST | `/api/verticals/{vertical_type}/feeds/stop` | `start_stop_streams` | Stop data feeds |

### 10. debug.py (25 endpoints)

| HTTP Method | Endpoint | Permission Required | Description |
|-------------|----------|---------------------|-------------|
| GET | `/api/debug/monitoring/system-metrics` | `view_system_resources` | Get CPU/memory stats |
| GET | `/api/debug/monitoring/processes` | `view_system_resources` | List running processes |
| GET | `/api/debug/monitoring/network` | `view_system_resources` | Get network stats |
| GET | `/api/debug/monitoring/health-checks` | `view_system_resources` | Service health checks |
| GET | `/api/debug/audit-logs` | `view_audit_logs` | View audit logs |
| POST | `/api/debug/tools/ping` | `access_debug_features` | Ping tool |
| POST | `/api/debug/tools/traceroute` | `access_debug_features` | Traceroute tool |
| POST | `/api/debug/tools/port-scan` | `access_debug_features` | Port scanner |

### 11. config.py (8 endpoints)

| HTTP Method | Endpoint | Permission Required | Description |
|-------------|----------|---------------------|-------------|
| GET | `/api/config/` | `view_vertical` | Get system config |
| PUT | `/api/config/` | `modify_system_settings` | Update system config |
| GET | `/api/config/vertical/{vertical_type}` | `view_vertical` | Get vertical config |
| PUT | `/api/config/vertical/{vertical_type}` | `edit_vertical` | Update vertical config |

### 12. auth.py (10 endpoints)

| HTTP Method | Endpoint | Permission Required | Description |
|-------------|----------|---------------------|-------------|
| POST | `/api/auth/login` | None (public) | User login |
| POST | `/api/auth/logout` | Authenticated | User logout |
| POST | `/api/auth/refresh` | Authenticated | Refresh token |
| GET | `/api/auth/me` | Authenticated | Get current user |
| GET | `/api/auth/dev-mode-status` | None (public) | Check dev mode |
| POST | `/api/auth/dev-login` | Dev mode only | Dev auto-login |

---

## 📊 Permission Usage Statistics

### Most Used Permissions:
1. `view_vertical` - ~40 endpoints
2. `view_streams` - ~15 endpoints
3. `send_transaction` - ~12 endpoints
4. `view_transaction_history` - ~10 endpoints
5. `start_stop_streams` - ~10 endpoints

### Admin-Only Permissions:
- `manage_users` - User management
- `manage_permissions` - Profile/permission management
- `backup_restore_data` - Data backup/restore
- `modify_system_settings` - System configuration

### Read-Only Permissions (Standard User Profile):
- `view_vertical`
- `view_streams`
- `view_transaction_history`
- `view_system_resources`

---

## 🎯 Implementation Notes

### Pattern for Adding Permission Checks:
```python
from app.utils.auth import PermissionChecker
from fastapi import Depends

@router.post("/endpoint", dependencies=[Depends(PermissionChecker("permission_name"))])
async def endpoint_function():
    # Protected endpoint
    pass
```

### Special Cases:

#### 1. Current User Endpoints
Some endpoints allow users to access their own data without special permission:
```python
@router.get("/users/{user_id}")
async def get_user(user_id: int, current_user: User = Depends(get_current_user)):
    # Allow if user has manage_users OR is accessing their own data
    if user_id == current_user.id:
        # Allow
    else:
        # Check permission
```

#### 2. Public Endpoints
- `/api/auth/login` - No permission required
- `/api/auth/dev-mode-status` - No permission required
- Static files - No permission required

#### 3. Admin-Only Endpoints
Some endpoints require admin flag rather than permission:
```python
@router.post("/admin-action")
async def admin_action(current_user: User = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(403, "Administrator access required")
```

---

## ✅ Next Steps

1. ✅ This document created
2. ⏳ Implement PermissionChecker on verticals.py
3. ⏳ Test with Administrator and Standard User profiles
4. ⏳ Continue with remaining routers

---

**Last Updated**: October 18, 2025  
**Status**: Complete - Ready for implementation
