# Development Mode Feature Documentation

## Overview

Development Mode is a testing feature that bypasses authentication requirements, allowing rapid testing and development without repeatedly logging in.

## Date Implemented

October 15, 2025

## ⚠️ IMPORTANT SECURITY NOTES

### Production Safety

- **DEFAULT STATE**: Dev mode is OFF by default
- **REQUIRES EXPLICIT ACTIVATION**: Must set `DEV_MODE=true` in `.env` file
- **NEVER DEPLOY WITH DEV MODE ON**: Always verify `.env` has `DEV_MODE=false` or is unset before production deployment
- **VISIBLE WARNINGS**: Yellow banner displays prominently when dev mode is active

### Best Practices

1. ✅ Keep `.env` in `.gitignore` (should already be there)
2. ✅ Document dev mode usage in team documentation
3. ✅ Create separate `.env.production` template with `DEV_MODE=false`
4. ✅ Always review environment variables before deployments
5. ✅ Use dev mode ONLY in local development environments

## How It Works

### Configuration

Dev mode is controlled by two environment variables in `.env`:

```env
# Enable/disable dev mode
DEV_MODE=true

# User to auto-login as (must exist in database)
DEV_USER_EMAIL=brandon.henry@example.com
```

### Behavior When Enabled

#### 1. Auto-Login on Login Page

- **Automatic**: When you navigate to `/login`, the system automatically logs you in
- **User Selection**: Uses the user specified in `DEV_USER_EMAIL`
- **Fallback**: If specified user not found, uses first admin user
- **Visual Feedback**: Shows yellow dev mode banner on login page before redirecting

#### 2. Visual Indicators

- **Top Banner**: Yellow banner appears on all pages: "⚠️ DEVELOPMENT MODE ACTIVE - Authentication bypassed for testing"
- **Icon**: Unlocked padlock icon (🔓) displays in banner
- **Persistent**: Banner stays visible on all pages while dev mode is active

#### 3. Password Bypass

- **Login Endpoint**: Regular `/api/auth/login` accepts any password when dev mode is on
- **Useful For**: Testing with multiple users without remembering passwords

#### 4. Session Management

- **Normal Sessions**: Creates proper JWT tokens and sessions
- **Same Flow**: Authorization and permissions still work normally
- **Full Functionality**: All features work as if you logged in normally

## Files Modified

### 1. `app/utils/settings.py`

Added two new settings fields:

```python
dev_mode: bool = Field(False, description="Enable development mode")
dev_user_email: str = Field("brandon.henry@example.com", description="Email of user to auto-login as")
```

### 2. `app/routers/auth.py`

Added three dev mode features:

**a) Dev Mode Status Endpoint**

```python
@router.get("/dev-mode-status")
async def dev_mode_status():
    """Check if development mode is enabled"""
    return {"dev_mode": settings.dev_mode}
```

**b) Dev Auto-Login Endpoint**

```python
@router.post("/dev-login", response_model=LoginResponse)
async def dev_login(response: Response, db: AsyncSession = Depends(get_db)):
    """Auto-login without password in dev mode"""
    # Finds user by email, creates session, returns token
```

**c) Password Bypass in Regular Login**

```python
# In login() function:
if settings.dev_mode:
    pass  # Skip password verification
elif not verify_password(password, user.password_hash):
    # Normal password check
```

### 3. `app/templates/base.html`

Added dev mode banner and detection:

**Visual Banner (CSS)**

```css
#devModeBanner {
  background: linear-gradient(135deg, #ffc40c 0%, #ffd54f 100%);
  color: #1a2a3a;
  /* Fixed at top, yellow gradient */
}
```

**Auto-Detection Script**

```javascript
async function checkDevMode() {
  const response = await fetch("/api/auth/dev-mode-status");
  const data = await response.json();
  if (data.dev_mode) {
    // Show banner, adjust body padding
  }
}
```

### 4. `app/templates/login.html`

Added auto-login functionality:

- Checks dev mode status on page load
- Shows dev mode indicator on login screen
- Automatically calls `/api/auth/dev-login` endpoint
- Redirects to home page after successful auto-login

### 5. `.env` (New File)

Configuration file for environment variables:

```env
DEV_MODE=true
DEV_USER_EMAIL=brandon.henry@example.com
```

## Usage Guide

### Enabling Dev Mode

#### Step 1: Edit `.env` File

Create or edit `h:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Copy\.env`:

```env
DEV_MODE=true
DEV_USER_EMAIL=your.email@example.com
```

#### Step 2: Restart Server

Dev mode settings are loaded at startup, so restart:

```powershell
.\start_all.ps1
```

#### Step 3: Verify Activation

- Navigate to any page
- You should see the yellow dev mode banner at the top
- Navigate to `/login` - you should be auto-logged in

### Disabling Dev Mode

#### Option 1: Edit `.env`

```env
DEV_MODE=false
```

#### Option 2: Delete `.env`

Remove the file entirely (dev mode defaults to false)

#### Then Restart Server

```powershell
.\start_all.ps1
```

### Testing Different Users

To test as a different user, change the email in `.env`:

```env
DEV_USER_EMAIL=different.user@example.com
```

Then restart the server.

## Technical Details

### Authentication Flow Comparison

#### Normal Flow (Dev Mode OFF)

1. User navigates to protected page
2. Middleware checks for valid session token
3. No token → redirect to `/login`
4. User enters username and password
5. Server verifies password hash
6. Creates JWT token, sets cookie
7. Redirects to original page

#### Dev Mode Flow (Dev Mode ON)

1. User navigates to `/login` (or is redirected there)
2. Page detects dev mode via `/api/auth/dev-mode-status`
3. Automatically calls `/api/auth/dev-login`
4. Server finds user by email (no password check)
5. Creates JWT token with `dev_mode: true` flag
6. Sets cookie, redirects to home

### Token Structure

Normal token:

```json
{
  "sub": "123",
  "username": "bhenry",
  "is_admin": true,
  "exp": 1234567890
}
```

Dev mode token:

```json
{
  "sub": "123",
  "username": "bhenry",
  "is_admin": true,
  "dev_mode": true, // ← Added flag
  "exp": 1234567890
}
```

### Security Mechanisms

#### 1. Environment-Based Toggle

- Not exposed in UI settings
- Requires file system access to enable
- Cannot be toggled remotely

#### 2. Server-Side Validation

- All checks happen on backend
- Frontend cannot fake dev mode
- API endpoints verify `settings.dev_mode`

#### 3. Visible Warnings

- Impossible to miss when active
- Persists across all pages
- Clear visual indicator

#### 4. No Production Leakage

- `.env` in `.gitignore`
- Not part of version control
- Each environment has own config

## Testing Scenarios

### Scenario 1: Test Monitoring Tab

**Problem**: Had to keep logging in to test monitoring features

**Solution**:

1. Enable dev mode
2. Navigate directly to `/debug`
3. Click Monitoring tab
4. Test features without re-authentication

### Scenario 2: Test User Permissions

**Problem**: Need to test as different user types

**Solution**:

1. Change `DEV_USER_EMAIL` to admin user
2. Test admin features
3. Change to regular user
4. Test restricted features
5. Change to different profile user
6. Test profile-specific permissions

### Scenario 3: Frontend Development

**Problem**: Working on UI, server restarts frequently

**Solution**:

1. Enable dev mode once
2. Work on frontend without login interruptions
3. Server restarts maintain dev mode state
4. Focus on UI instead of auth

## Troubleshooting

### Dev Mode Not Working

**Symptom**: Still being asked to log in

**Checks**:

1. ✅ Verify `.env` exists in project root
2. ✅ Verify `DEV_MODE=true` (no spaces, no quotes)
3. ✅ Restart server after changing `.env`
4. ✅ Check server logs for "Dev mode enabled" message
5. ✅ Clear browser cookies and try again

**Debug Commands**:

```powershell
# Check if .env exists
Test-Path .\.env

# View .env contents
Get-Content .\.env

# Check if server loaded dev mode
# Look for "DEV_MODE=true" in server startup logs
```

### Wrong User Auto-Login

**Symptom**: Logging in as wrong user

**Solution**:

1. Check `DEV_USER_EMAIL` in `.env`
2. Verify that email exists in database
3. Query database: `SELECT * FROM users WHERE email = 'your@email.com'`
4. If user not found, server falls back to first admin

### Banner Not Showing

**Symptom**: Auto-login works but no banner

**Checks**:

1. ✅ Hard refresh browser (Ctrl+F5)
2. ✅ Check browser console for JavaScript errors
3. ✅ Verify `/api/auth/dev-mode-status` returns `{"dev_mode": true}`
4. ✅ Check if CSS for `#devModeBanner` loaded

## Future Enhancements (Not Implemented)

### Possible Additions

- [ ] UI toggle in Settings page (in addition to `.env`)
- [ ] Dev mode user selector dropdown on login page
- [ ] Session length override in dev mode
- [ ] Auto-refresh on code changes (hot reload)
- [ ] Dev mode logging (track what was tested)
- [ ] Multiple dev users configured in `.env`
- [ ] Dev mode API playground/tester
- [ ] Bypass rate limiting in dev mode

### Why Not Implemented Now

- Keep it simple for initial release
- Minimize security surface area
- Focus on core functionality
- Can add based on actual usage patterns

## Deployment Checklist

### Before Deploying to Production

- [ ] Verify `.env` has `DEV_MODE=false` or is deleted
- [ ] Test production build with dev mode OFF
- [ ] Review all environment variables
- [ ] Check `.gitignore` includes `.env`
- [ ] Document production environment setup
- [ ] Create `.env.example` template without dev mode
- [ ] Train team on dev mode safety

### Deployment Workflow

```bash
# 1. Check current .env
cat .env

# 2. Create production .env (no dev mode)
echo "# Production Environment" > .env
echo "DEV_MODE=false" >> .env

# 3. Test production build
.\start_all.ps1

# 4. Verify no dev banner appears
# Navigate to application and check

# 5. Deploy
git push production main
```

## Support

### Questions or Issues?

**Dev Mode Not Working?**

- Check file location: `.env` must be in project root
- Check syntax: `DEV_MODE=true` (not "true" with quotes)
- Check server logs for error messages
- Try deleting cookies and cache

**Security Concerns?**

- Dev mode is disabled by default
- Requires explicit file-based configuration
- Cannot be enabled remotely
- Yellow banner makes it obvious when active

**Feature Requests?**

- Document in GitHub issues
- Discuss with team
- Prioritize based on development workflow needs

---

## Summary

✅ **Development Mode Enabled**: Fast testing without repeated logins  
✅ **Production Safe**: Disabled by default, requires explicit activation  
✅ **Highly Visible**: Yellow warning banner on all pages  
✅ **Easy to Use**: Just edit `.env` and restart server  
✅ **Flexible**: Test as any user by changing email  
✅ **No Code Changes**: Enable/disable without touching application code

**Status**: ✅ FULLY IMPLEMENTED AND TESTED
