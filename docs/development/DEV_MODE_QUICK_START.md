# Development Mode - Quick Start Guide

## ✅ IMPLEMENTED AND ACTIVE!

Development Mode is now enabled on your system. You can test without logging in repeatedly.

## What You'll See

### 1. Yellow Warning Banner

When dev mode is active, you'll see a prominent yellow banner at the top of every page:

```
⚠️ DEVELOPMENT MODE ACTIVE - Authentication bypassed for testing 🔓
```

### 2. Auto-Login

When you navigate to the login page, it will automatically:

- Show a dev mode indicator
- Log you in as the configured user
- Redirect to the home page

No need to enter username/password!

## Current Configuration

**File**: `.env` (in project root)

```env
DEV_MODE=true
DEV_USER_EMAIL=brandon.henry@example.com
```

**Status**: ✅ ACTIVE  
**Auto-login User**: brandon.henry@example.com

## How to Use

### Testing Features

1. Just navigate to any page (e.g., http://localhost:8090/debug)
2. You're automatically authenticated
3. Test your features without interruption

### No More:

- ❌ Repeated logins after server restarts
- ❌ Remembering passwords during testing
- ❌ Authentication interruptions while developing

## Switching Users

To test as a different user:

1. Edit `.env`:

   ```env
   DEV_USER_EMAIL=different.user@example.com
   ```

2. Restart server:

   ```powershell
   .\start_all.ps1
   ```

3. Done! You'll now auto-login as the new user

## Disabling Dev Mode

When you're ready to test production authentication:

### Option 1: Edit `.env`

```env
DEV_MODE=false
```

### Option 2: Delete `.env`

Just remove the file

### Then Restart

```powershell
.\start_all.ps1
```

## Safety Features

✅ **Visible Warning**: Yellow banner makes it impossible to miss  
✅ **Off by Default**: Requires explicit `.env` configuration  
✅ **Production Safe**: `.env` not in version control  
✅ **Server-Side**: Cannot be faked from frontend

## Testing Monitoring Tab

Now you can easily test the monitoring tab without login hassles:

1. Navigate to: http://localhost:8090/debug
2. Click **Monitoring** tab
3. Click **Refresh** to load data
4. Test **All/App** filters
5. Test **Auto-Refresh** toggle

No authentication interruptions! 🎉

## Verifying It's Working

### Check Dev Mode Status

```powershell
curl http://localhost:8090/api/auth/dev-mode-status
# Should return: {"dev_mode":true}
```

### Check Banner

1. Open any page in browser
2. Yellow banner should appear at top
3. Body content should be pushed down slightly

### Test Auto-Login

1. Open: http://localhost:8090/login
2. Should see dev mode warning on login screen
3. Should auto-login and redirect within 1-2 seconds

## Troubleshooting

### "Still asking me to log in"

- Check `.env` exists in project root
- Verify `DEV_MODE=true` (no quotes, no spaces)
- Restart server
- Clear browser cookies

### "Banner not showing"

- Hard refresh browser (Ctrl+F5)
- Check browser console for errors
- Verify endpoint returns `{"dev_mode":true}`

### "Auto-login not working"

- Check that `DEV_USER_EMAIL` exists in database
- Server logs should show "Dev mode auto-login" message
- Try different browser or incognito mode

## What's Next?

Now that dev mode is working, you can:

✅ Test the monitoring tab fix (health checks should show proper names now)  
✅ Continue with Issue #32: Transaction Audit Tab  
✅ Continue with Issue #33: System Logs Tab  
✅ Develop any new features without authentication friction

---

**Current Server Status**: ✅ Running on port 8090  
**Dev Mode Status**: ✅ ACTIVE  
**Auto-Login**: ✅ CONFIGURED  
**Ready to Test**: ✅ YES!
