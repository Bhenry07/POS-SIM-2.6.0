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
            'schedule_enabled': schedule.enabled if schedule else False
        }
        enhanced_statuses.append(enhanced_status)
    
    return {
        'total_schedules': len(schedules),
        'total_tasks': len(tasks),
        'active_jobs': len([s for s in enhanced_statuses if s.get('next_run_time')]),
        'job_statuses': enhanced_statuses
    }
