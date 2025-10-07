// Basic JS for Automation UI (demo only)
let currentEditSchedule = null;
let currentEditTask = null;

// Global error handler for debugging
window.addEventListener("error", function (event) {
  debug.error("ui", "Global error caught:", event.error);
  debug.error("ui", "Error message:", event.message);
  debug.error("ui", "Filename:", event.filename);
  debug.error("ui", "Line number:", event.lineno);
});

// Unhandled promise rejection handler
window.addEventListener("unhandledrejection", function (event) {
  debug.error("ui", "Unhandled promise rejection:", event.reason);
});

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
    // Fetch products for dropdown
    let products = [];
    try {
      const pRes = await fetch("/api/catalog");
      products = (await pRes.json()) || [];
    } catch (e) {
      console.warn("Could not fetch products:", e);
    }

    cfg.innerHTML = `
      <div class='mb-2'>
        <label for='taskTerminals'>Terminals</label>
        <input class='form-control' id='taskTerminals' placeholder='1, 2, 3 (comma separated)'>
        <small class='text-muted'>Which terminal IDs to simulate transactions on</small>
      </div>
      <div class='row mb-2'>
        <div class='col-6'>
          <label for='taskMinItems'>Min Items</label>
          <input type='number' class='form-control' id='taskMinItems' value='1' min='1'>
        </div>
        <div class='col-6'>
          <label for='taskMaxItems'>Max Items</label>
          <input type='number' class='form-control' id='taskMaxItems' value='5' min='1'>
        </div>
      </div>
      <div class='mb-2'>
        <label for='taskProducts'>Products (optional)</label>
        <select class='form-control' id='taskProducts' multiple size='4'>
          ${products
            .map(
              (p) => `<option value='${p.sku}'>${p.name} - $${p.price}</option>`
            )
            .join("")}
        </select>
        <small class='text-muted'>Leave empty to use random products. Hold Ctrl/Cmd to select multiple.</small>
      </div>
      <div class='mb-2'>
        <label for='taskDuration'>Duration (seconds)</label>
        <input type='number' class='form-control' id='taskDuration' value='60' min='1'>
        <small class='text-muted'>How long to keep generating transactions (3-8 seconds between each)</small>
      </div>
    `;
  } else if (type === "stream") {
    // Fetch configured streams (Stream 1-6) and their status
    let videos = [];
    let configuredStreams = [];
    try {
      const vRes = await fetch("/api/rtsp/videos");
      videos = (await vRes.json()).videos || [];
    } catch {}
    try {
      const cRes = await fetch("/api/rtsp/streams/configured");
      configuredStreams = (await cRes.json()).configured_streams || [];
    } catch {}

    cfg.innerHTML = `
      <div class='mb-2'>
        <label>RTSP Stream Selection</label>
        <div class='d-flex flex-wrap gap-2' id='streamCardContainer'>
          ${configuredStreams
            .map((stream) => {
              const statusIcon = stream.is_active ? " 🔴" : " ⚫";
              const statusText = stream.is_active
                ? ` (ACTIVE - ${stream.current_video || "Unknown Video"})`
                : " (Available)";
              return `
              <div class='card p-2 flex-grow-1' style='min-width:220px;max-width:260px;'>
                <div class='form-check'>
                  <input class='form-check-input stream-card-checkbox' type='checkbox' value='${stream.url}' id='streamCard_${stream.url}'>
                  <label class='form-check-label' for='streamCard_${stream.url}'>
                    <b>${stream.stream_name}</b> ${statusIcon}<br><small>${statusText}</small>
                  </label>
                </div>
              </div>
            `;
            })
            .join("")}
        </div>
        <div class='mt-2'>
          <label>Or enter custom RTSP URL(s):</label>
          <input class='form-control' id='taskUrl' placeholder='rtsp://hostname:port/path (comma separated for multiple)'>
        </div>
        <div id='streamVideoMapFields'></div>
        <div class='mt-2'>
          <small class='text-muted'>
            <a href='/rtsp' target='_blank'>📹 Open RTSP Streams Manager</a> to start/stop streams
          </small>
        </div>
      </div>
      <div class='mb-2'><label>Duration (seconds, optional)</label><input type='number' class='form-control' id='taskDuration'></div>
      <style>
        #streamCardContainer { max-height: 180px; overflow-y: auto; }
        .modal-footer.sticky-footer { position: sticky; bottom: 0; background: #fff; z-index: 10; }
      </style>
    `;
    setTimeout(() => {
      // Card-based selection logic
      const cardCheckboxes = document.querySelectorAll(".stream-card-checkbox");
      const urlInput = document.getElementById("taskUrl");
      const videoMapFields = document.getElementById("streamVideoMapFields");
      function getSelectedUrls() {
        let urls = Array.from(cardCheckboxes)
          .filter((cb) => cb.checked)
          .map((cb) => cb.value);
        if (urlInput && urlInput.value) {
          urls = urls.concat(
            urlInput.value
              .split(",")
              .map((u) => u.trim())
              .filter(Boolean)
          );
        }
        return [...new Set(urls)];
      }
      function renderVideoMapFields() {
        const urls = getSelectedUrls();
        videoMapFields.innerHTML = urls
          .map(
            (url) => `
          <div class='mb-2 d-flex align-items-center'>
            <span class='me-2' style='min-width:180px;word-break:break-all;'>${url}</span>
            <select class='form-select stream-video-map' data-url='${url}' style='max-width:300px;'>
              <option value=''>Select a video...</option>
              ${videos
                .map((v) => `<option value="${v}">${v}</option>`)
                .join("")}
            </select>
          </div>
        `
          )
          .join("");
      }
      cardCheckboxes.forEach((cb) => (cb.onchange = renderVideoMapFields));
      if (urlInput) urlInput.oninput = renderVideoMapFields;
      renderVideoMapFields();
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
    debug.time("ui", "renderStatus");
    const status = await fetchStatus();
    debug.automation("Status data received:", status);

    document.getElementById("totalSchedules").textContent =
      status.total_schedules;
    document.getElementById("totalTasks").textContent = status.total_tasks;
    document.getElementById("activeJobs").textContent = status.active_jobs;

    // Render job status table
    const tbody = document.getElementById("jobStatusTable");
    tbody.innerHTML = "";
    if (status.job_statuses && status.job_statuses.length > 0) {
      status.job_statuses.forEach((job) => {
        debug.automation("Processing job status:", job);
        const tr = document.createElement("tr");
        // Task name/type
        const taskCell = document.createElement("td");
        taskCell.textContent = job.task_name || job.task_id || "Unknown";
        tr.appendChild(taskCell);

        const typeCell = document.createElement("td");
        typeCell.textContent = job.task_type || "unknown";
        tr.appendChild(typeCell);

        // Schedule name
        const schedCell = document.createElement("td");
        schedCell.textContent = job.schedule_name || "Unknown";
        tr.appendChild(schedCell);

        // Last Run
        const lastRunCell = document.createElement("td");
        debug.automation(
          "Last run time for job:",
          job.task_id,
          "=",
          job.last_run_time
        );
        lastRunCell.textContent = job.last_run_time
          ? job.last_run_time.replace("T", " ").slice(0, 19)
          : "-";
        tr.appendChild(lastRunCell);

        // Next Run
        const nextRunCell = document.createElement("td");
        nextRunCell.textContent = job.next_run_time
          ? job.next_run_time.replace("T", " ").slice(0, 19)
          : "-";
        tr.appendChild(nextRunCell);

        // Trigger
        const triggerCell = document.createElement("td");
        triggerCell.textContent = job.trigger || "-";
        tr.appendChild(triggerCell);

        // Status
        const statusCell = document.createElement("td");
        if (job.next_run_time) {
          statusCell.innerHTML =
            '<span class="badge bg-success">Scheduled</span>';
        } else if (job.error) {
          statusCell.innerHTML = `<span class='badge bg-danger'>Error</span> <span title='${job.error}'>!</span>`;
        } else {
          statusCell.innerHTML =
            '<span class="badge bg-secondary">Inactive</span>';
        }
        tr.appendChild(statusCell);

        // Actions
        const actionsCell = document.createElement("td");
        if (job.next_run_time) {
          const cancelBtn = document.createElement("button");
          cancelBtn.className = "btn btn-sm btn-danger";
          cancelBtn.textContent = "Cancel";
          cancelBtn.onclick = async () => {
            cancelBtn.disabled = true;
            await cancelJob(job.task_id);
            renderStatus();
          };
          actionsCell.appendChild(cancelBtn);
        } else {
          actionsCell.innerHTML = "-";
        }
        tr.appendChild(actionsCell);

        tbody.appendChild(tr);
      });
    } else {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 8;
      td.className = "text-muted text-center";
      td.textContent = "No jobs scheduled.";
      tr.appendChild(td);
      tbody.appendChild(tr);
    }
    debug.timeEnd("ui", "renderStatus");
  } catch (e) {
    debug.error("ui", "Error fetching status:", e);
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
              <button class="btn btn-outline-primary btn-sm me-1" onclick="editTask('${t.id.replace(
                /'/g,
                "\\'"
              )}')">
                <i class="bi bi-pencil"></i> Edit
              </button>
              <button class="btn btn-outline-danger btn-sm" onclick="deleteTask('${t.id.replace(
                /'/g,
                "\\'"
              )}', '${t.type.replace(/'/g, "\\'")}')">
                <i class="bi bi-trash"></i> Delete
              </button>
              <button class="btn btn-outline-success btn-sm ms-1" onclick="testTask('${t.id.replace(
                /'/g,
                "\\'"
              )}', this)">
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
  console.log("Attempting to show modal:", id);
  const modalElement = document.getElementById(id);
  if (!modalElement) {
    console.error("Modal element not found:", id);
    return;
  }
  console.log("Modal element found:", modalElement);

  try {
    // Check if bootstrap is available
    if (typeof bootstrap === "undefined") {
      console.error("Bootstrap is not loaded");
      return;
    }

    const modal = new bootstrap.Modal(modalElement);
    console.log("Bootstrap modal created:", modal);
    modal.show();
    console.log("Modal show() called");
  } catch (error) {
    console.error("Error creating or showing modal:", error);
    // Fallback: try using data attributes and manual show
    try {
      modalElement.classList.add("show");
      modalElement.style.display = "block";
      modalElement.setAttribute("aria-hidden", "false");
      document.body.classList.add("modal-open");

      // Add backdrop
      const backdrop = document.createElement("div");
      backdrop.className = "modal-backdrop fade show";
      backdrop.id = "modal-backdrop-" + id;
      document.body.appendChild(backdrop);

      console.log("Manual modal show applied");
    } catch (fallbackError) {
      console.error("Manual modal show also failed:", fallbackError);
    }
  }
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
    debug.automation(`Testing task ${taskId}...`);

    const r = await fetch(`/api/automation/tasks/${taskId}/test`, {
      method: "POST",
    });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const result = await r.json();
    debug.automation(`Test task result:`, result);
  } catch (e) {
    debug.error("automation", "Failed to start test for task", taskId, e);
    alert(`Failed to test task: ${e.message}`);
  } finally {
    if (btn) btn.disabled = false;
    // Refresh status to reflect potential last_run update after test completion
    setTimeout(() => {
      debug.automation("Refreshing status after test (2s delay)...");
      renderStatus();
      renderTasks();
    }, 2000);
    // Also do a second refresh to make sure we catch the update
    setTimeout(() => {
      debug.automation("Refreshing status after test (5s delay)...");
      renderStatus();
      renderTasks();
    }, 5000);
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
  try {
    debug.ui("editTask called with taskId:", taskId);

    const tasks = await fetchTasks();
    const task = tasks.find((t) => t.id === taskId);
    if (!task) {
      console.error("Task not found:", taskId);
      alert("Task not found: " + taskId);
      return;
    }

    debug.ui("Found task:", task);
    currentEditTask = task;

    // Populate schedule dropdown first
    const schedSel = document.getElementById("taskSchedule");
    if (!schedSel) {
      console.error("taskSchedule element not found");
      alert(
        "Task schedule element not found - modal may not be properly initialized"
      );
      return;
    }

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
    const taskTypeEl = document.getElementById("taskType");
    const taskEnabledEl = document.getElementById("taskEnabled");

    if (taskTypeEl) {
      taskTypeEl.value = task.type;
    } else {
      console.warn("taskType element not found");
    }

    if (taskEnabledEl) {
      taskEnabledEl.checked = task.enabled;
    } else {
      console.warn("taskEnabled element not found");
    }

    // Render config fields and populate them
    await renderTaskConfigFields(task.type);

    // Populate config fields based on task type
    if (task.type === "transaction") {
      if (task.config.terminals) {
        const terminalsEl = document.getElementById("taskTerminals");
        if (terminalsEl) {
          terminalsEl.value = task.config.terminals.join(", ");
        } else {
          console.warn("taskTerminals element not found");
        }
      }
      if (task.config.min_items) {
        const minItemsEl = document.getElementById("taskMinItems");
        if (minItemsEl) {
          minItemsEl.value = task.config.min_items;
        } else {
          console.warn("taskMinItems element not found");
        }
      }
      if (task.config.max_items) {
        const maxItemsEl = document.getElementById("taskMaxItems");
        if (maxItemsEl) {
          maxItemsEl.value = task.config.max_items;
        } else {
          console.warn("taskMaxItems element not found");
        }
      }
      if (task.config.products && task.config.products.length > 0) {
        const productsSel = document.getElementById("taskProducts");
        if (productsSel) {
          Array.from(productsSel.options).forEach((option) => {
            option.selected = task.config.products.includes(option.value);
          });
        } else {
          console.warn("taskProducts element not found");
        }
      }
      if (task.config.duration_sec) {
        const durationEl = document.getElementById("taskDuration");
        if (durationEl) {
          durationEl.value = task.config.duration_sec;
        } else {
          console.warn("taskDuration element not found");
        }
      }
    } else if (task.type === "stream") {
      // Set selected streams and videos
      const urlDropdown = document.getElementById("taskUrlDropdown");
      const urlInput = document.getElementById("taskUrl");
      const videoMapFields = document.getElementById("streamVideoMapFields");
      if (task.config.stream_map && Array.isArray(task.config.stream_map)) {
        // Set selected streams in dropdown and input
        const urls = task.config.stream_map.map((sm) => sm.url);
        if (urlDropdown) {
          Array.from(urlDropdown.options).forEach((opt) => {
            opt.selected = urls.includes(opt.value);
          });
        }
        if (urlInput) {
          // Set custom URLs (those not in dropdown)
          const dropdownUrls = urlDropdown
            ? Array.from(urlDropdown.options).map((opt) => opt.value)
            : [];
          const customUrls = urls.filter((u) => !dropdownUrls.includes(u));
          urlInput.value = customUrls.join(", ");
        } else {
          console.warn("taskUrl element not found");
        }
        // Wait for video map fields to render, then set video selections
        setTimeout(() => {
          if (videoMapFields) {
            task.config.stream_map.forEach((sm) => {
              const sel = videoMapFields.querySelector(
                `select[data-url='${sm.url}']`
              );
              if (sel) sel.value = sm.video;
            });
          }
        }, 200);
      }
      if (task.config.duration_sec) {
        const durationEl = document.getElementById("taskDuration");
        if (durationEl) {
          durationEl.value = task.config.duration_sec;
        } else {
          console.warn("taskDuration element not found for stream task");
        }
      }
    }

    // Update modal title and show
    console.log("Setting modal title and attempting to show modal");
    const modalTitleEl = document.getElementById("taskModalTitle");
    if (modalTitleEl) {
      modalTitleEl.textContent = "Edit Task";
    } else {
      console.warn("taskModalTitle element not found");
    }
    showModal("taskModal");
    debug.ui("editTask function completed");
  } catch (error) {
    console.error("Error in editTask function:", error);
    alert("Error editing task: " + error.message);
  }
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

// Robust DOMContentLoaded/init logic
(function initAutomationUI() {
  function safeInit() {
    renderSchedules();
    renderTasks();
    renderStatus();

    // Auto-refresh status every 30 seconds
    setInterval(renderStatus, 30000);

    const refreshBtn = document.getElementById("refreshStatusBtn");
    if (refreshBtn)
      refreshBtn.onclick = () => {
        renderStatus();
      };

    const addScheduleBtn = document.getElementById("add-schedule-btn");
    if (addScheduleBtn)
      addScheduleBtn.onclick = () => {
        currentEditSchedule = null;
        document.getElementById("scheduleForm").reset();
        document.getElementById("scheduleModalTitle").textContent =
          "Add Schedule";
        // Hide interval field by default
        document.getElementById("intervalField").style.display = "none";
        showModal("scheduleModal");
      };

    const schedRecurrence = document.getElementById("schedRecurrence");
    if (schedRecurrence)
      schedRecurrence.onchange = function () {
        const intervalField = document.getElementById("intervalField");
        if (this.value === "interval") {
          intervalField.style.display = "block";
        } else {
          intervalField.style.display = "none";
        }
      };

    const saveScheduleBtn = document.getElementById("saveScheduleBtn");
    if (saveScheduleBtn)
      saveScheduleBtn.onclick = async () => {
        const name = document.getElementById("schedName").value;
        const start = document.getElementById("schedStart").value;
        const end = document.getElementById("schedEnd").value;
        const days = Array.from(
          document.getElementById("schedDays").selectedOptions
        ).map((o) => parseInt(o.value));
        const recurrence = document.getElementById("schedRecurrence").value;
        const enabled = document.getElementById("schedEnabled").checked;

        const payload = {
          id: currentEditSchedule
            ? currentEditSchedule.id
            : `sched_${Date.now()}`,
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

    const addTaskBtn = document.getElementById("add-task-btn");
    if (addTaskBtn)
      addTaskBtn.onclick = async () => {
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

        // Show modal first
        showModal("taskModal");

        // Then render config fields for the default task type
        const taskTypeEl = document.getElementById("taskType");
        if (taskTypeEl) {
          await renderTaskConfigFields(taskTypeEl.value);
        }
      };

    // Update config fields on type change
    const taskTypeSel = document.getElementById("taskType");
    if (taskTypeSel)
      taskTypeSel.onchange = function () {
        renderTaskConfigFields(this.value);
      };

    // Save Task
    const saveTaskBtn = document.getElementById("saveTaskBtn");
    if (saveTaskBtn)
      saveTaskBtn.onclick = async () => {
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
          config.duration_sec =
            parseInt(document.getElementById("taskDuration").value) ||
            undefined;
        } else if (type === "stream") {
          // Get URLs from multi-select and/or manual input
          const urlDropdown = document.getElementById("taskUrlDropdown");
          const urlInput = document.getElementById("taskUrl");
          let urls = [];
          if (urlDropdown) {
            urls = Array.from(urlDropdown.selectedOptions)
              .map((o) => o.value)
              .filter(Boolean);
          }
          if (urlInput && urlInput.value) {
            urls = urls.concat(
              urlInput.value
                .split(",")
                .map((u) => u.trim())
                .filter(Boolean)
            );
          }
          urls = [...new Set(urls)];
          // For each url, get selected video
          const videoMapFields = document.querySelectorAll(".stream-video-map");
          const stream_map = [];
          videoMapFields.forEach((sel) => {
            const url = sel.getAttribute("data-url");
            const video = sel.value;
            if (url && video) {
              stream_map.push({ url, video });
            }
          });
          config.stream_map = stream_map;
          config.duration_sec =
            parseInt(document.getElementById("taskDuration").value) ||
            undefined;
        }

        const payload = {
          id: currentEditTask ? currentEditTask.id : `task_${Date.now()}`,
          type,
          schedule_id,
          enabled,
          config,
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

        bootstrap.Modal.getInstance(
          document.getElementById("taskModal")
        ).hide();
        renderTasks();
        renderStatus();
      };
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", safeInit);
  } else {
    safeInit();
  }
})();
