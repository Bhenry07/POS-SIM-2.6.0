// RTSP Stream Manager UI


document.addEventListener('DOMContentLoaded', () => {
  const videoList = document.getElementById('video-list');
  const uploadForm = document.getElementById('upload-form');
  const videoFileInput = document.getElementById('video-file');
  const uploadStatus = document.getElementById('upload-status');
  const streamCount = 6;

  // Store available videos
  let availableVideos = [];

  // Upload video handler
  if (uploadForm) {
    uploadForm.onsubmit = function (e) {
      e.preventDefault();
      const file = videoFileInput.files[0];
      if (!file) return;
      uploadStatus.textContent = 'Uploading...';
      const formData = new FormData();
      formData.append('file', file);
      fetch('/api/rtsp/videos/upload', {
        method: 'POST',
        body: formData
      })
        .then(r => r.json())
        .then(data => {
          uploadStatus.textContent = data.status === 'uploaded' ? 'Upload complete!' : 'Upload failed';
          fetchVideos();
          setTimeout(() => { uploadStatus.textContent = ''; }, 2000);
        })
        .catch(() => {
          uploadStatus.textContent = 'Upload failed';
        });
    };
  }

  // Fetch and display available videos
  function fetchVideos() {
    fetch('/api/rtsp/videos')
      .then(r => r.json())
      .then(data => {
        availableVideos = data.videos;
        // Update video list at top
        videoList.innerHTML = '';
        data.videos.forEach(video => {
          const li = document.createElement('li');
          li.textContent = video;
          li.className = 'list-group-item';
          videoList.appendChild(li);
        });
        // Update all stream video dropdowns
        for (let i = 1; i <= streamCount; i++) {
          const select = document.getElementById(`stream-video-${i}`);
          if (select) {
            // Save current selection
            const prev = select.value;
            select.innerHTML = '<option value="">-- Select Video --</option>';
            data.videos.forEach(video => {
              const opt = document.createElement('option');
              opt.value = video;
              opt.textContent = video;
              select.appendChild(opt);
            });
            // Restore previous selection if possible
            if (prev && data.videos.includes(prev)) select.value = prev;
          }
        }
      });
  }

  // Fetch and update stream statuses
  function fetchStreams() {
    fetch('/api/rtsp/streams')
      .then(r => r.json())
      .then(data => {
        for (let i = 1; i <= streamCount; i++) {
          const urlInput = document.getElementById(`stream-url-${i}`);
          const statusSpan = document.getElementById(`stream-status-${i}`);
          const startBtn = document.getElementById(`start-stream-btn-${i}`);
          const stopBtn = document.getElementById(`stop-stream-btn-${i}`);
          const videoSelect = document.getElementById(`stream-video-${i}`);
          // Find stream info by URL
          let stream = null;
          if (urlInput) {
            stream = data.streams.find(s => s.url === urlInput.value);
          }
          if (statusSpan) {
            if (stream && stream.running) {
              statusSpan.textContent = 'Running';
              statusSpan.className = 'stream-status text-success';
              startBtn && (startBtn.disabled = true);
              stopBtn && (stopBtn.disabled = false);
              // Set video select to current video
              if (videoSelect && stream.video) videoSelect.value = stream.video;
            } else {
              statusSpan.textContent = 'Stopped';
              statusSpan.className = 'stream-status text-danger';
              startBtn && (startBtn.disabled = false);
              stopBtn && (stopBtn.disabled = true);
            }
          }
        }
      });
  }

  // Start/Stop handlers for each stream
  for (let i = 1; i <= streamCount; i++) {
    const startBtn = document.getElementById(`start-stream-btn-${i}`);
    const stopBtn = document.getElementById(`stop-stream-btn-${i}`);
    const urlInput = document.getElementById(`stream-url-${i}`);
    const videoSelect = document.getElementById(`stream-video-${i}`);
    const usernameInput = document.getElementById(`stream-username-${i}`);
    const passwordInput = document.getElementById(`stream-password-${i}`);

    if (startBtn && urlInput && videoSelect) {
      startBtn.onclick = function () {
        const video = videoSelect.value;
        let url = urlInput.value.trim();
        const username = usernameInput.value.trim();
        const password = passwordInput.value.trim();
        if (!video || !url) return;
        if (username && password) {
          url = url.replace(/^(rtsp:\/\/)(.*)$/i, (match, p1, p2) => {
            if (p2.match(/^([^@]+)@/)) {
              return p1 + username + ':' + password + '@' + p2.replace(/^([^@]+)@/, '');
            } else {
              return p1 + username + ':' + password + '@' + p2;
            }
          });
        }
        startBtn.disabled = true;
        fetch(`/api/rtsp/streams/start?video=${encodeURIComponent(video)}&url=${encodeURIComponent(url)}`, { method: 'POST' })
          .then(r => r.json())
          .then(() => {
            fetchStreams();
            startBtn.disabled = false;
          });
      };
    }
    if (stopBtn && urlInput) {
      stopBtn.onclick = function () {
        const url = urlInput.value.trim();
        stopBtn.disabled = true;
        fetch(`/api/rtsp/streams/stop?url=${encodeURIComponent(url)}`, { method: 'POST' })
          .then(r => r.json())
          .then(() => {
            fetchStreams();
            stopBtn.disabled = false;
          });
      };
    }
  }

  fetchVideos();
  fetchStreams();
  setInterval(fetchStreams, 5000);

  // Multi-select Start/Stop logic
  const startSelectedBtn = document.getElementById('start-selected-streams');
  const stopSelectedBtn = document.getElementById('stop-selected-streams');
  function getSelectedStreamIndices() {
    const indices = [];
    for (let i = 1; i <= streamCount; i++) {
      const cb = document.getElementById(`stream-select-${i}`);
      if (cb && cb.checked) indices.push(i);
    }
    return indices;
  }
  if (startSelectedBtn) {
    startSelectedBtn.onclick = function () {
      const indices = getSelectedStreamIndices();
      indices.forEach(i => {
        const startBtn = document.getElementById(`start-stream-btn-${i}`);
        if (startBtn && !startBtn.disabled) startBtn.click();
      });
    };
  }
  if (stopSelectedBtn) {
    stopSelectedBtn.onclick = function () {
      const indices = getSelectedStreamIndices();
      indices.forEach(i => {
        const stopBtn = document.getElementById(`stop-stream-btn-${i}`);
        if (stopBtn && !stopBtn.disabled) stopBtn.click();
      });
    };
  }
});
