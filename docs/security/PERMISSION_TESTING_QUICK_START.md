# 🧪 Permission System Testing - Quick Start

**Status**: Phase 1 Complete - verticals.py secured  
**Ready to Test**: Yes ✅

---

## 🚀 Quick Start

### 1. Start the Application
```powershell
cd "C:\Users\brand\OneDrive\Desktop\Coding Projects\pos-sim-ui"
.\start_all.ps1
```

Wait for:
```
✅ Application running on http://127.0.0.1:8090
```

### 2. Login to Web UI
Open browser: `http://127.0.0.1:8090`

**Test Users**:
| Username | Password | Profile | Permissions |
|----------|----------|---------|-------------|
| `admin_test` | `Admin123!` | Administrator | All 28 (full access) |
| `user_test` | `User123!` | Standard User | 4 (read-only) |

---

## 🔍 Quick Test Scenarios

### Scenario 1: Administrator Full Access
**Login**: `admin_test` / `Admin123!`

**Test Cases**:
1. ✅ Navigate to Verticals page - Should work
2. ✅ Click "Create Vertical" button - Should work
3. ✅ Edit existing vertical - Should work
4. ✅ Upload video for vertical - Should work
5. ✅ Start terminal transactions - Should work
6. ✅ View system monitoring - Should work

**Expected**: All actions succeed (200 OK)

### Scenario 2: Standard User Read-Only
**Login**: `user_test` / `User123!`

**Test Cases**:
1. ✅ Navigate to Verticals page - Should work
2. ❌ Click "Create Vertical" button - Should be hidden or disabled
3. ❌ Try to edit vertical via API - Should get 403 Forbidden
4. ❌ Upload video - Should get 403 Forbidden
5. ❌ Start terminal transactions - Should get 403 Forbidden
6. ✅ View system monitoring - Should work

**Expected**: 
- Read operations succeed (200 OK)
- Write operations fail (403 Forbidden)

---

## 🔧 API Testing with curl/Postman

### Step 1: Login to Get Token

**Administrator Login**:
```bash
curl -X POST http://127.0.0.1:8090/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin_test", "password": "Admin123!"}'
```

**Standard User Login**:
```bash
curl -X POST http://127.0.0.1:8090/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "user_test", "password": "User123!"}'
```

**Response**:
```json
{
  "success": true,
  "message": "Login successful",
  "user": {...},
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

Copy the `token` value for next requests.

### Step 2: Test Read Access (Both Users)

**List Verticals** (should work for both):
```bash
curl -X GET http://127.0.0.1:8090/api/verticals/ \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

**Expected**: 200 OK with vertical list

### Step 3: Test Write Access (Admin Only)

**Create Vertical** (admin_test should succeed, user_test should fail):
```bash
curl -X POST http://127.0.0.1:8090/api/verticals/ \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "vertical_type": "test_vertical",
    "chain_name": "Test Chain",
    "site_count": 1,
    "terminals_per_site": 2
  }'
```

**Expected**:
- Admin: 200 OK
- Standard User: 403 Forbidden with message "Permission denied: create_vertical required"

---

## 📋 Complete Test Matrix

### Verticals Endpoints (21 secured)

| Endpoint | Method | Admin | Standard User |
|----------|--------|-------|---------------|
| `/api/verticals/` | GET | ✅ 200 | ✅ 200 |
| `/api/verticals/` | POST | ✅ 200 | ❌ 403 |
| `/api/verticals/{type}` | GET | ✅ 200 | ✅ 200 |
| `/api/verticals/{type}` | PUT | ✅ 200 | ❌ 403 |
| `/api/verticals/{type}/terminals` | GET | ✅ 200 | ✅ 200 |
| `/api/verticals/{type}/catalog` | GET | ✅ 200 | ✅ 200 |
| `/api/verticals/{type}/catalog` | PUT | ✅ 200 | ❌ 403 |
| `/api/verticals/generate_terminals` | POST | ✅ 200 | ❌ 403 |
| `/api/verticals/{type}/rtsp_urls` | GET | ✅ 200 | ✅ 200 |
| `/api/verticals/{type}/videos` | GET | ✅ 200 | ✅ 200 |
| `/api/verticals/{type}/videos` | POST | ✅ 200 | ❌ 403 |
| `/api/verticals/{type}/videos/multiple` | POST | ✅ 200 | ❌ 403 |
| `/api/verticals/{type}/videos/{file}` | DELETE | ✅ 200 | ❌ 403 |
| `/api/verticals/test-transaction-connection` | POST | ✅ 200 | ❌ 403 |
| `/api/verticals/{type}/transaction-control` | PUT | ✅ 200 | ❌ 403 |
| `/api/verticals/{type}/bad-actors` | PUT | ✅ 200 | ❌ 403 |
| `/api/verticals/vm-protection/status` | GET | ✅ 200 | ✅ 200 |
| `/api/verticals/{type}/terminal-status` | GET | ✅ 200 | ✅ 200 |
| `/api/verticals/{type}/terminals/{id}/start-transactions` | POST | ✅ 200 | ❌ 403 |
| `/api/verticals/{type}/terminals/{id}/stop-transactions` | POST | ✅ 200 | ❌ 403 |
| `/api/verticals/{type}/terminals/{id}/update-frequency` | POST | ✅ 200 | ❌ 403 |

---

## 🐛 Troubleshooting

### Issue: 401 Unauthorized
**Cause**: Not logged in or token expired  
**Solution**: Login again to get fresh token

### Issue: 403 Forbidden
**Cause**: User lacks required permission  
**Solution**: 
- Expected for Standard User on write operations
- Check user's profile assignments
- Verify permission is assigned to profile

### Issue: Can't login
**Cause**: Users not created  
**Solution**: Run `python scripts\create_test_users.py`

### Issue: Wrong permissions
**Cause**: Profiles not seeded  
**Solution**: Run `python scripts\seed_profiles.py`

### Issue: Application not starting
**Cause**: Venv not activated  
**Solution**: Run `.\start_all.ps1` (auto-activates venv)

---

## 📊 Verification Checklist

- [ ] Application starts successfully
- [ ] Can login as `admin_test`
- [ ] Can login as `user_test`
- [ ] Admin can view verticals (GET)
- [ ] Standard user can view verticals (GET)
- [ ] Admin can create vertical (POST)
- [ ] Standard user CANNOT create vertical (403)
- [ ] Admin can edit vertical (PUT)
- [ ] Standard user CANNOT edit vertical (403)
- [ ] Admin can upload videos (POST)
- [ ] Standard user CANNOT upload videos (403)
- [ ] Admin can start transactions (POST)
- [ ] Standard user CANNOT start transactions (403)
- [ ] Both users can view system status (GET)

---

## 🔍 Additional Resources

- **Full Documentation**: `PERMISSION_IMPLEMENTATION_SUMMARY.md`
- **Permission Mapping**: `docs/PERMISSION_MAPPING.md`
- **Router Details**: `VERTICALS_ROUTER_SECURED.md`
- **Test User Script**: `scripts/create_test_users.py`

---

## 🎯 Next Phase Preview

**Phase 2 will secure**:
- `vertical_control.py` (15 endpoints) - Stream control
- `users.py` (15 endpoints) - User management
- `profiles.py` (12 endpoints) - Permission management
- `transactions.py` (20 endpoints) - Transaction management

**Total**: 62 additional endpoints (~50% of remaining work)

---

**Last Updated**: October 18, 2025  
**Status**: Ready for testing ✅
