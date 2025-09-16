// Basic JS for Automation UI (demo only)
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

async function renderStatus() {
  try {
    const status = await fetchStatus();
    document.getElementById("totalSchedules").textContent = status.total_schedules;
    document.getElementById("totalTasks").textContent = status.total_tasks;
    document.getElementById("activeJobs").textContent = status.active_jobs;
    
    // Render job status table
    const tbody = document.getElementById("jobStatusTable");
    tbody.innerHTML = "";
    
    if (status.job_statuses.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" class="text-center text-muted">No scheduled jobs</td></tr>';
    } else {
      status.job_statuses.forEach(job => {
        const tr = document.createElement("tr");
        const nextRun = job.next_run_time ? new Date(job.next_run_time).toLocaleString() : 'Not scheduled';
        const statusBadge = job.next_run_time ? 
          '<span class="badge bg-success">Scheduled</span>' : 
          '<span class="badge bg-danger">Error</span>';
        
        tr.innerHTML = `
          <td>${job.task_name}</td>
          <td><span class="badge bg-info">${job.task_type}</span></td>
          <td>${job.schedule_name}</td>
          <td>${nextRun}</td>
          <td><small>${job.trigger}</small></td>
          <td>${statusBadge}</td>
        `;
        tbody.appendChild(tr);
      });
    }
  } catch (e) {
    console.error("Error fetching status:", e);
  }
}
async function renderSchedules() {
  const list = document.getElementById("schedule-list");
  const schedules = await fetchSchedules();
  list.innerHTML = "";
  schedules.forEach((s) => {
    const li = document.createElement("li");
    li.className = "list-group-item";
    li.textContent = `${s.name} (${s.start_time} - ${s.end_time}) [${
      s.enabled ? "Enabled" : "Disabled"
    }]`;
    list.appendChild(li);
  });
}
async function renderTasks() {
  const list = document.getElementById("task-list");
  const tasks = await fetchTasks();
  list.innerHTML = "";
  tasks.forEach((t) => {
    const li = document.createElement("li");
    li.className = "list-group-item";
    li.textContent = `${t.type} (Schedule: ${t.schedule_id}) [${
      t.enabled ? "Enabled" : "Disabled"
    }]`;
    list.appendChild(li);
  });
}

// Modal helpers
function showModal(id) {
  const modal = new bootstrap.Modal(document.getElementById(id));
  modal.show();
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
    document.getElementById("scheduleForm").reset();
    showModal("scheduleModal");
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
    const id = `sched_${Date.now()}`;
    const payload = {
      id,
      name,
      enabled,
      start_time: start,
      end_time: end,
      days_of_week: days,
      recurrence,
    };
    await fetch("/api/automation/schedules", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    bootstrap.Modal.getInstance(
      document.getElementById("scheduleModal")
    ).hide();
    renderSchedules();
    renderTasks();
    renderStatus(); // Refresh status after adding schedule
  };

  // Add Task
  document.getElementById("add-task-btn").onclick = async () => {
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
    showModal("taskModal");
  };

  // Dynamic config fields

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
      cfg.innerHTML = `
        <div class='mb-2'><label>Video Filename</label><input class='form-control' id='taskVideo'></div>
        <div class='mb-2'><label>RTSP URL</label><input class='form-control' id='taskUrl'></div>
        <div class='mb-2'><label>Duration (seconds, optional)</label><input type='number' class='form-control' id='taskDuration'></div>
      `;
    } else {
      cfg.innerHTML = "";
    }
  }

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
    const id = `task_${Date.now()}`;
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
    const payload = { id, type, schedule_id, config, enabled };
    await fetch("/api/automation/tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    bootstrap.Modal.getInstance(document.getElementById("taskModal")).hide();
    renderTasks();
    renderStatus(); // Refresh status after adding task
  };
});
