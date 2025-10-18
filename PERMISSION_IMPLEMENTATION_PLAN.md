# 🔐 Permission Implementation Master Plan

**Created**: October 18, 2025  
**Goal**: Implement comprehensive permission enforcement across the entire application  
**Timeline**: 2-3 weeks (phased approach)  
**Status**: 📋 PLANNING

---

## 📊 Project Overview

### Current State
- ✅ **Database models**: Complete (User, Profile, Permission, etc.)
- ✅ **Permission data**: 28 permissions defined in database
- ✅ **PermissionChecker class**: Exists in `app/utils/auth.py`
- ❌ **Router implementation**: 0 endpoints protected
- ❌ **Frontend implementation**: No permission-aware UI

### Target State
- ✅ **100+ API endpoints** protected with PermissionChecker
- ✅ **All UI controls** show/hide based on permissions
- ✅ **Clear error messages** when permissions denied
- ✅ **Comprehensive testing** with all 4 user profiles
- ✅ **Documentation** for developers and admins

---

## 📁 Routers to Implement (Priority Order)

Based on line count and criticality:

| Router | Lines | Endpoints | Priority | Estimated Time |
|--------|-------|-----------|----------|----------------|
| 1. **verticals.py** | 632 | ~25 | 🔴 CRITICAL | 3-4 hours |
| 2. **vertical_control.py** | 418 | ~15 | 🔴 CRITICAL | 2-3 hours |
| 3. **users.py** | 638 | ~15 | 🔴 CRITICAL | 3-4 hours |
| 4. **profiles.py** | 407 | ~12 | 🔴 CRITICAL | 2-3 hours |
| 5. **transactions.py** | 1096 | ~20 | 🟠 HIGH | 4-5 hours |
| 6. **debug.py** | 958 | ~25 | 🟠 HIGH | 4-5 hours |
| 7. **auth.py** | 313 | ~10 | 🟡 MEDIUM | 2 hours |
| 8. **automation.py** | 289 | ~10 | 🟡 MEDIUM | 2 hours |
| 9. **catalog.py** | 98 | ~8 | 🟡 MEDIUM | 1-2 hours |
| 10. **config.py** | 99 | ~8 | 🟡 MEDIUM | 1-2 hours |
| 11. **rtsp.py** | 61 | ~6 | 🟢 LOW | 1 hour |
| 12. **vertical_feeds.py** | 63 | ~6 | 🟢 LOW | 1 hour |

**Total Estimated Time**: 28-38 hours (3.5-5 days of focused work)

---

## 🎯 Implementation Strategy

### Phase 1: Foundation & Proof of Concept (Day 1-2)
**Goal**: Establish pattern and verify approach

1. **Create permission mapping document** (2 hours)
   - List all 28 permissions
   - Map each permission to endpoints
   - Document expected behavior
   - File: `docs/PERMISSION_MAPPING.md`

2. **Implement verticals.py** (3-4 hours)
   - Add PermissionChecker to all endpoints
   - Test with different profiles
   - Document the pattern
   - Create before/after examples

3. **Create testing infrastructure** (2 hours)
   - Create test users (Guest, Basic, Advanced, Admin)
   - Create test script to verify permissions
   - Document test cases

**Deliverable**: One fully-implemented router + testing framework

---

### Phase 2: Critical Routers (Day 3-5)
**Goal**: Secure the most sensitive endpoints

1. **vertical_control.py** (2-3 hours)
   - Stream control (start/stop)
   - Bulk operations
   - Status endpoints

2. **users.py** (3-4 hours)
   - User CRUD operations
   - Password changes
   - Account management

3. **profiles.py** (2-3 hours)
   - Profile CRUD
   - Permission assignment
   - System profile protection

**Deliverable**: Core security features protected

---

### Phase 3: High-Priority Routers (Day 6-8)
**Goal**: Secure transaction and monitoring features

1. **transactions.py** (4-5 hours)
   - Transaction sending
   - History viewing
   - Transaction management

2. **debug.py** (4-5 hours)
   - System monitoring
   - Network tools
   - Health checks

**Deliverable**: Major features protected

---

### Phase 4: Remaining Routers (Day 9-10)
**Goal**: Complete API protection

1. **auth.py** (2 hours)
2. **automation.py** (2 hours)
3. **catalog.py** (1-2 hours)
4. **config.py** (1-2 hours)
5. **rtsp.py** (1 hour)
6. **vertical_feeds.py** (1 hour)

**Deliverable**: 100% API coverage

---

### Phase 5: Frontend Implementation (Day 11-15)
**Goal**: Permission-aware UI

1. **Create permission helper** (4 hours)
   - `app/static/js/permissions.js`
   - `hasPermission()`, `hideIfNoPermission()`, etc.
   - Cache user permissions

2. **Update templates** (16-20 hours)
   - Dashboard page
   - Verticals page
   - Users page
   - All other pages

3. **Add role indicators** (2 hours)
   - Header badge showing current profile
   - Permission tooltips on disabled controls

**Deliverable**: Full UI permission hiding

---

### Phase 6: Testing & Documentation (Day 16-18)
**Goal**: Verify and document everything

1. **Comprehensive testing** (8 hours)
   - Test all endpoints with all profiles
   - Document edge cases
   - Fix issues

2. **Documentation** (4 hours)
   - Update API docs
   - Create admin guide
   - Create developer guide

3. **Security audit** (4 hours)
   - Review all implementations
   - Check for bypasses
   - Verify error messages

**Deliverable**: Production-ready permission system

---

## 🔧 Technical Implementation Details

### Standard Pattern for Routers

```python
# app/routers/example.py

from fastapi import APIRouter, Depends, HTTPException
from app.utils.auth import PermissionChecker, get_current_user
from app.models.auth import User

router = APIRouter(prefix="/api/example", tags=["example"])

# READ endpoint - requires view permission
@router.get("/", dependencies=[Depends(PermissionChecker("view_example"))])
async def list_items(current_user: User = Depends(get_current_user)):
    """List all items - requires view_example permission"""
    return {"items": [...]}

# CREATE endpoint - requires create permission
@router.post("/", dependencies=[Depends(PermissionChecker("create_example"))])
async def create_item(payload: dict, current_user: User = Depends(get_current_user)):
    """Create item - requires create_example permission"""
    return {"id": 1}

# UPDATE endpoint - requires edit permission
@router.put("/{id}", dependencies=[Depends(PermissionChecker("edit_example"))])
async def update_item(id: int, payload: dict):
    """Update item - requires edit_example permission"""
    return {"id": id}

# DELETE endpoint - requires delete permission
@router.delete("/{id}", dependencies=[Depends(PermissionChecker("delete_example"))])
async def delete_item(id: int):
    """Delete item - requires delete_example permission"""
    return {"success": True}

# ADMIN-ONLY endpoint - check is_admin flag
@router.post("/admin-action")
async def admin_action(current_user: User = Depends(get_current_user)):
    """Admin-only action"""
    if not current_user.is_admin:
        raise HTTPException(403, "Administrator access required")
    return {"success": True}
```

### Error Response Format

```python
# Automatic from PermissionChecker
{
    "detail": "Permission denied: view_verticals required"
}

# Enhanced version (future improvement)
{
    "error": "Permission Denied",
    "required_permission": "view_verticals",
    "current_profile": "Guest User",
    "suggestion": "Contact your administrator to request this permission",
    "error_code": "PERMISSION_DENIED"
}
```

---

## 📋 Permission to Endpoint Mapping

### Verticals (6 permissions)
- `view_verticals` → GET /api/verticals/, GET /api/verticals/{type}
- `create_vertical` → POST /api/verticals/
- `edit_vertical` → PUT /api/verticals/{type}, PATCH /api/verticals/{type}
- `delete_vertical` → DELETE /api/verticals/{type}
- `start_streams` → POST /api/verticals/{type}/streams/start*
- `stop_streams` → POST /api/verticals/{type}/streams/stop*

### Transactions (3 permissions)
- `view_transactions` → GET /api/transactions/*
- `send_transactions` → POST /api/verticals/{type}/terminals/{id}/start-transactions
- `manage_transactions` → DELETE /api/transactions/*, PUT /api/transactions/*

### Users & Profiles (5 permissions)
- `view_users` → GET /api/users/*
- `create_users` → POST /api/users/
- `edit_users` → PUT /api/users/{id}, PATCH /api/users/{id}
- `delete_users` → DELETE /api/users/{id}
- `manage_permissions` → POST /api/profiles/*, PUT /api/profiles/{id}

### Catalog (4 permissions)
- `view_catalog` → GET /api/catalog/*
- `edit_catalog` → PUT /api/catalog/*, PATCH /api/catalog/*
- `upload_catalog` → POST /api/catalog/upload
- `download_catalog` → GET /api/catalog/download

### RTSP & Streams (4 permissions)
- `view_streams` → GET /api/rtsp/*, GET /api/verticals/*/streams/status
- `manage_streams` → POST /api/rtsp/*, DELETE /api/rtsp/*
- `start_feeds` → POST /api/verticals/*/feeds/start
- `stop_feeds` → POST /api/verticals/*/feeds/stop

### System & Config (6 permissions)
- `view_system_resources` → GET /api/debug/monitoring/*
- `view_audit_logs` → GET /api/debug/audit-logs
- `manage_config` → PUT /api/config/*, POST /api/config/*
- `view_automation` → GET /api/automation/*
- `manage_automation` → POST /api/automation/*, DELETE /api/automation/*
- `system_admin` → Special system actions

---

## ✅ Quality Checklist

### For Each Router:
- [ ] All endpoints have permission checks
- [ ] Permission names match database
- [ ] GET endpoints use view permissions
- [ ] POST endpoints use create permissions
- [ ] PUT/PATCH endpoints use edit permissions
- [ ] DELETE endpoints use delete permissions
- [ ] Error messages are clear
- [ ] Documentation updated
- [ ] Tested with all 4 profiles

### For Frontend:
- [ ] Permission helper created
- [ ] All action buttons check permissions
- [ ] Disabled controls show tooltips
- [ ] Hidden controls properly removed
- [ ] Profile indicator visible
- [ ] Error messages user-friendly
- [ ] Mobile responsive maintained

---

## 🧪 Testing Strategy

### Test Users to Create:
```sql
-- Administrator (28 permissions)
username: admin_test
profile: Administrator

-- Advanced User (15 permissions)
username: advanced_test
profile: Advanced User

-- Basic User (5 permissions)
username: basic_test
profile: Basic User

-- Guest (read-only, 3 permissions)
username: guest_test
profile: Guest
```

### Test Scenarios:
1. **Guest User Tests**
   - ✅ Can view verticals
   - ✅ Can view streams
   - ❌ Cannot create vertical (403)
   - ❌ Cannot start streams (403)
   - ❌ Cannot send transactions (403)

2. **Basic User Tests**
   - ✅ Can view verticals
   - ✅ Can send transactions
   - ❌ Cannot delete vertical (403)
   - ❌ Cannot manage users (403)

3. **Advanced User Tests**
   - ✅ Can create/edit verticals
   - ✅ Can manage streams
   - ❌ Cannot delete users (403)
   - ❌ Cannot manage profiles (403)

4. **Admin Tests**
   - ✅ Can do everything
   - ✅ No 403 errors

---

## 📊 Success Metrics

### Security:
- ✅ 0 unprotected endpoints
- ✅ All 28 permissions enforced
- ✅ No permission bypasses found
- ✅ Pass security audit

### User Experience:
- ✅ Clear error messages
- ✅ Intuitive permission names
- ✅ UI reflects permissions
- ✅ No confused users

### Performance:
- ✅ < 50ms overhead per request
- ✅ Cached permission lookups
- ✅ No N+1 queries

---

## 🚀 Getting Started

### Step 1: Review This Plan
- Read through completely
- Ask questions
- Adjust timeline if needed

### Step 2: Create Permission Mapping
- List all existing permissions
- Map to endpoints
- Identify gaps

### Step 3: Start with verticals.py
- Implement PermissionChecker
- Test thoroughly
- Use as template

### Step 4: Continue Systematically
- One router at a time
- Test after each router
- Keep documentation updated

---

## 📝 Next Actions

1. **Immediate**: Create test users with different profiles
2. **Today**: Implement verticals.py router
3. **This Week**: Complete Phase 1 & 2 (critical routers)
4. **Next Week**: Complete Phase 3 & 4 (remaining routers)
5. **Week 3**: Frontend implementation and testing

---

## 🤝 Support & Questions

- **Documentation**: This plan + inline comments
- **Testing**: Test users + automated tests
- **Review**: Security audit after Phase 4
- **Training**: Admin guide for permission management

---

**Ready to start? Let me know and I'll begin with creating the permission mapping document and implementing the first router!** 🚀
