# Debug Video Registration Issue

## Status
✅ API endpoint is working correctly (tested with curl)  
❓ Browser requests getting 422 error

## What I Fixed

### 1. API Endpoint
- ✅ Created `RegisterVideoRequest` Pydantic model
- ✅ Updated endpoint to accept JSON body
- ✅ Added proper error handling
- ✅ Tested with curl - **WORKS**

### 2. Frontend Logging
- ✅ Added console.log statements
- ✅ Better error messages
- ✅ Shows actual validation errors

## How to Debug

### Step 1: Start the Server
```bash
cd "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Live"
uvicorn app.main:app --reload
```

### Step 2: Open Browser DevTools
1. Open http://localhost:8000/analytics
2. Press F12 (open DevTools)
3. Go to **Console** tab

### Step 3: Try to Register a Video
1. Click "Register Video"
2. Select "Banking" vertical
3. Check a video
4. Click "Register Selected"
5. **WATCH THE CONSOLE** - it will show:
   - The payload being sent
   - The response status
   - The error message

### Step 4: Check What You See

#### If you see 422 error:
Look at the console for the validation error details. It will show which field is invalid.

#### If you see 404 error:
```
{"success": false, "message": "Video file not found: ..."}
```
This means the file path is correct but the file doesn't exist at that location.

#### If you see 200 success:
```
{"success": true, "video_file_id": 123, ...}
```
It worked! The video is registered.

## Expected Payload Format

The frontend should send:
```json
{
  "file_path": "H:\\Coding_Projects\\...\\banking\\videos\\video.mp4",
  "vertical_type": "banking"
}
```

## API Curl Test (This Works)

```bash
# Test the API directly
curl -X POST "http://localhost:8000/api/analytics/videos/register" ^
  -H "Content-Type: application/json" ^
  -d "{\"file_path\": \"H:\\\\test.mp4\", \"vertical_type\": \"banking\"}"
```

Expected response (file not found):
```json
{"success": false, "message": "Video file not found: H:\\test.mp4"}
```

## Files Modified

1. `app/routers/analytics.py`
   - Added `RegisterVideoRequest` model
   - Updated endpoint signature
   - Added logging

2. `app/templates/pages/analytics.html`
   - Added console.log debugging
   - Better error handling
   - Shows actual error messages

## Next Steps

1. **Check the console** when you try to register
2. **Copy the exact error** you see
3. Tell me what the console says - I can then fix the exact issue

The API works (proven with curl), so it's just a matter of seeing what the browser is sending differently.

## Common Issues & Solutions

### Issue: 422 Unprocessable Entity
**Cause:** Request body doesn't match the Pydantic model  
**Solution:** Check console to see what's being sent

### Issue: 404 Not Found  
**Cause:** Video file doesn't exist at that path  
**Solution:** Verify the file path is correct (check scan results)

### Issue: CORS error
**Cause:** Cross-origin request blocked  
**Solution:** Not applicable (same origin), but would add CORS middleware

### Issue: Authentication error
**Cause:** User not logged in  
**Solution:** Make sure you're logged in to the app

---

**Test and let me know what you see in the console!** 🔍
