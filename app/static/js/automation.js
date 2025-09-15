// Basic JS for Automation UI (demo only)
async function fetchSchedules() {
  const r = await fetch('/api/automation/schedules');
  return await r.json();
}
async function fetchTasks() {
  const r = await fetch('/api/automation/tasks');
  return await r.json();
}
async function renderSchedules() {
  const list = document.getElementById('schedule-list');
  const schedules = await fetchSchedules();
  list.innerHTML = '';
  schedules.forEach(s => {
    const li = document.createElement('li');
    li.className = 'list-group-item';
    li.textContent = `${s.name} (${s.start_time} - ${s.end_time}) [${s.enabled ? 'Enabled' : 'Disabled'}]`;
    list.appendChild(li);
  });
}
async function renderTasks() {
  const list = document.getElementById('task-list');
  const tasks = await fetchTasks();
  list.innerHTML = '';
  tasks.forEach(t => {
    const li = document.createElement('li');
    li.className = 'list-group-item';
    li.textContent = `${t.type} (Schedule: ${t.schedule_id}) [${t.enabled ? 'Enabled' : 'Disabled'}]`;
    list.appendChild(li);
  });
}
document.addEventListener('DOMContentLoaded', () => {
  renderSchedules();
  renderTasks();
});
