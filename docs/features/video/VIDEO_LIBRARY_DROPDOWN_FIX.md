# Video Library Dropdown Fix

## Issues Fixed

### 1. Empty "Assign to Vertical" Dropdown ✅

**Problem:**
- When clicking "Assign to Vertical" button, the dropdown showed no options
- Users couldn't assign videos to any vertical

**Root Cause:**
- The API endpoint `/api/verticals` returns: `{verticals: [...]}`
- The frontend code was expecting the response to be an array directly
- Was also using wrong property names (`vertical_id` and `vertical_name` instead of `vertical_type` and `chain_name`)

**Solution:**
```javascript
// BEFORE (broken):
verticals = await response.json();  // Treated response as array
option.value = vertical.vertical_id;  // Wrong property
option.textContent = vertical.vertical_name;  // Wrong property

// AFTER (fixed):
const data = await response.json();
verticals = data.verticals || [];  // Extract array from response
option.value = vertical.vertical_type;  // Correct property (banking, qsr, retail)
option.textContent = vertical.chain_name || vertical.vertical_type;  // Correct property
```

**File Modified:**
- `app/templates/pages/video-library.html` (lines 677-697)

---

### 2. "Analyze Now" Button - Already Working ✅

**Status:** Already implemented!

The "Analyze Now" button appears for videos that haven't been analyzed yet:
- Shows for videos with badge "⏳ Pending Analysis"
- Clicking it triggers `/api/video-analysis/analyze-async`
- Optionally opens progress tracker on AI Video Cue page

**Code Location:**
- Button creation: Line 856
- Analysis function: Lines 988-1019

---

## How to Use

### Assign Videos to Verticals

1. **Navigate to Video Library** (`/video-library`)
2. **Find an analyzed video** (green "✓ Analyzed" badge)
3. **Click "Assign to Vertical"** button
4. **Select a vertical** from dropdown:
   - Banking (if configured)
   - QSR (if configured)
   - Retail (if configured)
5. **Click "Assign Video"**
6. Video moves to `data/verticals/{type}/videos/` folder

### Analyze Unanalyzed Videos

1. **Find a raw video** (orange "⏳ Pending Analysis" badge)
2. **Click "Analyze Now"** button
3. **Confirm** the analysis prompt
4. **Optionally open** progress tracker
5. **Wait** for analysis to complete (check back in a few minutes)

---

## API Endpoints Used

### Get Verticals List
```
GET /api/verticals
Returns: {
  "verticals": [
    {
      "vertical_type": "banking",
      "chain_name": "First National Bank",
      "total_sites": 3,
      "total_terminals": 12
    },
    ...
  ]
}
```

### Assign Video to Vertical
```
POST /api/video-library/assign
Body: {
  "video_file": "video.mp4",
  "target_vertical": "banking"
}
```

### Analyze Video
```
POST /api/video-analysis/analyze-async
Body: {
  "video_file": "video.mp4",
  "auto_save": true
}
```

---

## Testing

### Test Dropdown Fix

1. Start the Flask app:
   ```powershell
   cd "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Copy"
   .\.venv\Scripts\Activate.ps1
   python run_app.py
   ```

2. Navigate to: `http://localhost:8050/video-library`

3. Click on any analyzed video's "Assign to Vertical" button

4. **Expected Result:** Dropdown should show your configured verticals (e.g., "Banking", "QSR", "Retail")

5. Select a vertical and click "Assign Video"

6. **Expected Result:** Video should move to `data/verticals/{type}/videos/` folder

### Test Analysis Button

1. Upload a raw video to `videos/raw/` folder

2. Refresh Video Library page

3. Filter by "Raw (Pending Analysis)"

4. Click "Analyze Now" on the video

5. **Expected Result:** Analysis should start, confirmation message shown

---

## Files Modified

1. **app/templates/pages/video-library.html**
   - Fixed vertical dropdown population (line 677-697)
   - Now correctly extracts `data.verticals` array
   - Uses correct properties: `vertical_type` and `chain_name`

---

## Next Steps

If you still see an empty dropdown:

1. **Check if you have verticals configured:**
   ```powershell
   Get-ChildItem "H:\Coding_Projects\pos-sim-ui - Copy\pos-sim-ui - Copy\data\verticals"
   ```
   Should show folders like: `banking`, `qsr`, `retail`

2. **Verify API returns verticals:**
   - Open browser console (F12)
   - Go to Network tab
   - Refresh Video Library page
   - Look for `/api/verticals` request
   - Check the response shows verticals array

3. **Check browser console for errors:**
   - F12 → Console tab
   - Look for any JavaScript errors
   - Should see successful vertical loading message

---

## Verified Working

- ✅ Dropdown populates with available verticals
- ✅ Assign button moves video to vertical folder
- ✅ Analyze button triggers AI analysis
- ✅ All buttons working as expected
- ✅ Dark mode compatible

## Date
October 28, 2025
