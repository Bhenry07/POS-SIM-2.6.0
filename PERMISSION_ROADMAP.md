# 🔐 Permission System - Complete Implementation Roadmap

**Created**: October 18, 2025  
**Duration**: 2-3 weeks  
**Complexity**: Medium  
**Impact**: Critical Security Fix

---

## 📊 Executive Summary

### What We're Building
A comprehensive permission enforcement system that:
1. **Protects 100+ API endpoints** with role-based access control
2. **Hides/disables UI controls** based on user permissions  
3. **Provides clear feedback** when permissions are denied
4. **Supports 4 profile types** with 28 granular permissions

### Why It's Important
- 🔴 **Security**: Currently ANY authenticated user can do ANYTHING
- 🔴 **Compliance**: RBAC is required for enterprise deployments
- 🟢 **UX**: Users only see what they can actually use
- 🟢 **Trust**: Proper access control increases customer confidence

---

## 🎯 The 28 Permissions (By Category)

### Verticals (4 permissions)
```
view_vertical          - View vertical configurations and status
create_vertical        - Create new verticals
edit_vertical          - Modify existing verticals
delete_vertical        - Delete verticals
```

### Transactions (6 permissions)
```
send_transaction              - Send transactions from terminals
create_automation             - Create automated transaction tasks
edit_automation               - Modify automation tasks
delete_automation             - Delete automation tasks
view_transaction_history      - View transaction logs
export_transactions           - Export transaction data
```

### RTSP/Streams (4 permissions)
```
view_streams           - View stream status and feeds
start_stop_streams     - Start/stop RTSP streams
configure_streams      - Configure stream settings
record_streams         - Record video streams
```

### Catalog (4 permissions)
```
add_catalog_items      - Add items to product catalog
edit_catalog_items     - Edit catalog items
delete_catalog_items   - Delete catalog items
import_export_catalog  - Import/export catalog data
```

### Bad Actors/Fraud (3 permissions)
```
create_bad_actor_scenarios    - Create fraud scenarios
execute_bad_actor_scenarios   - Execute fraud tests
configure_risk_levels         - Configure risk thresholds
```

### System & Admin (7 permissions)
```
view_system_resources     - View CPU, memory, network stats
modify_system_settings    - Change system configuration
access_debug_features     - Access debug console
view_audit_logs          - View security audit logs
manage_users             - Create/edit/delete users
manage_permissions       - Assign profiles and permissions
backup_restore_data      - Backup and restore database
```

---

## 👥 The 8 Default Profiles

| Profile | Permissions | Use Case |
|---------|-------------|----------|
| **IT Admin** | 28 (all) | Full system administration |
| **Store Manager** | 18 | Store operations, monitoring, management |
| **Maintainer** | 16 | System maintenance, configuration |
| **Terminal Manager** | 12 | POS operations, catalog management |
| **Investigator** | 10 | Historical data, exports, evidence |
| **Guard** | 5 | Live monitoring, security |
| **Gallagher Integration** | 3 | External system integration |
| **Guest** | 4 | Read-only access for auditors |

---

## 📋 Implementation Phases

### 🔴 Phase 1: Foundation (Days 1-2)
**Goal**: Establish the pattern and prove it works

#### Task 1.1: Permission Mapping Document (2 hours)
Create `docs/PERMISSION_MAPPING.md`:
```markdown
# Endpoint → Permission Mapping

## Verticals Router
GET    /api/verticals/                → view_vertical
POST   /api/verticals/                → create_vertical
PUT    /api/verticals/{type}          → edit_vertical
DELETE /api/verticals/{type}          → delete_vertical
GET    /api/verticals/{type}/terminals → view_vertical
POST   /api/verticals/{type}/streams/start → start_stop_streams
...
```

**Deliverable**: Complete mapping of all endpoints to permissions

#### Task 1.2: Implement verticals.py (3-4 hours)
```python
# BEFORE (Insecure)
@router.post("/")
async def create_vertical(payload: Dict):
    return vertical_manager.create_new_vertical(payload)

# AFTER (Secure)
from app.utils.auth import PermissionChecker
from fastapi import Depends

@router.post("/", dependencies=[Depends(PermissionChecker("create_vertical"))])
async def create_vertical(payload: Dict):
    return vertical_manager.create_new_vertical(payload)
```

**Endpoints to secure**: ~25
- GET / → view_vertical
- POST / → create_vertical
- PUT /{type} → edit_vertical
- DELETE /{type} → delete_vertical
- All terminal endpoints → send_transaction
- All stream endpoints → start_stop_streams

**Deliverable**: Fully secured verticals.py

#### Task 1.3: Create Test Users (2 hours)
```python
# scripts/create_test_users.py
users = [
    {"username": "admin_test", "profile": "IT Admin Profile"},
    {"username": "manager_test", "profile": "Store Manager Profile"},
    {"username": "guard_test", "profile": "Guard Profile"},
    {"username": "guest_test", "profile": "Guest Profile"},
]
```

**Deliverable**: 4 test users for validation

---

### 🔴 Phase 2: Critical Routers (Days 3-5)
**Goal**: Secure the most sensitive endpoints

#### Router Priority:
1. **vertical_control.py** (2-3 hours)
   - Stream start/stop → start_stop_streams
   - Bulk operations → start_stop_streams + view_vertical
   - ~15 endpoints

2. **users.py** (3-4 hours)
   - User CRUD → manage_users
   - Password changes → manage_users OR current_user
   - Account management → manage_users
   - ~15 endpoints

3. **profiles.py** (2-3 hours)
   - Profile CRUD → manage_permissions
   - Permission assignment → manage_permissions
   - System profile protection → is_admin check
   - ~12 endpoints

**Deliverable**: Core security-critical features protected

---

### 🟠 Phase 3: High-Priority Routers (Days 6-8)
**Goal**: Secure transaction and monitoring

#### Routers:
1. **transactions.py** (4-5 hours)
   - Send transactions → send_transaction
   - View history → view_transaction_history
   - Export → export_transactions
   - ~20 endpoints

2. **debug.py** (4-5 hours)
   - System monitoring → view_system_resources
   - Network tools → access_debug_features
   - Health checks → view_system_resources
   - ~25 endpoints

**Deliverable**: Major operational features protected

---

### 🟡 Phase 4: Remaining Routers (Days 9-10)
**Goal**: Complete API coverage

#### Routers:
- **auth.py** (2 hours) - 10 endpoints
  - Most are public (login, register)
  - Protect user info endpoints → current_user
  
- **automation.py** (2 hours) - 10 endpoints
  - Create/edit/delete → create/edit/delete_automation
  - View → view_transaction_history

- **catalog.py** (1-2 hours) - 8 endpoints
  - CRUD operations → add/edit/delete_catalog_items
  - Import/export → import_export_catalog

- **config.py** (1-2 hours) - 8 endpoints
  - View config → view_vertical
  - Modify config → modify_system_settings

- **rtsp.py** (1 hour) - 6 endpoints
  - View streams → view_streams
  - Manage streams → configure_streams

- **vertical_feeds.py** (1 hour) - 6 endpoints
  - Start/stop feeds → start_stop_streams
  - View feed status → view_streams

**Deliverable**: 100% API endpoint protection

---

### 🟢 Phase 5: Frontend Implementation (Days 11-15)
**Goal**: Permission-aware user interface

#### Task 5.1: Permission Helper (4 hours)
Create `app/static/js/permissions.js`:

```javascript
// Permission management for frontend
class PermissionManager {
    constructor() {
        this.permissions = [];
        this.profile = null;
    }

    async init() {
        const response = await fetch('/api/auth/me');
        const data = await response.json();
        this.permissions = data.permissions || [];
        this.profile = data.profile;
        this.applyPermissions();
    }

    has(permission) {
        return this.permissions.includes(permission);
    }

    applyPermissions() {
        // Hide elements without permission
        document.querySelectorAll('[data-requires-permission]').forEach(el => {
            const required = el.dataset.requiresPermission;
            if (!this.has(required)) {
                if (el.dataset.permissionBehavior === 'hide') {
                    el.style.display = 'none';
                } else {
                    el.disabled = true;
                    el.classList.add('permission-disabled');
                    el.title = `Requires: ${required}`;
                }
            }
        });
    }
}

// Initialize on page load
const permissions = new PermissionManager();
document.addEventListener('DOMContentLoaded', () => permissions.init());
```

#### Task 5.2: Update Templates (16-20 hours)
**Templates to update**: 15+ HTML files

Example transformation:
```html
<!-- BEFORE -->
<button class="btn-primary" onclick="createVertical()">
    Create Vertical
</button>

<!-- AFTER -->
<button class="btn-primary" 
        onclick="createVertical()"
        data-requires-permission="create_vertical"
        data-permission-behavior="disable">
    Create Vertical
</button>
```

**Pages to update**:
- dashboard.html (4 hours)
- verticals.html (3 hours)
- users.html (3 hours)
- rtsp.html (2 hours)
- automation.html (2 hours)
- catalog.html (2 hours)
- debug.html (3 hours)
- Other pages (3 hours)

#### Task 5.3: Add Role Indicator (2 hours)
```html
<!-- Add to base.html header -->
<div class="user-role-badge">
    <i class="bi bi-person-badge"></i>
    <span id="currentProfile">Loading...</span>
</div>

<script>
fetch('/api/auth/me').then(r => r.json()).then(data => {
    document.getElementById('currentProfile').textContent = data.profile;
});
</script>
```

**Deliverable**: Full UI permission enforcement

---

### ✅ Phase 6: Testing & Documentation (Days 16-18)
**Goal**: Verify, document, and ship

#### Task 6.1: Comprehensive Testing (8 hours)
**Test Matrix**:

| User Profile | Test Scenario | Expected Result |
|--------------|---------------|-----------------|
| Guest | Try to create vertical | 403 Forbidden |
| Guest | Try to delete user | 403 Forbidden |
| Guard | View streams | ✅ Success |
| Guard | Start streams | 403 Forbidden |
| Store Manager | Create vertical | ✅ Success |
| Store Manager | Delete user | 403 Forbidden |
| IT Admin | Any action | ✅ Success |

**Create automated tests**:
```python
# tests/test_permissions.py
async def test_guest_cannot_create_vertical():
    response = await client.post(
        "/api/verticals/",
        headers=guest_auth_headers
    )
    assert response.status_code == 403
```

#### Task 6.2: Documentation (4 hours)
**Documents to create**:
1. `docs/admin/PERMISSION_GUIDE.md` - For administrators
2. `docs/developer/PERMISSION_DEVELOPMENT.md` - For developers
3. API documentation updates
4. User guide updates

#### Task 6.3: Security Audit (4 hours)
**Checklist**:
- [ ] All endpoints have permission checks
- [ ] No permission bypasses
- [ ] Error messages don't leak sensitive info
- [ ] Admin-only actions properly protected
- [ ] Frontend matches backend permissions
- [ ] Test users can't escalate privileges
- [ ] Audit logs capture permission denials

**Deliverable**: Production-ready permission system

---

## 🛠️ Implementation Tools & Helpers

### Quick Reference: Adding Permission to Endpoint

```python
# Step 1: Import dependencies
from app.utils.auth import PermissionChecker
from fastapi import Depends

# Step 2: Add to decorator
@router.post("/", dependencies=[Depends(PermissionChecker("permission_name"))])

# Step 3: Update docstring
"""
Create new vertical
Requires: create_vertical permission
"""
```

### Template for Frontend Permission

```html
<!-- Button that disables -->
<button data-requires-permission="create_vertical"
        data-permission-behavior="disable">
    Create Vertical
</button>

<!-- Button that hides -->
<button data-requires-permission="delete_vertical"
        data-permission-behavior="hide">
    Delete
</button>

<!-- Form that hides -->
<form data-requires-permission="edit_catalog">
    <!-- form fields -->
</form>
```

---

## 📊 Progress Tracking

### Week 1 Goals
- [ ] Permission mapping document complete
- [ ] verticals.py secured
- [ ] Test users created
- [ ] vertical_control.py secured
- [ ] users.py secured
- [ ] profiles.py secured

### Week 2 Goals
- [ ] transactions.py secured
- [ ] debug.py secured
- [ ] All remaining routers secured
- [ ] Permission helper JS created
- [ ] 50% of templates updated

### Week 3 Goals
- [ ] 100% of templates updated
- [ ] Role indicator added
- [ ] All tests passing
- [ ] Documentation complete
- [ ] Security audit passed

---

## 🚀 Getting Started Right Now

### Step 1: Create Permission Mapping (30 min)
I'll create a document mapping all endpoints to permissions.

### Step 2: Implement First Router (2-3 hours)
We'll start with `verticals.py` as proof of concept.

### Step 3: Test with Different Profiles (30 min)
Verify it works before scaling to other routers.

### Step 4: Rinse and Repeat
Apply the same pattern to remaining routers.

---

## 💡 Key Success Factors

1. **One Router at a Time**: Don't try to do everything at once
2. **Test Frequently**: After each router, test with different profiles
3. **Document as You Go**: Update mapping document with findings
4. **Use Consistent Patterns**: Copy-paste and modify, don't reinvent
5. **Get Feedback Early**: Show me completed routers for review

---

## ❓ Common Questions

**Q: What if an endpoint needs multiple permissions?**
A: Use `check_permission` in the function body for OR logic:
```python
@router.post("/special-action")
async def special_action(current_user: User = Depends(get_current_user), db = Depends(get_db)):
    perms = await get_user_permissions(current_user.id, db)
    if "permission_a" not in perms and "permission_b" not in perms:
        raise HTTPException(403, "Requires either permission_a or permission_b")
```

**Q: What about admin-only actions?**
A: Check the `is_admin` flag:
```python
@router.post("/admin-action")
async def admin_action(current_user: User = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(403, "Administrator access required")
```

**Q: How do I test locally?**
A: Use the test users with different profiles and try various actions.

---

## 📞 Ready to Start?

I'm ready to:
1. ✅ Create the permission mapping document
2. ✅ Implement `verticals.py` with full permission checks
3. ✅ Create test users for validation
4. ✅ Guide you through the remaining routers

**Just say the word and we'll begin!** 🚀
