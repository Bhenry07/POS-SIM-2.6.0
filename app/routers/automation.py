from fastapi import APIRouter, HTTPException
from app.models.automation import Schedule, AutomationTask
from typing import List
from pathlib import Path
import json

router = APIRouter(prefix="/api/automation", tags=["automation"])

# File-based persistence
AUTOMATION_DIR = Path("data/automation")
SCHEDULES_FILE = AUTOMATION_DIR / "schedules.json"
TASKS_FILE = AUTOMATION_DIR / "tasks.json"

AUTOMATION_DIR.mkdir(exist_ok=True)

def load_schedules() -> List[Schedule]:
    if SCHEDULES_FILE.exists():
        try:
            data = json.loads(SCHEDULES_FILE.read_text(encoding="utf-8"))
            return [Schedule(**s) for s in data]
        except Exception:
            return []
    return []

def save_schedules(schedules: List[Schedule]):
    data = [s.model_dump() for s in schedules]
    SCHEDULES_FILE.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")

def load_tasks() -> List[AutomationTask]:
    if TASKS_FILE.exists():
        try:
            data = json.loads(TASKS_FILE.read_text(encoding="utf-8"))
            return [AutomationTask(**t) for t in data]
        except Exception:
            return []
    return []

def save_tasks(tasks: List[AutomationTask]):
    data = [t.model_dump() for t in tasks]
    TASKS_FILE.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")

# Load from disk on module import
schedules = load_schedules()
tasks = load_tasks()

@router.get("/schedules", response_model=List[Schedule])
def list_schedules():
    return schedules

@router.post("/schedules", response_model=Schedule)
def add_schedule(schedule: Schedule):
    schedules.append(schedule)
    save_schedules(schedules)
    # Reschedule all tasks to pick up new schedule
    from app.main import reschedule_all_tasks
    reschedule_all_tasks()
    return schedule

@router.get("/tasks", response_model=List[AutomationTask])
def list_tasks():
    return tasks

@router.post("/tasks", response_model=AutomationTask)
def add_task(task: AutomationTask):
    tasks.append(task)
    save_tasks(tasks)
    # Schedule this specific task if enabled
    from app.main import schedule_single_task
    schedule_single_task(task)
    return task

@router.put("/schedules/{schedule_id}", response_model=Schedule)
def update_schedule(schedule_id: str, updated_schedule: Schedule):
    for i, schedule in enumerate(schedules):
        if schedule.id == schedule_id:
            schedules[i] = updated_schedule
            save_schedules(schedules)
            # Reschedule all tasks to pick up updated schedule
            from app.main import reschedule_all_tasks
            reschedule_all_tasks()
            return updated_schedule
    raise HTTPException(status_code=404, detail="Schedule not found")

@router.delete("/schedules/{schedule_id}")
def delete_schedule(schedule_id: str):
    global schedules, tasks
    # Collect task IDs tied to this schedule BEFORE mutating list
    task_ids_to_remove = [t.id for t in tasks if t.schedule_id == schedule_id]

    # Remove scheduled jobs for those tasks immediately
    try:
        from app.services.automation.scheduler import scheduler
        for tid in task_ids_to_remove:
            try:
                scheduler.remove_job(tid)
            except Exception:
                pass
    except Exception:
        # Scheduler not available; continue with deletion
        pass

    # Remove the schedule
    schedules = [s for s in schedules if s.id != schedule_id]
    save_schedules(schedules)

    # Remove all tasks associated with this schedule
    tasks = [t for t in tasks if t.schedule_id != schedule_id]
    save_tasks(tasks)

    # Reschedule all remaining tasks
    from app.main import reschedule_all_tasks
    reschedule_all_tasks()

    return {"message": "Schedule and associated tasks deleted", "removed_jobs": task_ids_to_remove}

@router.put("/tasks/{task_id}", response_model=AutomationTask)
def update_task(task_id: str, updated_task: AutomationTask):
    for i, task in enumerate(tasks):
        if task.id == task_id:
            tasks[i] = updated_task
            save_tasks(tasks)
            # Reschedule this specific task
            from app.main import schedule_single_task
            schedule_single_task(updated_task)
            return updated_task
    raise HTTPException(status_code=404, detail="Task not found")

@router.delete("/tasks/{task_id}")
def delete_task(task_id: str):
    global tasks
    # Remove the task
    tasks = [t for t in tasks if t.id != task_id]
    save_tasks(tasks)
    
    # Remove this task from scheduler
    from app.services.automation.scheduler import scheduler
    scheduler.remove_job(task_id)
    
    return {"message": "Task deleted"}

@router.delete("/jobs/{task_id}")
def cancel_job(task_id: str, disable: bool = True):
    """Cancel a scheduled job by task_id. Optionally disable the task."""
    from app.services.automation.scheduler import scheduler
    try:
        scheduler.remove_job(task_id)
        removed = True
    except Exception:
        removed = False

    # Optionally disable the task so it won't be rescheduled later
    if disable:
        for i, t in enumerate(tasks):
            if t.id == task_id:
                tasks[i].enabled = False
                break
        save_tasks(tasks)

    return {"message": "Job cancelled", "task_id": task_id, "removed": removed, "disabled": disable}

@router.get("/status")
def get_automation_status():
    """Get status of all scheduled automation jobs"""
    from app.services.automation.scheduler import scheduler
    job_statuses = scheduler.get_job_status()
    
    # Enhance with task/schedule info
    enhanced_statuses = []
    for job_status in job_statuses:
        task_id = job_status['task_id']
        task = next((t for t in tasks if t.id == task_id), None)
        schedule = None
        if task:
            schedule = next((s for s in schedules if s.id == task.schedule_id), None)
        
        enhanced_status = {
            **job_status,
            'task_name': f"{task.type} task" if task else "Unknown",
            'task_type': task.type if task else "unknown",
            'schedule_name': schedule.name if schedule else "Unknown",
            'task_enabled': task.enabled if task else False,
            'schedule_enabled': schedule.enabled if schedule else False,
            'last_run_time': (task.last_run.isoformat() if task and getattr(task, 'last_run', None) else None)
        }
        enhanced_statuses.append(enhanced_status)
    
    return {
        'total_schedules': len(schedules),
        'total_tasks': len(tasks),
        'active_jobs': len([s for s in enhanced_statuses if s.get('next_run_time')]),
        'job_statuses': enhanced_statuses
    }
