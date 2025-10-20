# app/main.py

import os
import json
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from jinja2 import Environment, FileSystemLoader

from app.utils.settings import settings, CONFIG_PATH, reload_settings_from_disk
from app.utils.database import init_db, close_db
# ✅ include API routers
from app.routers import config as cfg_router
from app.routers import catalog as catalog_router
from app.routers import transactions as tx_router
from app.routers import history as history_router
from app.routers import debug as debug_router
from app.routers import live as live_router  # if present in your tree
from app.routers import rtsp as rtsp_router
from app.routers import automation as automation_router
from app.routers import verticals as verticals_router
from app.routers import vertical_feeds as vertical_feeds_router
from app.routers import vertical_control as vertical_control_router
from app.routers import users as users_router
from app.routers import profiles as profiles_router
from app.routers import permissions as permissions_router
from app.routers import auth as auth_router
from app.routers import user_settings as user_settings_router

# ---------------- Jinja ----------------
def get_app_base_path():
    import os
    import sys
    if getattr(sys, 'frozen', False):
        # Running as compiled executable - use PyInstaller's temp directory
        return getattr(sys, '_MEIPASS', os.getcwd())
    else:
        # Running as script - use environment override or parent directory
        return os.getenv('APP_BASE_PATH', os.path.dirname(os.path.dirname(__file__)))

env = Environment(
    loader=FileSystemLoader(os.path.join(get_app_base_path(), "app/templates")),
    auto_reload=True,
    cache_size=0  # Disable template caching for development
)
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

# ---------------- Authentication Middleware ----------------
from fastapi.responses import RedirectResponse
from starlette.middleware.base import BaseHTTPMiddleware

class AuthenticationMiddleware(BaseHTTPMiddleware):
    """
    Middleware to check authentication on all requests
    Redirects to /login if not authenticated
    In dev mode, bypasses authentication checks
    """
    async def dispatch(self, request: Request, call_next):
        # Check if development mode is enabled
        from app.utils.settings import settings
        if settings.dev_mode:
            # Dev mode: bypass authentication for all routes except logout
            if not request.url.path.startswith("/api/auth/logout"):
                response = await call_next(request)
                return response
        
        # Define public routes that don't require authentication
        public_routes = [
            "/login",
            "/api/auth/login",
            "/api/auth/dev-login",
            "/api/auth/dev-mode-status",
            "/api/auth/logout",
            "/static",
            "/robots.txt",
        ]
        
        # Check if the request path is public
        path = request.url.path
        is_public = any(path.startswith(route) for route in public_routes)
        
        if is_public:
            # Allow public routes
            response = await call_next(request)
            return response
        
        # Check for authentication token
        token = request.cookies.get("access_token")
        
        if not token:
            # Not authenticated - redirect to login for HTML pages
            if path.startswith("/api/"):
                # Return 401 for API routes
                from fastapi.responses import JSONResponse
                return JSONResponse(
                    status_code=401,
                    content={"detail": "Not authenticated"}
                )
            else:
                # Redirect to login for HTML pages
                return RedirectResponse(url="/login", status_code=302)
        
        # Verify token
        from app.utils.auth import decode_token
        payload = decode_token(token)
        
        if not payload:
            # Invalid or expired token - redirect to login
            if path.startswith("/api/"):
                from fastapi.responses import JSONResponse
                return JSONResponse(
                    status_code=401,
                    content={"detail": "Invalid or expired token"}
                )
            else:
                response = RedirectResponse(url="/login", status_code=302)
                response.delete_cookie("access_token")
                return response
        
        # Token is valid, proceed with request
        response = await call_next(request)
        return response

# Add authentication middleware
app.add_middleware(AuthenticationMiddleware)

# Add debug statistics middleware
from app.services.debug.middleware import DebugStatsMiddleware
app.add_middleware(DebugStatsMiddleware)

# static
app.mount("/static", StaticFiles(directory=os.path.join(get_app_base_path(), "app/static")), name="static")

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
app.include_router(verticals_router.router)
app.include_router(vertical_feeds_router.router)
app.include_router(vertical_control_router.router)
app.include_router(users_router.router)
app.include_router(profiles_router.router)
app.include_router(permissions_router.router)
app.include_router(auth_router.router)
app.include_router(user_settings_router.router)

# ✅ Register structured error handlers
from fastapi import HTTPException
from fastapi.responses import HTMLResponse
from app.utils.structured_exceptions import (
    StructuredHTTPException, 
    structured_error_handler, 
    generic_error_handler, 
    internal_error_handler
)

# Register error handlers
app.add_exception_handler(StructuredHTTPException, structured_error_handler)
app.add_exception_handler(HTTPException, generic_error_handler)
app.add_exception_handler(Exception, internal_error_handler)

# Add custom error pages for common HTTP errors
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """Custom 404 page with helpful navigation and search"""
    try:
        return HTMLResponse(
            content=Path(os.path.join(get_app_base_path(), "app/templates/errors/404.html")).read_text(encoding='utf-8'),
            status_code=404
        )
    except Exception as e:
        # Fallback to simple HTML if template fails
        return HTMLResponse(
            content="""
            <!DOCTYPE html>
            <html><head><title>404 - Page Not Found</title></head>
            <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                <h1>404 - Page Not Found</h1>
                <p>The page you're looking for doesn't exist.</p>
                <a href="/">Go to Dashboard</a>
            </body></html>
            """,
            status_code=404
        )

@app.exception_handler(403)
async def forbidden_handler(request: Request, exc):
    """Custom 403 page with permission information"""
    try:
        return HTMLResponse(
            content=Path(os.path.join(get_app_base_path(), "app/templates/errors/403.html")).read_text(encoding='utf-8'),
            status_code=403
        )
    except Exception as e:
        return HTMLResponse(
            content="""
            <!DOCTYPE html>
            <html><head><title>403 - Access Forbidden</title></head>
            <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                <h1>403 - Access Forbidden</h1>
                <p>You don't have permission to access this resource.</p>
                <a href="/">Go to Dashboard</a>
            </body></html>
            """,
            status_code=403
        )

@app.exception_handler(405)
async def method_not_allowed_handler(request: Request, exc):
    """Custom 405 page with HTTP method guidance"""
    try:
        return HTMLResponse(
            content=Path(os.path.join(get_app_base_path(), "app/templates/errors/405.html")).read_text(encoding='utf-8'),
            status_code=405
        )
    except Exception as e:
        return HTMLResponse(
            content="""
            <!DOCTYPE html>
            <html><head><title>405 - Method Not Allowed</title></head>
            <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                <h1>405 - Method Not Allowed</h1>
                <p>The HTTP method you used is not allowed for this endpoint.</p>
                <a href="/">Go to Dashboard</a>
            </body></html>
            """,
            status_code=405
        )

@app.exception_handler(500)
async def internal_error_handler_page(request: Request, exc):
    """Custom 500 page with incident tracking"""
    try:
        return HTMLResponse(
            content=Path(os.path.join(get_app_base_path(), "app/templates/errors/500.html")).read_text(encoding='utf-8'),
            status_code=500
        )
    except Exception as e:
        return HTMLResponse(
            content="""
            <!DOCTYPE html>
            <html><head><title>500 - Internal Server Error</title></head>
            <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                <h1>500 - Internal Server Error</h1>
                <p>Something went wrong on our end. Please try again later.</p>
                <a href="/">Go to Dashboard</a>
            </body></html>
            """,
            status_code=500
        )

# ---------------- Pages ----------------
# Login page (no authentication required)
@app.get("/login")
def login_page(request: Request):
    try:
        return HTMLResponse(Path(os.path.join(get_app_base_path(), "app/templates/login.html")).read_text(encoding='utf-8'))
    except Exception as e:
        # Fallback login form if template fails
        return HTMLResponse("""
        <!DOCTYPE html>
        <html><head><title>Login - POS Simulator</title></head>
        <body style="font-family: Arial, sans-serif; max-width: 400px; margin: 100px auto; padding: 20px;">
            <h2>Login</h2>
            <form method="post" action="/login">
                <div style="margin-bottom: 15px;">
                    <label>Username:</label><br>
                    <input type="text" name="username" required style="width: 100%; padding: 8px;">
                </div>
                <div style="margin-bottom: 15px;">
                    <label>Password:</label><br>
                    <input type="password" name="password" required style="width: 100%; padding: 8px;">
                </div>
                <button type="submit" style="background: #007bff; color: white; padding: 10px 20px; border: none; cursor: pointer;">Login</button>
            </form>
        </body></html>
        """)

@app.get("/")
def index_page(request: Request):
    # Redirect to Dashboard as the landing page
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/dashboard", status_code=302)

@app.get("/dashboard")
def dashboard_page(request: Request):
    return render("pages/dashboard.html", page="dashboard")

@app.get("/profile")
def profile_page(request: Request):
    return render("pages/profile.html", page="profile")

@app.get("/user-settings")
def user_settings_page(request: Request):
    return render("pages/user-settings.html", page="user-settings")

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

@app.get("/debug2")
def debug2_page(request: Request):
    return render("pages/debug2.html", page="debug2", cfg=_effective_cfg())

# Debug 2 - V2 Sidebar Layout Version
@app.get("/debug2-v2")
def debug2_v2_page(request: Request):
    return render("pages/debug2_v2.html", page="debug2-v2", cfg=_effective_cfg())

@app.get("/ux-testing")
def ux_testing_page(request: Request):
    return render("pages/ux_testing.html", page="ux-testing", cfg=_effective_cfg())

# Archive routes for v1 and v3 designs
@app.get("/ux-testing-v1")
def ux_testing_v1_page(request: Request):
    return render("archive/ux_testing_v1.html", page="ux-testing-v1", cfg=_effective_cfg())

@app.get("/ux-testing-v3")
def ux_testing_v3_page(request: Request):
    return render("archive/ux_testing_v3.html", page="ux-testing-v3", cfg=_effective_cfg())

# Example page demonstrating sidebar layout v2 system
@app.get("/example")
def example_page(request: Request):
    return render("pages/example_page.html", page="example", cfg=_effective_cfg())


# ✅ add dashboard page (your template exists in the repo)
@app.get("/dashboard")
def dashboard_page(request: Request):
    return render("pages/dashboard.html", page="dashboard", cfg=_effective_cfg())

# User Management page (includes Users and Profiles tabs)
@app.get("/users")
def users_page(request: Request):
    return render("pages/users.html", page="users", cfg=_effective_cfg())

# User Management page v2 - REDESIGNED
@app.get("/users2")
def users2_page(request: Request):
    return render("pages/users2.html", page="users", cfg=_effective_cfg())

# RTSP Stream Manager UI
@app.get("/rtsp")
def rtsp_page(request: Request):
    return render("pages/rtsp.html", page="rtsp", cfg=_effective_cfg())

# Automation Scheduler UI
@app.get("/automation")
def automation_page(request: Request):
    return render("pages/automation.html", page="automation", cfg=_effective_cfg())

# Multi-Vertical Management UI
@app.get("/multi-vertical-management")
def multi_vertical_management_page(request: Request):
    return render("pages/multi-vertical-management.html", page="multi-vertical-management", cfg=_effective_cfg())

# Vertical Creation Wizard - DISABLED
# @app.get("/vertical-creation-wizard")
# def vertical_creation_wizard_page(request: Request):
#     return render("pages/vertical-creation-wizard.html", page="vertical-creation-wizard", cfg=_effective_cfg())

# Old Multi-Vertical Management UI (for comparison)
@app.get("/multi-vertical-management-old")
def multi_vertical_management_old_page(request: Request):
    return render("pages/old-multi-vertical-management.html", page="multi-vertical-management", cfg=_effective_cfg())

# Legacy verticals route (redirect to new name)
@app.get("/verticals")
def verticals_page_redirect(request: Request):
    return render("pages/multi-vertical-management.html", page="multi-vertical-management", cfg=_effective_cfg())

# Vertical Catalog Editor
@app.get("/verticals/{vertical_type}/catalog")
def vertical_catalog_editor(request: Request, vertical_type: str):
    return render("pages/catalog-editor.html", page="catalog-editor", vertical_type=vertical_type, cfg=_effective_cfg())

# Vertical Configuration Editor
@app.get("/verticals/{vertical_type}/edit")
def vertical_config_editor(request: Request, vertical_type: str):
    return render("pages/vertical-config-editor.html", page="vertical-config-editor", vertical_type=vertical_type, cfg=_effective_cfg())

# Legacy/alternate route for the vertical configuration editor
# Some docs and links may still point to /vertical-config-editor/{vertical_type}
@app.get("/vertical-config-editor/{vertical_type}")
def vertical_config_editor_legacy(request: Request, vertical_type: str):
    return render("pages/vertical-config-editor.html", page="vertical-config-editor", vertical_type=vertical_type, cfg=_effective_cfg())

# Vertical Control Center - Advanced Stream & Transaction Management
@app.get("/vertical-control")
def vertical_control_center(request: Request):
    return render("pages/vertical_control.html", page="vertical-control", cfg=_effective_cfg())

# (optional) quiet the robots 404 noise
@app.get("/robots.txt")
def robots():
    return PlainTextResponse("User-agent: *\nDisallow:\n", media_type="text/plain")


# ---------------- Startup ----------------
from app.services.automation.scheduler import scheduler
from app.services.automation.random_transaction import send_random_transaction
from app.services.automation.transaction_coordinator import start_transaction_automation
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
                await start_transaction_automation(
                    cfg.get('terminals', []),
                    cfg.get('min_items', 1),
                    cfg.get('max_items', 5),
                    cfg.get('products', []),
                    cfg.get('duration_sec'),
                    cfg.get('vertical_type')  # Pass vertical type
                )
                print(f"Transaction task {task.id} completed successfully")
            elif task.type == 'stream':
                cfg = task.config
                print(f"Stream task config: {cfg}")
                duration_sec = cfg.get('duration_sec') if cfg else None
                stream_map = cfg.get('stream_map') if cfg and 'stream_map' in cfg else None
                # If stream_map is present and is a list of {url, video}, use it
                if stream_map and isinstance(stream_map, list):
                    from app.services.automation.stream_coordinator import start_stream_map_automation
                    await start_stream_map_automation(stream_map, duration_sec)
                else:
                    # Fallback to old logic: single or multiple urls, one video
                    video = cfg.get('video') if cfg else ''
                    urls = cfg.get('urls') if cfg and 'urls' in cfg else None
                    url = cfg.get('url') if cfg and 'url' in cfg else None
                    url_list = []
                    if urls and isinstance(urls, list):
                        url_list = urls
                    elif url:
                        url_list = [url]
                    print(f"Stream task parameters: video='{video}', urls={url_list}, duration={duration_sec}")
                    from app.services.automation.stream_coordinator import start_multiple_streams_automation
                    await start_multiple_streams_automation(str(video), url_list, duration_sec)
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
            # Use IntervalTrigger for true interval scheduling
            print(f"Setting up interval scheduling: every {sched.interval_minutes} minutes (IntervalTrigger)")
            from datetime import datetime, time as dt_time
            now = datetime.now()
            # Optionally, use sched.start_time as the first allowed time (today), else start now
            start_dt = None
            if sched.start_time:
                today = now.date()
                start_dt = datetime.combine(today, sched.start_time)
                if start_dt < now:
                    # If start time is earlier than now, start immediately
                    start_dt = now
            else:
                start_dt = now
            # Optionally, use sched.end_time as end_date (today)
            end_dt = None
            if sched.end_time:
                today = now.date()
                end_dt = datetime.combine(today, sched.end_time)
                if end_dt <= start_dt:
                    end_dt = None  # Don't set end if before start
            print(f"IntervalTrigger: minutes={sched.interval_minutes}, start_date={start_dt}, end_date={end_dt}")
            scheduler.add_interval_job(task.id, conditional_run, sched.interval_minutes, start_date=start_dt, end_date=end_dt)
            
        else:
            # Regular scheduling (once, daily, weekly)
            cron_kwargs = {
                'hour': sched.start_time.hour,
                'minute': sched.start_time.minute,
            }
            
            # Add day of week if specified
            if sched.days_of_week:
                cron_kwargs["day_of_week"] = ",".join(str(int(d)) for d in sched.days_of_week)
            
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
    # Initialize database
    await init_db()
    print("✅ Database initialized")
    
    # Load settings and start scheduler
    reload_settings_from_disk()
    scheduler.start()
    schedule_automation_tasks()

@app.on_event("shutdown")
async def on_shutdown():
    # Close database connections
    await close_db()
    print("✅ Database connections closed")
