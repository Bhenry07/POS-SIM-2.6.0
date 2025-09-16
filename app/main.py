# app/main.py

import json
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from jinja2 import Environment, FileSystemLoader

from app.utils.settings import settings, CONFIG_PATH, reload_settings_from_disk
# ✅ include API routers
from app.routers import config as cfg_router
from app.routers import catalog as catalog_router
from app.routers import transactions as tx_router
from app.routers import history as history_router
from app.routers import debug as debug_router
from app.routers import live as live_router  # if present in your tree
from app.routers import rtsp as rtsp_router
from app.routers import automation as automation_router

# ---------------- Jinja ----------------
env = Environment(loader=FileSystemLoader("app/templates"))
def render(name: str, **kwargs):
    tpl = env.get_template(name)
    return HTMLResponse(tpl.render(**kwargs))

def _effective_cfg() -> dict:
    persisted = {}
    try:
        if Path(CONFIG_PATH).exists():
            persisted = json.loads(Path(CONFIG_PATH).read_text(encoding="utf-8"))
    except Exception:
        persisted = {}
    snap = {k: v for k, v in settings.__dict__.items() if not k.startswith("_")}
    snap.update(persisted)
    return snap

# ---------------- App ----------------
app = FastAPI(title="POS-Sim-UI")

# static
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# ✅ include the routers so /api/* endpoints exist
app.include_router(cfg_router.router)
app.include_router(catalog_router.router)
app.include_router(tx_router.router)
app.include_router(history_router.router)
app.include_router(debug_router.router)
try:
    app.include_router(live_router.router)  # optional
except Exception:
    pass
app.include_router(rtsp_router.router)
app.include_router(automation_router.router)

# ---------------- Pages ----------------
@app.get("/")
def index_page(request: Request):
    return render("pages/index.html", page="index", cfg=_effective_cfg())

@app.get("/send")
def send_page(request: Request):
    return render("pages/send.html", page="send", cfg=_effective_cfg())

@app.get("/settings")
def settings_page(request: Request):
    return render("pages/settings.html", page="settings", cfg=_effective_cfg())

@app.get("/catalog")
def catalog_page(request: Request):
    return render("pages/catalog.html", page="catalog", cfg=_effective_cfg())

@app.get("/history")
def history_page(request: Request):
    return render("pages/history.html", page="history", cfg=_effective_cfg())

@app.get("/debug")
def debug_page(request: Request):
    return render("pages/debug.html", page="debug", cfg=_effective_cfg())


# ✅ add dashboard page (your template exists in the repo)
@app.get("/dashboard")
def dashboard_page(request: Request):
    return render("pages/dashboard.html", page="dashboard", cfg=_effective_cfg())


# RTSP Stream Manager UI
@app.get("/rtsp")
def rtsp_page(request: Request):
    return render("pages/rtsp.html", page="rtsp", cfg=_effective_cfg())

# Automation Scheduler UI
@app.get("/automation")
def automation_page(request: Request):
    return render("pages/automation.html", page="automation", cfg=_effective_cfg())

# (optional) quiet the robots 404 noise
@app.get("/robots.txt")
def robots():
    return PlainTextResponse("User-agent: *\nDisallow:\n", media_type="text/plain")


# ---------------- Startup ----------------
from app.services.automation.scheduler import scheduler
from app.services.automation.random_transaction import send_random_transaction
from app.services.automation.stream_coordinator import start_stream_automation
import asyncio

def schedule_single_task(task):
    """Schedule a single automation task"""
    from app.routers.automation import schedules
    
    if not task.enabled:
        return
    
    sched = next((s for s in schedules if s.id == task.schedule_id and s.enabled), None)
    if not sched:
        print(f"No enabled schedule found for task {task.id}")
        return
    
    print(f"Scheduling task {task.id} with recurrence: {sched.recurrence}")
    
    async def run_task():
        print(f"Running automation task {task.id} of type {task.type}")
        try:
            if task.type == 'transaction':
                cfg = task.config
                await send_random_transaction(
                    cfg.get('terminals', []),
                    cfg.get('min_items', 1),
                    cfg.get('max_items', 5),
                    cfg.get('products', [])
                )
                print(f"Transaction task {task.id} completed successfully")
            elif task.type == 'stream':
                cfg = task.config
                await start_stream_automation(cfg.get('video'), cfg.get('url'), cfg.get('duration_sec'))
                print(f"Stream task {task.id} completed successfully")

            # Update last_run timestamp for this task and persist
            from datetime import datetime
            try:
                from app.routers.automation import tasks as all_tasks, save_tasks as _save_tasks
                for i, t in enumerate(all_tasks):
                    if t.id == task.id:
                        all_tasks[i].last_run = datetime.now()
                        break
                _save_tasks(all_tasks)
            except Exception as persist_err:
                print(f"Warning: failed to persist last_run for task {task.id}: {persist_err}")
        except Exception as e:
            print(f"Error running task {task.id}: {e}")
    
    # Check if task should run based on time window (for interval scheduling)
    def should_run_now():
        from datetime import datetime, time as dt_time
        now = datetime.now().time()
        return sched.start_time <= now <= sched.end_time
    
    # Wrapper that checks time window for interval tasks
    def conditional_run():
        if sched.recurrence == 'interval':
            if should_run_now():
                asyncio.run(run_task())
            else:
                print(f"Task {task.id} skipped - outside time window ({sched.start_time} - {sched.end_time})")
        else:
            asyncio.run(run_task())
    
    try:
        if sched.recurrence == 'interval' and sched.interval_minutes:
            # For interval scheduling, run every N minutes and check time window
            print(f"Setting up interval scheduling: every {sched.interval_minutes} minutes between {sched.start_time} and {sched.end_time}")
            
            cron_kwargs = {
                'minute': f'*/{sched.interval_minutes}',  # Every N minutes
            }
            
            # Add day of week if specified
            if sched.days_of_week:
                cron_kwargs['day_of_week'] = ','.join(str(d) for d in sched.days_of_week)
            
            print(f"Interval cron kwargs: {cron_kwargs}")
            scheduler.add_cron_job(task.id, conditional_run, cron_kwargs)
            
        else:
            # Regular scheduling (once, daily, weekly)
            cron_kwargs = {
                'hour': sched.start_time.hour,
                'minute': sched.start_time.minute,
            }
            
            # Add day of week if specified
            if sched.days_of_week:
                cron_kwargs['day_of_week'] = ','.join(str(d) for d in sched.days_of_week)
            
            print(f"Regular cron kwargs: {cron_kwargs}")
            scheduler.add_cron_job(task.id, conditional_run, cron_kwargs)
            
        print(f"Successfully scheduled task {task.id}")
    except Exception as e:
        print(f"Error scheduling task {task.id}: {e}")

def schedule_automation_tasks():
    """Schedule all enabled automation tasks"""
    from app.routers.automation import tasks
    print(f"Scheduling {len(tasks)} automation tasks...")
    for task in tasks:
        schedule_single_task(task)

def reschedule_all_tasks():
    """Remove all scheduled tasks and reschedule them"""
    from app.routers.automation import tasks
    
    # Remove all existing jobs
    for task in tasks:
        try:
            scheduler.remove_job(task.id)
        except:
            pass
    
    # Reschedule all tasks
    schedule_automation_tasks()

@app.on_event("startup")
async def on_startup():
    reload_settings_from_disk()
    scheduler.start()
    schedule_automation_tasks()
