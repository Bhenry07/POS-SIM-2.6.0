from fastapi import APIRouter, HTTPException
from app.models.automation import Schedule, AutomationTask
from typing import List
from pathlib import Path
import json
import asyncio
from datetime import datetime

router = APIRouter(prefix="/api/automation", tags=["automation"])

# File-based persistence
def get_base_dir():
    """Get the base directory for the application"""
    import os, sys
    if getattr(sys, 'frozen', False):
        return Path(os.getcwd())
    else:
        return Path(__file__).parent.parent.parent

AUTOMATION_DIR = get_base_dir() / "data" / "automation"
SCHEDULES_FILE = AUTOMATION_DIR / "schedules.json"
TASKS_FILE = AUTOMATION_DIR / "tasks.json"

AUTOMATION_DIR.mkdir(parents=True, exist_ok=True)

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
        
        last_run_val = getattr(task, 'last_run', None)
        last_run_time = last_run_val.isoformat() if last_run_val else None
        enhanced_status = {
            **job_status,
            'task_name': f"{task.type} task" if task else "Unknown",
            'task_type': task.type if task else "unknown",
            'schedule_name': schedule.name if schedule else "Unknown",
            'task_enabled': task.enabled if task else False,
            'schedule_enabled': schedule.enabled if schedule else False,
            'last_run_time': last_run_time
        }
        enhanced_statuses.append(enhanced_status)
    
    return {
        'total_schedules': len(schedules),
        'total_tasks': len(tasks),
        'active_jobs': len([s for s in enhanced_statuses if s.get('next_run_time')]),
        'job_statuses': enhanced_statuses
    }


# -------- Run/Test endpoints --------
async def _run_task_once(task: AutomationTask):
    """Run a single task once and update last_run on completion."""
    try:
        if task.type == 'transaction':
            from app.services.automation.transaction_coordinator import start_transaction_automation
            cfg = task.config or {}
            await start_transaction_automation(
                cfg.get('terminals', []),
                cfg.get('min_items', 1),
                cfg.get('max_items', 5),
                cfg.get('products', []),
                cfg.get('duration_sec'),
                cfg.get('vertical_type')  # Pass vertical type
            )
        elif task.type == 'stream':
            from app.services.automation.stream_coordinator import start_stream_map_automation, start_stream_automation, start_multiple_streams_automation
            cfg = task.config or {}
            print(f"Test running stream task {task.id} with config: {cfg}")
            duration_sec = cfg.get('duration_sec')
            stream_map = cfg.get('stream_map') if 'stream_map' in cfg else None
            if stream_map and isinstance(stream_map, list):
                await start_stream_map_automation(stream_map, duration_sec)
            else:
                # Fallback to old logic: single or multiple urls, one video
                video = cfg.get('video') if 'video' in cfg else ''
                urls = cfg.get('urls') if 'urls' in cfg else None
                url = cfg.get('url') if 'url' in cfg else None
                url_list = []
                if urls and isinstance(urls, list):
                    url_list = urls
                elif url:
                    url_list = [url]
                print(f"Stream parameters: video='{video}', urls={url_list}, duration={duration_sec}")
                await start_multiple_streams_automation(str(video), url_list, duration_sec)
        # Update last_run and persist
        for i, t in enumerate(tasks):
            if t.id == task.id:
                tasks[i].last_run = datetime.now()
                break
        save_tasks(tasks)
    except Exception as e:
        # Do not raise in background task
        print(f"Error running task {task.id} via test endpoint: {e}")


@router.post("/tasks/{task_id}/test")
async def test_task(task_id: str):
    """Trigger an immediate single run of a specific task in the background."""
    task = next((t for t in tasks if t.id == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    # Run in background so the API returns quickly
    asyncio.create_task(_run_task_once(task))
    return {"message": "Task test started", "task_id": task_id}


@router.post("/schedules/{schedule_id}/test")
async def test_schedule(schedule_id: str):
    """Trigger an immediate single run of all enabled tasks under a schedule (background)."""
    schedule = next((s for s in schedules if s.id == schedule_id), None)
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    related = [t for t in tasks if t.schedule_id == schedule_id and t.enabled]
    if not related:
        return {"message": "No enabled tasks for this schedule", "schedule_id": schedule_id, "started": 0}
    for t in related:
        asyncio.create_task(_run_task_once(t))
    return {"message": "Schedule test started", "schedule_id": schedule_id, "started": len(related)}

@router.post("/reschedule")
def reschedule_all():
    """Force reschedule all automation tasks"""
    from app.main import reschedule_all_tasks
    reschedule_all_tasks()
    return {"message": "All automation tasks rescheduled"}

@router.post("/schedules/{schedule_id}/start")
def start_schedule(schedule_id: str):
    """Start/activate all tasks for a specific schedule"""
    schedule = next((s for s in schedules if s.id == schedule_id), None)
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    
    # Enable the schedule if not already enabled
    if not schedule.enabled:
        for i, s in enumerate(schedules):
            if s.id == schedule_id:
                schedules[i].enabled = True
                break
        save_schedules(schedules)
    
    # Enable and schedule all tasks for this schedule
    related_tasks = [t for t in tasks if t.schedule_id == schedule_id]
    scheduled_count = 0
    
    for task in related_tasks:
        if not task.enabled:
            # Enable the task
            for i, t in enumerate(tasks):
                if t.id == task.id:
                    tasks[i].enabled = True
                    break
        
        # Schedule the task
        from app.main import schedule_single_task
        schedule_single_task(task)
        scheduled_count += 1
    
    if scheduled_count > 0:
        save_tasks(tasks)
    
    return {
        "message": f"Started schedule {schedule_id}",
        "tasks_scheduled": scheduled_count,
        "schedule_enabled": True
    }
