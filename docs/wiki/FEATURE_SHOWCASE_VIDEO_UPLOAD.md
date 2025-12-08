# Feature Showcase - Video Upload

**Feature:** Video Upload for Verticals  
**Version:** 2.0.3  
**Released:** December 5, 2025

---

## 📹 Overview

The Video Upload feature allows users to upload custom video files to each vertical (Banking, QSR, Retail) for use in terminal stream configurations.

```
┌─────────────────────────────────────────────────────────────┐
│                    VIDEO UPLOAD FEATURE                     │
│                                                             │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐  │
│  │   Banking     │  │      QSR      │  │    Retail     │  │
│  │   Vertical    │  │   Vertical    │  │   Vertical    │  │
│  └───────┬───────┘  └───────┬───────┘  └───────┬───────┘  │
│          │                  │                  │           │
│          └──────────────────┼──────────────────┘           │
│                             │                               │
│                             ▼                               │
│                    ┌─────────────────┐                     │
│                    │  Upload Videos  │ ← Orange Button     │
│                    │     Button      │                     │
│                    └────────┬────────┘                     │
│                             │                               │
│                             ▼                               │
│                    ┌─────────────────┐                     │
│                    │  Upload Modal   │                     │
│                    │  • Drag & Drop  │                     │
│                    │  • Multi-File   │                     │
│                    │  • Progress Bar │                     │
│                    └─────────────────┘                     │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎨 User Interface

### Upload Button Design

```
┌────────────────────────────────────────┐
│                                        │
│     [  📤  Upload Videos  ]           │
│                                        │
│  Color: Orange Gradient                │
│  #f2994a → #f2c94c                    │
│                                        │
│  Hover Effect:                         │
│  • Slightly larger (scale 1.02)       │
│  • Stronger glow shadow               │
│  • Smooth transition                  │
│                                        │
└────────────────────────────────────────┘
```

**CSS Implementation:**

```css
.btn-control.upload {
  background: linear-gradient(135deg, #f2994a, #f2c94c);
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 0 20px rgba(242, 153, 74, 0.3);
}

.btn-control.upload:hover {
  transform: scale(1.02);
  box-shadow: 0 0 30px rgba(242, 153, 74, 0.5);
}
```

---

### Upload Modal Layout

```
┌─────────────────────────────────────────────────────────────┐
│                    Upload Videos - Banking                   │
│                                                     [✕ Close] │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────────────────────────────────────────────────┐ │
│  │                                                        │ │
│  │              📁  Drag & Drop Zone                     │ │
│  │                                                        │ │
│  │         Drop video files here or click to browse      │ │
│  │                                                        │ │
│  │               Supported: MP4, AVI, MOV, MKV           │ │
│  │                  Maximum size: 500MB                  │ │
│  │                                                        │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  Selected Files:                                             │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ 📹 atm_transaction.mp4              15.2 MB    [✕]    │ │
│  │ 📹 lobby_camera.mp4                 28.5 MB    [✕]    │ │
│  │ 📹 teller_view.avi                  42.1 MB    [✕]    │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  Upload Progress:                                            │
│  [████████████████████████████████████░░░░] 85%             │
│                                                              │
│  Status: Uploading teller_view.avi...                       │
│                                                              │
│                                                              │
│                           [Upload] [Cancel]                  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 User Workflow

### Step-by-Step Process

```
Step 1: Navigate to Vertical
═════════════════════════════════════════════════════

User clicks on vertical card:
┌──────────────┐
│   Banking    │ ← Click
│              │
│ • 8 Sites    │
│ • 24 Terms   │
└──────────────┘

Navigates to: /multi-vertical?vertical=banking


Step 2: Locate Upload Button
═════════════════════════════════════════════════════

Page loads, user sees control panel:
┌─────────────────────────────────────────┐
│  Banking Vertical Control Panel         │
├─────────────────────────────────────────┤
│                                         │
│  [Start All Terminals] [Stop All]      │
│                                         │
│  [Configure] [📤 Upload Videos]  ← Here│
│                                         │
└─────────────────────────────────────────┘


Step 3: Select Files
═════════════════════════════════════════════════════

Two options:

Option A - Drag & Drop:
┌────────────────┐
│ File Explorer  │     ┌─────────────────┐
│                │     │                 │
│ 📹 video.mp4   │ ──► │  Drop Zone      │
│                │     │  (highlighted)  │
└────────────────┘     └─────────────────┘

Option B - Browse:
Click on drop zone ──► File picker opens
                   ──► Select multiple files
                   ──► Files added to list


Step 4: Review Selection
═════════════════════════════════════════════════════

File list shows:
┌─────────────────────────────────────┐
│ 📹 video1.mp4        15.2 MB  [✕]  │ ← Can remove
│ 📹 video2.avi        28.5 MB  [✕]  │
│ 📹 video3.mov        42.1 MB  [✕]  │
└─────────────────────────────────────┘

User can:
• Remove unwanted files (✕)
• Add more files (drag or browse)
• Check file sizes


Step 5: Upload
═════════════════════════════════════════════════════

Click [Upload] button:

Progress updates in real-time:
┌─────────────────────────────────────┐
│ Uploading video1.mp4...             │
│ [████████████░░░░░░░░] 60%          │
│                                     │
│ ✅ video2.avi - Complete            │
│ ⏳ video3.mov - Queued              │
└─────────────────────────────────────┘


Step 6: Completion
═════════════════════════════════════════════════════

All files uploaded:
┌─────────────────────────────────────┐
│ ✅ Upload Complete!                 │
│                                     │
│ 3 files uploaded successfully       │
│                                     │
│ • video1.mp4 ✅                     │
│ • video2.avi ✅                     │
│ • video3.mov ✅                     │
│                                     │
│            [Done]                    │
└─────────────────────────────────────┘

Modal closes automatically or on [Done]
```

---

## 🔧 Technical Flow

### Frontend → Backend Communication

```
┌─────────────────────────────────────────────────────────────┐
│                   UPLOAD FLOW DIAGRAM                       │
└─────────────────────────────────────────────────────────────┘

Browser (Frontend)                    Server (Backend)
══════════════════                    ═══════════════

User selects file ──────┐
                        │
File: video.mp4         │
Size: 15.2 MB          │
Type: video/mp4        │
                        │
                        ▼
┌─────────────────────────┐
│ Client Validation:      │
│ • Type = video/*? ✅    │
│ • Size < 500MB? ✅      │
└───────────┬─────────────┘
            │
            │ FormData
            │ ┌─────────────────┐
            └►│ file: [binary]  │
              └────────┬────────┘
                       │
                       │ XHR POST
                       │
                       ▼
              ┌─────────────────┐
              │  POST /api/     │
              │  verticals/     │
              │  banking/       │
              │  videos/upload  │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────────────┐
              │ Server Validation:      │
              │ • vertical valid? ✅    │
              │ • content type? ✅      │
              │ • file exists? ✅       │
              └────────┬────────────────┘
                       │
                       ▼
              ┌─────────────────────────┐
              │ Create Directory:       │
              │ data/verticals/         │
              │   banking/videos/       │
              └────────┬────────────────┘
                       │
                       ▼
              ┌─────────────────────────┐
              │ Sanitize Filename:      │
              │ "My Video!@#.mp4"       │
              │     ↓                   │
              │ "my_video.mp4"          │
              └────────┬────────────────┘
                       │
                       ▼
              ┌─────────────────────────┐
              │ Check Duplicate:        │
              │ video.mp4 exists?       │
              │   ├─ No → Use name      │
              │   └─ Yes → Add timestamp│
              │      video_1733423456.mp4│
              └────────┬────────────────┘
                       │
                       ▼
              ┌─────────────────────────┐
              │ Save File:              │
              │ shutil.copyfileobj()    │
              │ [Write to disk]         │
              └────────┬────────────────┘
                       │
                       ▼
              ┌─────────────────────────┐
              │ Log Success:            │
              │ "Upload successful:     │
              │  video.mp4"             │
              └────────┬────────────────┘
                       │
                       │ Response
                       │ {
                       │   success: true,
                       │   filename: "video.mp4",
                       │   size: 15728640,
                       │   path: "data/..."
                       │ }
                       │
            ┌──────────┴──────────┐
            │                     │
            ▼                     │
┌─────────────────────┐           │
│ Update UI:          │           │
│ ✅ video.mp4        │◄──────────┘
│    uploaded!        │
└─────────────────────┘
```

---

## 🎯 Validation Rules

### Client-Side Validation

```
┌─────────────────────────────────────────┐
│        FILE VALIDATION RULES            │
└─────────────────────────────────────────┘

Rule 1: File Type
═════════════════════════════════════════
Allowed MIME types:
✅ video/mp4
✅ video/avi
✅ video/quicktime (.mov)
✅ video/x-matroska (.mkv)
✅ video/webm
✅ video/x-flv

Rejected:
❌ application/pdf
❌ text/plain
❌ application/zip
❌ image/jpeg

Check:
if (!file.type.startsWith('video/')) {
  alert('Only video files allowed');
  return false;
}


Rule 2: File Size
═════════════════════════════════════════
Maximum: 500MB (524,288,000 bytes)

Check:
const MAX_SIZE = 500 * 1024 * 1024; // 500MB
if (file.size > MAX_SIZE) {
  alert('File exceeds 500MB limit');
  return false;
}

Visual indicator:
File: 450MB [████████████░░░] 90% ✅ OK
File: 550MB [████████████████] 110% ❌ TOO LARGE


Rule 3: Vertical Type
═════════════════════════════════════════
Valid verticals:
✅ banking
✅ qsr
✅ retail

Check:
const validVerticals = ['banking', 'qsr', 'retail'];
if (!validVerticals.includes(verticalType)) {
  alert('Invalid vertical type');
  return false;
}
```

### Server-Side Validation

```
┌─────────────────────────────────────────┐
│    BACKEND VALIDATION SEQUENCE          │
└─────────────────────────────────────────┘

Step 1: Vertical Type Validation
═════════════════════════════════════════
if vertical_type not in ["banking", "qsr", "retail"]:
    raise HTTPException(400, "Invalid vertical type")


Step 2: Content Type Validation
═════════════════════════════════════════
content_type = file.content_type
if not content_type.startswith("video/"):
    raise HTTPException(400, "Only video files allowed")


Step 3: File Existence Check
═════════════════════════════════════════
if file.size == 0:
    raise HTTPException(400, "Empty file")


Step 4: Filename Sanitization
═════════════════════════════════════════
import re
filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)

Examples:
"My Video!.mp4" → "My_Video_.mp4"
"test@#$%.avi"  → "test_____.avi"


Step 5: Directory Creation
═════════════════════════════════════════
target_dir = f"data/verticals/{vertical_type}/videos"
Path(target_dir).mkdir(parents=True, exist_ok=True)


Step 6: Duplicate Handling
═════════════════════════════════════════
file_path = target_dir / filename
if file_path.exists():
    timestamp = int(time.time())
    name, ext = filename.rsplit('.', 1)
    filename = f"{name}_{timestamp}.{ext}"
```

---

## 📊 Usage Examples

### Example 1: Single File Upload

```javascript
// JavaScript function to upload single file
async function uploadSingleVideo(verticalType, file) {
  // Create form data
  const formData = new FormData();
  formData.append("file", file);

  // Upload with progress tracking
  const xhr = new XMLHttpRequest();

  // Progress handler
  xhr.upload.addEventListener("progress", (e) => {
    if (e.lengthComputable) {
      const percent = (e.loaded / e.total) * 100;
      updateProgress(percent);
    }
  });

  // Success handler
  xhr.addEventListener("load", () => {
    if (xhr.status === 200) {
      const response = JSON.parse(xhr.responseText);
      console.log("Upload successful:", response.filename);
    }
  });

  // Send request
  xhr.open("POST", `/api/verticals/${verticalType}/videos/upload`);
  xhr.send(formData);
}

// Usage
const file = document.getElementById("fileInput").files[0];
uploadSingleVideo("banking", file);
```

---

### Example 2: Batch Upload

```javascript
// Upload multiple files sequentially
async function uploadMultipleVideos(verticalType, files) {
  const results = {
    successful: [],
    failed: [],
  };

  for (let i = 0; i < files.length; i++) {
    const file = files[i];

    try {
      // Update status
      updateStatus(`Uploading ${file.name} (${i + 1}/${files.length})`);

      // Upload file
      const response = await fetch(
        `/api/verticals/${verticalType}/videos/upload`,
        {
          method: "POST",
          body: createFormData(file),
        }
      );

      if (response.ok) {
        const data = await response.json();
        results.successful.push(data.filename);
      } else {
        results.failed.push({
          filename: file.name,
          error: await response.text(),
        });
      }
    } catch (error) {
      results.failed.push({
        filename: file.name,
        error: error.message,
      });
    }
  }

  // Show summary
  showSummary(results);
}

function createFormData(file) {
  const formData = new FormData();
  formData.append("file", file);
  return formData;
}
```

---

### Example 3: Python API Client

```python
# Python script to upload video via API
import requests
from pathlib import Path

def upload_video(vertical_type: str, video_path: str):
    """Upload video to vertical"""

    # Validate inputs
    if vertical_type not in ['banking', 'qsr', 'retail']:
        raise ValueError(f"Invalid vertical: {vertical_type}")

    file_path = Path(video_path)
    if not file_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    # Prepare request
    url = f"http://localhost:8090/api/verticals/{vertical_type}/videos/upload"

    with open(file_path, 'rb') as video_file:
        files = {'file': (file_path.name, video_file, 'video/mp4')}

        # Upload
        response = requests.post(url, files=files)

        if response.status_code == 200:
            data = response.json()
            print(f"✅ Upload successful: {data['filename']}")
            print(f"   Size: {data['size']:,} bytes")
            print(f"   Path: {data['path']}")
            return data
        else:
            print(f"❌ Upload failed: {response.text}")
            return None

# Usage
if __name__ == "__main__":
    result = upload_video('banking', 'videos/atm_transaction.mp4')
```

---

### Example 4: cURL Command

```bash
# Upload video using cURL
curl -X POST \
  "http://localhost:8090/api/verticals/banking/videos/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/video.mp4"

# Expected response:
{
  "success": true,
  "filename": "video.mp4",
  "size": 15728640,
  "path": "data/verticals/banking/videos/video.mp4"
}

# With progress bar (requires curl 7.67+)
curl -X POST \
  "http://localhost:8090/api/verticals/banking/videos/upload" \
  -F "file=@video.mp4" \
  --progress-bar \
  -o response.json

# Upload multiple files (sequential)
for file in videos/*.mp4; do
  echo "Uploading $file..."
  curl -X POST \
    "http://localhost:8090/api/verticals/banking/videos/upload" \
    -F "file=@$file" \
    -s -o /dev/null -w "Status: %{http_code}\n"
done
```

---

## 🔒 Security Features

### Security Measures Implemented

```
1. Content Type Validation
═════════════════════════════════════════
✅ Server checks MIME type
✅ Must start with "video/"
❌ Rejects non-video files
❌ Rejects executable files

Code:
if not file.content_type.startswith("video/"):
    raise HTTPException(400, "Only video files allowed")


2. Filename Sanitization
═════════════════════════════════════════
✅ Removes special characters
✅ Prevents path traversal
❌ Blocks: ../ ..\\ / \

Examples:
"../../etc/passwd" → "______etc_passwd"
"<script>.mp4"     → "_script_.mp4"


3. Vertical Whitelist
═════════════════════════════════════════
✅ Only banking, qsr, retail allowed
❌ Prevents arbitrary path writes
❌ Blocks injection attempts

Code:
VALID_VERTICALS = ["banking", "qsr", "retail"]
if vertical_type not in VALID_VERTICALS:
    raise HTTPException(400, "Invalid vertical")


4. File Size Limit
═════════════════════════════════════════
✅ 500MB maximum per file
❌ Prevents disk exhaustion
❌ Blocks large file attacks

Check:
if file.size > 500 * 1024 * 1024:
    raise HTTPException(400, "File too large")


5. Directory Isolation
═════════════════════════════════════════
✅ Videos stored in isolated directories
✅ One directory per vertical
❌ Cannot access other verticals

Structure:
data/verticals/
├── banking/videos/    ← Isolated
├── qsr/videos/        ← Isolated
└── retail/videos/     ← Isolated


6. Duplicate Detection
═════════════════════════════════════════
✅ Prevents accidental overwrites
✅ Adds timestamp to duplicates
✅ Preserves existing files

Logic:
if file exists:
    add timestamp to filename
    save with new name
```

---

## 📈 Performance Considerations

### Upload Performance

```
File Size vs Upload Time (Typical)
═════════════════════════════════════════

10MB   [█░░░░░░░░░] ~2 seconds
50MB   [████░░░░░░] ~8 seconds
100MB  [███████░░░] ~15 seconds
250MB  [█████████░] ~35 seconds
500MB  [██████████] ~70 seconds

* Times vary based on:
  - Server disk speed
  - Network conditions
  - Concurrent uploads
```

### Optimization Tips

```
1. File Compression
═════════════════════════════════════════
Before upload:
• Compress with H.264 codec
• Reduce resolution if possible
• Lower bitrate for smaller size

Example:
Original: 500MB, 1080p, 10mbps → 70s upload
Optimized: 200MB, 720p, 4mbps → 28s upload


2. Batch Uploads
═════════════════════════════════════════
Upload multiple small files rather than
one large file:

Option A: 1 file × 500MB = 70s
Option B: 5 files × 100MB each = 75s total
          (but can process independently)


3. Progress Feedback
═════════════════════════════════════════
Always show progress to user:
• Progress bar
• Percentage
• Time remaining estimate

Improves perceived performance
```

---

## 🎓 Best Practices

### For Administrators

1. **Regular Cleanup**

   ```bash
   # Check video directory sizes
   du -sh data/verticals/*/videos/

   # Remove old unused videos
   find data/verticals/*/videos/ -mtime +30 -delete
   ```

2. **Monitor Disk Space**

   ```bash
   # Check available space
   df -h data/verticals/

   # Alert if < 10GB free
   ```

3. **Backup Videos**
   ```bash
   # Backup to external storage
   rsync -av data/verticals/ /backup/verticals/
   ```

### For Users

1. **Prepare Videos First**

   - Test videos play correctly
   - Compress to reduce size
   - Use standard formats (MP4 preferred)

2. **Organize Files**

   - Use descriptive filenames
   - Group related videos
   - Tag by location/purpose

3. **Test After Upload**
   - Verify video in dropdown
   - Test stream with uploaded video
   - Confirm quality acceptable

---

**Last Updated:** December 5, 2025  
**Feature Version:** 2.0.3  
**Status:** Production Ready
