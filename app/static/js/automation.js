// Basic JS for Automation UI (demo only)
let currentEditSchedule = null;
let currentEditTask = null;

async function fetchSchedules() {
  const r = await fetch("/api/automation/schedules");
  return await r.json();
}
async function fetchTasks() {
  const r = await fetch("/api/automation/tasks");
  return await r.json();
}
async function fetchStatus() {
  const r = await fetch("/api/automation/status");
  return await r.json();
}

// Dynamic config fields for Task Modal (top-level for reuse)
async function renderTaskConfigFields(type) {
  const cfg = document.getElementById("taskConfigFields");
  if (type === "transaction") {
    // Fetch catalog for product picker
    let catalog = [];
    try {
      const r = await fetch("/api/catalog");
      catalog = await r.json();
    } catch {}
    cfg.innerHTML = `
      <div class='mb-2'><label>Terminals (comma separated)</label><input class='form-control' id='taskTerminals'></div>
      <div class='mb-2'><label>Min Items</label><input type='number' class='form-control' id='taskMinItems' value='1'></div>
      <div class='mb-2'><label>Max Items</label><input type='number' class='form-control' id='taskMaxItems' value='5'></div>
      <div class='mb-2'><label>Products to Include</label>
        <select class='form-select' id='taskProducts' multiple size='6'>
          ${catalog
            .map(
              (p) => `<option value="${p.sku}">${p.name} (${p.sku})</option>`
            )
            .join("")}
        </select>
        <small class='text-muted'>Hold Ctrl/Cmd to select multiple. Leave empty for random.</small>
      </div>
    `;
  } else if (type === "stream") {
    // Fetch available videos and RTSP URLs
    let videos = [];
    let rtspUrls = [];
    try {
      const vRes = await fetch("/api/rtsp/videos");
      videos = (await vRes.json()).videos || [];
    } catch {}
    try {
      const uRes = await fetch("/api/rtsp/rtsp_urls");
      rtspUrls = (await uRes.json()).rtsp_urls || [];
    } catch {}
    cfg.innerHTML = `
      <div class='mb-2'><label>Video Filename</label>
        <select class='form-select' id='taskVideo'>
          <option value=''>Select a video...</option>
          ${videos.map((v) => `<option value="${v}">${v}</option>`).join("")}
        </select>
      </div>
      <div class='mb-2'><label>RTSP URL</label>
        <select class='form-select' id='taskUrlDropdown'>
          <option value=''>Select or auto-populate...</option>
          ${rtspUrls.map((u) => `<option value="${u}">${u}</option>`).join("")}
        </select>
        <input class='form-control mt-1' id='taskUrl' placeholder='Or enter manually'>
      </div>
      <div class='mb-2'><label>Duration (seconds, optional)</label><input type='number' class='form-control' id='taskDuration'></div>
    `;
    // Wire up auto-populate: when video changes, set RTSP URL
    setTimeout(() => {
      const videoSel = document.getElementById("taskVideo");
      const urlInput = document.getElementById("taskUrl");
      const urlDropdown = document.getElementById("taskUrlDropdown");
      if (videoSel && urlInput) {
        videoSel.onchange = function () {
          if (videoSel.value) {
            urlInput.value = `rtsp://localhost:8554/${videoSel.value}`;
            // Also select matching dropdown if present
            if (urlDropdown) {
              for (let i = 0; i < urlDropdown.options.length; i++) {
                if (urlDropdown.options[i].value === urlInput.value) {
                  urlDropdown.selectedIndex = i;
                  break;
                }
              }
            }
          } else {
            urlInput.value = "";
            if (urlDropdown) urlDropdown.selectedIndex = 0;
          }
        };
      }
      if (urlDropdown && urlInput) {
        urlDropdown.onchange = function () {
          urlInput.value = urlDropdown.value;
        };
      }
    }, 100);
  } else {
    cfg.innerHTML = "";
  }
}

// Quick-create: open Task modal pre-selecting a schedule
async function newTaskForSchedule(scheduleId) {
  currentEditTask = null;

  // Populate schedule dropdown
  const schedSel = document.getElementById("taskSchedule");
  const schedules = await fetchSchedules();
  schedSel.innerHTML = "";
  schedules.forEach((s) => {
    const opt = document.createElement("option");
    opt.value = s.id;
    opt.textContent = s.name;
    opt.selected = s.id === scheduleId;
    schedSel.appendChild(opt);
  });

  // Reset and set defaults
  document.getElementById("taskForm").reset();
  document.getElementById("taskConfigFields").innerHTML = "";
  document.getElementById("taskType").value = "transaction";
  document.getElementById("taskEnabled").checked = true;
  await renderTaskConfigFields("transaction");
  document.getElementById("taskModalTitle").textContent = "Add Task";
  showModal("taskModal");
}

async function renderStatus() {
  try {
    const status = await fetchStatus();
    document.getElementById("totalSchedules").textContent =
      status.total_schedules;
    document.getElementById("totalTasks").textContent = status.total_tasks;
    document.getElementById("activeJobs").textContent = status.active_jobs;

    // Render job status table
    const tbody = document.getElementById("jobStatusTable");
    tbody.innerHTML = "";

    if (status.job_statuses.length === 0) {
      tbody.innerHTML =
        '<tr><td colspan="8" class="text-center text-muted">No scheduled jobs</td></tr>';
    } else {
      status.job_statuses.forEach((job) => {
        const tr = document.createElement("tr");
        const nextRun = job.next_run_time
          ? new Date(job.next_run_time).toLocaleString()
          : "Not scheduled";
        const lastRun = job.last_run_time
          ? new Date(job.last_run_time).toLocaleString()
          : "—";
        const statusBadge = job.next_run_time
          ? '<span class="badge bg-success">Scheduled</span>'
          : '<span class="badge bg-danger">Error</span>';

        tr.innerHTML = `
          <td>${job.task_name}</td>
          <td><span class="badge bg-info">${job.task_type}</span></td>
          <td>${job.schedule_name}</td>
          <td>${lastRun}</td>
          <td>${nextRun}</td>
          <td><small>${job.trigger}</small></td>
          <td>${statusBadge}</td>
          <td>
            <button class="btn btn-sm btn-outline-danger" ${
              job.next_run_time ? "" : "disabled"
            } onclick="cancelJob('${job.task_id}')">
              <i class="bi bi-x-circle"></i> Cancel
            </button>
          </td>
          <td>
            <button class="btn btn-sm btn-outline-success" onclick="testTask('${
              job.task_id
            }', this)">
              <i class="bi bi-play-circle"></i> Test
            </button>
          </td>
        `;
        tbody.appendChild(tr);
      });
    }
  } catch (e) {
    console.error("Error fetching status:", e);
  }
}
async function renderSchedules() {
  const container = document.getElementById("schedule-list");
  const schedules = await fetchSchedules();

  if (schedules.length === 0) {
    container.innerHTML =
      '<div class="text-muted">No schedules yet. Click "Add Schedule" to create one.</div>';
    return;
  }

  container.innerHTML = schedules
    .map(
      (s) => `
    <div class="card mb-2">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-start">
          <div>
            <h6 class="card-title mb-1">${s.name}</h6>
            <small class="text-muted">
              ${s.start_time} - ${s.end_time}<br>
              ${
                s.recurrence === "interval"
                  ? `${s.recurrence} (${s.interval_minutes} min)`
                  : s.recurrence
              } | ${
        s.enabled
          ? '<span class="badge bg-success">Enabled</span>'
          : '<span class="badge bg-secondary">Disabled</span>'
      }
            </small>
          </div>
          <div class="btn-group btn-group-sm">
            <button class="btn btn-outline-primary btn-sm me-1" onclick="editSchedule('${
              s.id
            }')">
              <i class="bi bi-pencil"></i> Edit
            </button>
            <button class="btn btn-outline-danger btn-sm" onclick="deleteSchedule('${
              s.id
            }', '${s.name}')">
              <i class="bi bi-trash"></i> Delete
            </button>
            <button class="btn btn-outline-success btn-sm ms-1" onclick="testSchedule('${
              s.id
            }', this)">
              <i class="bi bi-play-circle"></i> Test
            </button>
            <button class="btn btn-outline-secondary btn-sm ms-1" onclick="newTaskForSchedule('${
              s.id
            }')">
              <i class="bi bi-plus-circle"></i> New Task
            </button>
          </div>
        </div>
      </div>
    </div>
  `
    )
    .join("");
}

async function renderTasks() {
  const container = document.getElementById("task-list");
  const tasks = await fetchTasks();
  const schedules = await fetchSchedules();

  if (tasks.length === 0) {
    container.innerHTML =
      '<div class="text-muted">No tasks yet. Click "Add Task" to create one.</div>';
    return;
  }

  container.innerHTML = tasks
    .map((t) => {
      const schedule = schedules.find((s) => s.id === t.schedule_id);
      const scheduleName = schedule ? schedule.name : "Unknown Schedule";
      const needsSchedule = !schedule;

      return `
      <div class="card mb-2">
        <div class="card-body">
          <div class="d-flex justify-content-between align-items-start">
            <div>
              <h6 class="card-title mb-1">
                <span class="badge bg-info">${t.type}</span> Task
              </h6>
              <small class="text-muted">
                Schedule: ${scheduleName}<br>
                ${
                  t.enabled
                    ? '<span class="badge bg-success">Enabled</span>'
                    : '<span class="badge bg-secondary">Disabled</span>'
                }
              </small>
            </div>
            <div class="btn-group btn-group-sm">
              <button class="btn btn-outline-primary btn-sm me-1" onclick="editTask('${
                t.id
              }')">
                <i class="bi bi-pencil"></i> Edit
              </button>
              <button class="btn btn-outline-danger btn-sm" onclick="deleteTask('${
                t.id
              }', '${t.type}')">
                <i class="bi bi-trash"></i> Delete
              </button>
              <button class="btn btn-outline-success btn-sm ms-1" onclick="testTask('${
                t.id
              }', this)">
                <i class="bi bi-play-circle"></i> Test
              </button>
              ${
                needsSchedule
                  ? `<button class="btn btn-outline-secondary btn-sm ms-1" onclick="editTask('${t.id}')">
                      <i class="bi bi-link-45deg"></i> Set Schedule
                    </button>`
                  : ""
              }
            </div>
          </div>
        </div>
      </div>
    `;
    })
    .join("");
}

// Modal helpers
function showModal(id) {
  const modal = new bootstrap.Modal(document.getElementById(id));
  modal.show();
}

async function cancelJob(taskId) {
  try {
    await fetch(`/api/automation/jobs/${taskId}`, { method: "DELETE" });
    // After cancelling the job, refresh UI
    renderStatus();
    renderTasks();
  } catch (e) {
    console.error("Failed to cancel job", e);
  }
}

async function testTask(taskId, btn) {
  try {
    if (btn) btn.disabled = true;
    const r = await fetch(`/api/automation/tasks/${taskId}/test`, {
      method: "POST",
    });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
  } catch (e) {
    console.error("Failed to start test for task", taskId, e);
  } finally {
    if (btn) btn.disabled = false;
    // Refresh status to reflect potential last_run update soon after
    setTimeout(() => {
      renderStatus();
      renderTasks();
    }, 1000);
  }
}

async function testSchedule(scheduleId, btn) {
  try {
    if (btn) btn.disabled = true;
    const r = await fetch(`/api/automation/schedules/${scheduleId}/test`, {
      method: "POST",
    });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
  } catch (e) {
    console.error("Failed to start test for schedule", scheduleId, e);
  } finally {
    if (btn) btn.disabled = false;
    setTimeout(() => {
      renderStatus();
      renderTasks();
    }, 1000);
  }
}

// Edit/Delete functions
async function editSchedule(scheduleId) {
  const schedules = await fetchSchedules();
  const schedule = schedules.find((s) => s.id === scheduleId);
  if (!schedule) return;

  currentEditSchedule = schedule;

  // Populate form
  document.getElementById("schedName").value = schedule.name;
  document.getElementById("schedStart").value = schedule.start_time;
  document.getElementById("schedEnd").value = schedule.end_time;
  document.getElementById("schedRecurrence").value = schedule.recurrence;
  document.getElementById("schedEnabled").checked = schedule.enabled;

  // Handle interval field
  const intervalField = document.getElementById("intervalField");
  if (schedule.recurrence === "interval") {
    intervalField.style.display = "block";
    if (schedule.interval_minutes) {
      document.getElementById("schedInterval").value =
        schedule.interval_minutes;
    }
  } else {
    intervalField.style.display = "none";
  }

  // Set selected days
  const daysSelect = document.getElementById("schedDays");
  Array.from(daysSelect.options).forEach((option) => {
    option.selected = schedule.days_of_week.includes(parseInt(option.value));
  });

  // Update modal title and show
  document.getElementById("scheduleModalTitle").textContent = "Edit Schedule";
  showModal("scheduleModal");
}

async function deleteSchedule(scheduleId, scheduleName) {
  document.getElementById(
    "deleteMessage"
  ).textContent = `Are you sure you want to delete the schedule "${scheduleName}"? This will also delete all associated tasks.`;

  document.getElementById("confirmDeleteBtn").onclick = async () => {
    await fetch(`/api/automation/schedules/${scheduleId}`, {
      method: "DELETE",
    });
    bootstrap.Modal.getInstance(document.getElementById("deleteModal")).hide();
    renderSchedules();
    renderTasks();
    renderStatus();
  };

  showModal("deleteModal");
}

async function editTask(taskId) {
  const tasks = await fetchTasks();
  const task = tasks.find((t) => t.id === taskId);
  if (!task) return;

  currentEditTask = task;

  // Populate schedule dropdown first
  const schedSel = document.getElementById("taskSchedule");
  const schedules = await fetchSchedules();
  schedSel.innerHTML = "";
  schedules.forEach((s) => {
    const opt = document.createElement("option");
    opt.value = s.id;
    opt.textContent = s.name;
    opt.selected = s.id === task.schedule_id;
    schedSel.appendChild(opt);
  });

  // Set task type and enabled status
  document.getElementById("taskType").value = task.type;
  document.getElementById("taskEnabled").checked = task.enabled;

  // Render config fields and populate them
  await renderTaskConfigFields(task.type);

  // Populate config fields based on task type
  if (task.type === "transaction") {
    if (task.config.terminals) {
      document.getElementById("taskTerminals").value =
        task.config.terminals.join(", ");
    }
    if (task.config.min_items) {
      document.getElementById("taskMinItems").value = task.config.min_items;
    }
    if (task.config.max_items) {
      document.getElementById("taskMaxItems").value = task.config.max_items;
    }
    if (task.config.products && task.config.products.length > 0) {
      const productsSel = document.getElementById("taskProducts");
      Array.from(productsSel.options).forEach((option) => {
        option.selected = task.config.products.includes(option.value);
      });
    }
  } else if (task.type === "stream") {
    if (task.config.video) {
      document.getElementById("taskVideo").value = task.config.video;
    }
    if (task.config.url) {
      document.getElementById("taskUrl").value = task.config.url;
    }
    if (task.config.duration_sec) {
      document.getElementById("taskDuration").value = task.config.duration_sec;
    }
  }

  // Update modal title and show
  document.getElementById("taskModalTitle").textContent = "Edit Task";
  showModal("taskModal");
}

async function deleteTask(taskId, taskType) {
  document.getElementById(
    "deleteMessage"
  ).textContent = `Are you sure you want to delete the ${taskType} task?`;

  document.getElementById("confirmDeleteBtn").onclick = async () => {
    await fetch(`/api/automation/tasks/${taskId}`, { method: "DELETE" });
    bootstrap.Modal.getInstance(document.getElementById("deleteModal")).hide();
    renderTasks();
    renderStatus();
  };

  showModal("deleteModal");
}

// Add Schedule
document.addEventListener("DOMContentLoaded", () => {
  renderSchedules();
  renderTasks();
  renderStatus();

  // Auto-refresh status every 30 seconds
  setInterval(renderStatus, 30000);

  document.getElementById("refreshStatusBtn").onclick = () => {
    renderStatus();
  };

  document.getElementById("add-schedule-btn").onclick = () => {
    currentEditSchedule = null;
    document.getElementById("scheduleForm").reset();
    document.getElementById("scheduleModalTitle").textContent = "Add Schedule";
    // Hide interval field by default
    document.getElementById("intervalField").style.display = "none";
    showModal("scheduleModal");
  };

  // Handle recurrence change to show/hide interval field
  document.getElementById("schedRecurrence").onchange = function () {
    const intervalField = document.getElementById("intervalField");
    if (this.value === "interval") {
      intervalField.style.display = "block";
    } else {
      intervalField.style.display = "none";
    }
  };
  document.getElementById("saveScheduleBtn").onclick = async () => {
    const name = document.getElementById("schedName").value;
    const start = document.getElementById("schedStart").value;
    const end = document.getElementById("schedEnd").value;
    const days = Array.from(
      document.getElementById("schedDays").selectedOptions
    ).map((o) => parseInt(o.value));
    const recurrence = document.getElementById("schedRecurrence").value;
    const enabled = document.getElementById("schedEnabled").checked;

    const payload = {
      id: currentEditSchedule ? currentEditSchedule.id : `sched_${Date.now()}`,
      name,
      enabled,
      start_time: start,
      end_time: end,
      days_of_week: days,
      recurrence,
    };

    // Add interval if recurrence is interval
    if (recurrence === "interval") {
      payload.interval_minutes = parseInt(
        document.getElementById("schedInterval").value
      );
    }

    const method = currentEditSchedule ? "PUT" : "POST";
    const url = currentEditSchedule
      ? `/api/automation/schedules/${currentEditSchedule.id}`
      : "/api/automation/schedules";

    await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    bootstrap.Modal.getInstance(
      document.getElementById("scheduleModal")
    ).hide();
    renderSchedules();
    renderTasks();
    renderStatus(); // Refresh status after saving schedule
  };

  // Add Task
  document.getElementById("add-task-btn").onclick = async () => {
    currentEditTask = null;

    // Populate schedule dropdown
    const schedSel = document.getElementById("taskSchedule");
    const schedules = await fetchSchedules();
    schedSel.innerHTML = "";
    schedules.forEach((s) => {
      const opt = document.createElement("option");
      opt.value = s.id;
      opt.textContent = s.name;
      schedSel.appendChild(opt);
    });
    // Reset form
    document.getElementById("taskForm").reset();
    document.getElementById("taskConfigFields").innerHTML = "";
    document.getElementById("taskModalTitle").textContent = "Add Task";
    showModal("taskModal");
  };

  // Dynamic config fields moved to top level

  // Show config fields immediately on modal open
  document
    .getElementById("add-task-btn")
    .addEventListener("click", async () => {
      await renderTaskConfigFields(document.getElementById("taskType").value);
    });

  // Update config fields on type change
  document.getElementById("taskType").onchange = function () {
    renderTaskConfigFields(this.value);
  };

  // Save Task
  document.getElementById("saveTaskBtn").onclick = async () => {
    const type = document.getElementById("taskType").value;
    const schedule_id = document.getElementById("taskSchedule").value;
    const enabled = document.getElementById("taskEnabled").checked;

    let config = {};
    if (type === "transaction") {
      config.terminals = document
        .getElementById("taskTerminals")
        .value.split(",")
        .map((s) => s.trim())
        .filter(Boolean);
      config.min_items = parseInt(
        document.getElementById("taskMinItems").value
      );
      config.max_items = parseInt(
        document.getElementById("taskMaxItems").value
      );
      // Get selected products
      const productsSel = document.getElementById("taskProducts");
      config.products = Array.from(productsSel.selectedOptions).map(
        (o) => o.value
      );
    } else if (type === "stream") {
      config.video = document.getElementById("taskVideo").value;
      config.url = document.getElementById("taskUrl").value;
      config.duration_sec =
        parseInt(document.getElementById("taskDuration").value) || undefined;
    }

    const payload = {
      id: currentEditTask ? currentEditTask.id : `task_${Date.now()}`,
      type,
      schedule_id,
      config,
      enabled,
    };

    const method = currentEditTask ? "PUT" : "POST";
    const url = currentEditTask
      ? `/api/automation/tasks/${currentEditTask.id}`
      : "/api/automation/tasks";

    await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    bootstrap.Modal.getInstance(document.getElementById("taskModal")).hide();
    renderTasks();
    renderStatus(); // Refresh status after saving task
  };
});
