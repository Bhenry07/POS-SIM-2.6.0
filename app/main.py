# app/main.py

import os
import json
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException, UploadFile, File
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
from app.routers import terminal_control as terminal_control_router
from app.routers import users as users_router
from app.routers import profiles as profiles_router
from app.routers import permissions as permissions_router
from app.routers import auth as auth_router
from app.routers import user_settings as user_settings_router
from app.routers import transaction_parser as transaction_parser_router
from app.routers import analytics as analytics_router
from app.routers import enhanced_analysis as enhanced_analysis_router
from app.routers import analytics_feeds as analytics_feeds_router
from app.routers import system as system_router
from app.routers import health as health_router
from app.routers import log_config as log_config_router
from app.routers import service_control as service_control_router
from app.routers import reports as reports_router
from app.routes import replay_routes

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
    loader=FileSystemLoader([
        os.path.join(get_app_base_path(), "app/templates"),
        os.path.join(get_app_base_path(), "app/templates/layouts")
    ]),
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
import time

class PerformanceMonitoringMiddleware(BaseHTTPMiddleware):
    """
    Middleware to monitor request performance and log slow requests
    Helps identify blocking operations that could cause event loop issues
    """
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        
        # Log slow requests (over 2 seconds)
        if process_time > 2.0:
            logger.warning(
                f"Slow request detected: {request.method} {request.url.path} "
                f"took {process_time:.2f}s"
            )
        
        # Add performance header
        response.headers["X-Process-Time"] = str(process_time)
        return response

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

# Add middleware in correct order (last added = first executed)
# Add debug statistics middleware
from app.services.debug.middleware import DebugStatsMiddleware
app.add_middleware(DebugStatsMiddleware)

# Add authentication middleware
app.add_middleware(AuthenticationMiddleware)

# Add performance monitoring middleware (executes first)
app.add_middleware(PerformanceMonitoringMiddleware)

# static
app.mount("/static", StaticFiles(directory=os.path.join(get_app_base_path(), "app/static")), name="static")

# Mount data directory for direct access to config files (dev mode)
data_path = os.path.join(get_app_base_path(), "data")
if os.path.exists(data_path):
    app.mount("/data", StaticFiles(directory=data_path), name="data")

# Mount docs directory for wiki pages
docs_path = os.path.join(get_app_base_path(), "docs")
if os.path.exists(docs_path):
    app.mount("/docs", StaticFiles(directory=docs_path, html=True), name="docs")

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
app.include_router(terminal_control_router.router)
app.include_router(users_router.router)
app.include_router(profiles_router.router)
app.include_router(permissions_router.router)
app.include_router(auth_router.router)
app.include_router(user_settings_router.router)
app.include_router(system_router.router)
app.include_router(health_router.router)
app.include_router(log_config_router.router)
app.include_router(service_control_router.router)

# Video synchronization router
from app.routers import video_sync as video_sync_router
app.include_router(video_sync_router.router)

# Video analysis router
from app.routers import video_analysis as video_analysis_router
app.include_router(video_analysis_router.router)

# Transaction replay router
app.include_router(replay_routes.router)

# Video library router (staging and assignment)
from app.routers import video_library as video_library_router
app.include_router(video_library_router.router)

# Transaction parser router
app.include_router(transaction_parser_router.router)

# Video player router (dynamic transaction generation)
from app.routers import video_player as video_player_router
app.include_router(video_player_router.router)

# Timeline player router (testing console)
from app.routers import timeline_player as timeline_player_router
app.include_router(timeline_player_router.router)

# Analytics router (AI detection and transaction generation)
app.include_router(analytics_router.router)
app.include_router(enhanced_analysis_router.router)

# Analytics feeds router (Bridge System - AI-driven feeds)
app.include_router(analytics_feeds_router.router)

# Reports router (Admin log analysis and issue reporting)
app.include_router(reports_router.router)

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

@app.get("/services")
def services_page(request: Request):
    return render("pages/services.html", page="services", cfg=_effective_cfg())

# Admin Reports page - Log analysis and system health
@app.get("/reports")
def reports_page(request: Request):
    return render("pages/reports.html", page="reports", cfg=_effective_cfg())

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

# RTSP Stream Settings UI
@app.get("/rtsp-settings")
def rtsp_settings_page(request: Request):
    return render("rtsp_settings.html", page="rtsp-settings", cfg=_effective_cfg())

# Admin System Control Panel (Admin only)
@app.get("/admin/system")
def admin_system_page(request: Request):
    return render("admin_system.html", page="admin-system", cfg=_effective_cfg())

# Automation Scheduler UI
@app.get("/automation")
def automation_page(request: Request):
    return render("pages/automation.html", page="automation", cfg=_effective_cfg())

# Multi-Vertical Management UI
@app.get("/multi-vertical-management")
def multi_vertical_management_page(request: Request):
    return render("pages/multi-vertical-management.html", page="multi-vertical-management", cfg=_effective_cfg())

# Multi-Vertical Management UI (route alias)
@app.get("/multi-vertical")
def multi_vertical_page(request: Request):
    return render("pages/multi-vertical-management.html", page="multi-vertical", cfg=_effective_cfg())

# Notifications Settings UI
@app.get("/notifications")
def notifications_page(request: Request):
    return render("pages/notifications.html", page="notifications", cfg=_effective_cfg())

# AI Video Cue Analysis Interface
@app.get("/ai-video-cue")
def ai_video_cue_page(request: Request):
    """AI Video Cue Analysis Interface - Auto-detect transaction moments in videos"""
    return render("pages/ai-video-cue.html", page="ai-video-cue", cfg=_effective_cfg())

# AI Video Cue Analysis Interface V2 - Simplified version
@app.get("/ai-video-cue-v2")
def ai_video_cue_v2_page(request: Request):
    """AI Video Cue Analysis Interface V2 - Simplified with better progress tracking"""
    return render("pages/ai-video-cue-v2.html", page="ai-video-cue-v2", cfg=_effective_cfg())

# Bulk Video Analysis Interface
@app.get("/bulk-video-analysis")
def bulk_video_analysis_page(request: Request):
    """Bulk Video Analysis Interface - Upload and analyze multiple videos"""
    return render("pages/bulk-video-analysis.html", page="bulk-video-analysis", cfg=_effective_cfg())

# AI Video Analytics Interface - NEW
@app.get("/analytics")
def analytics_page(request: Request):
    """AI Video Analytics - Person/object detection with transaction generation"""
    return render("pages/analytics.html", page="analytics", cfg=_effective_cfg())

# Analytics Feeds Interface - NEW (Bridge System)
@app.get("/analytics-feeds")
def analytics_feeds_page(request: Request):
    """Analytics Feeds - Manage AI-driven video feeds with auto-generated transactions"""
    return render("pages/analytics_feeds.html", page="analytics-feeds", cfg=_effective_cfg())

# Enhanced Analysis Interface - NEW (Improved AI Detection)
@app.get("/enhanced-analysis")
def enhanced_analysis_page(request: Request):
    """Enhanced Analysis - Advanced AI transaction detection with YOLO and behavioral analysis"""
    return render("pages/enhanced-analysis.html", page="enhanced-analysis", cfg=_effective_cfg())

# Enhanced Analysis v3 - Streamlined workflow
@app.get("/enhanced-analysis-v3")
def enhanced_analysis_v3_page(request: Request):
    """Enhanced Analysis v3 - Streamlined, step-based UX for running AI analysis"""
    return render("pages/enhanced-analysis-v3.html", page="enhanced-analysis-v3", cfg=_effective_cfg())

# Unified Workflow - Complete end-to-end workflow
@app.get("/unified-workflow")
def unified_workflow_page(request: Request):
    """Unified Workflow - Complete video-to-stream pipeline in one interface"""
    return render("pages/unified-workflow.html", page="unified-workflow", cfg=_effective_cfg())

# V3 Control Center - THE unified interface
@app.get("/v3")
def v3_control_center_page(request: Request):
    """V3 Control Center - Unified hub for verticals, videos, analysis, and stream control"""
    return render("pages/v3-control-center.html", page="v3", cfg=_effective_cfg())

# Video Library Interface - Staging and Assignment
@app.get("/video-library")
def video_library_page(request: Request):
    """Video Library Interface - Review analyzed videos and assign to verticals"""
    return render("pages/video-library.html", page="video-library", cfg=_effective_cfg())

# Video Metadata Viewer - Visualize detected data
@app.get("/video-metadata-viewer")
def video_metadata_viewer_page(request: Request):
    """Video Metadata Viewer - Visualize detected transaction cues and video analysis data"""
    return render("pages/video-metadata-viewer.html", page="video-metadata-viewer", cfg=_effective_cfg())

# Transaction Data Parser Interface
@app.get("/transaction-data-parser")
def transaction_data_parser_page(request: Request):
    """Transaction Data Parser - Parse and import transaction data from various formats"""
    return render("pages/transaction-data-parser.html", page="transaction-data-parser", cfg=_effective_cfg())

# Transaction Replay Studio Interface
@app.get("/replay-studio")
def replay_studio_page(request: Request):
    """Transaction Replay Studio - Sync pre-recorded transactions with video playback"""
    return render("pages/transaction-replay-simple.html", page="replay-studio", cfg=_effective_cfg())

# Dynamic Transaction Player - Generates realistic transactions synced with video
@app.get("/video-player")
def video_player_page(request: Request):
    """Dynamic Transaction Player - Generate and send realistic transactions with video playback"""
    return render("video_player.html", page="video-player", cfg=_effective_cfg())

# Video upload endpoint for AI analysis - Uses staging directory
@app.post("/ai-video-cue/upload")
async def upload_video_for_analysis(video_file: UploadFile = File(...)):
    """Upload a video file for AI analysis - saves to staging area"""
    try:
        # Save uploaded file to staging directory (raw folder)
        staging_dir = Path(__file__).parent.parent / "data" / "video_staging" / "raw"
        staging_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = staging_dir / video_file.filename
        
        # Save the uploaded file
        with open(file_path, "wb") as buffer:
            content = await video_file.read()
            buffer.write(content)
        
        return {
            "success": True,
            "filename": video_file.filename,
            "message": f"Video uploaded to staging area: {video_file.filename}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

# Vertical Creation Wizard - DISABLED
# @app.get("/vertical-creation-wizard")
# def vertical_creation_wizard_page(request: Request):
#     return render("pages/vertical-creation-wizard.html", page="vertical-creation-wizard", cfg=_effective_cfg())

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
    print("[STARTUP] Database initialized")
    
    # Load settings and start scheduler
    reload_settings_from_disk()
    scheduler.start()
    schedule_automation_tasks()
    
    # Start health monitoring
    try:
        from app.services.health_monitor import health_monitor
        await health_monitor.start_monitoring()
        print("[STARTUP] Health monitoring started")
    except Exception as e:
        print(f"[STARTUP] Failed to start health monitor: {e}")
    
    # Start file system watchdog
    try:
        from app.services.file_watchdog import start_file_watchdog
        await start_file_watchdog()
        print("[STARTUP] File watchdog started")
    except Exception as e:
        print(f"[STARTUP] Failed to start file watchdog: {e}")

@app.on_event("shutdown")
async def on_shutdown():
    import asyncio
    
    # Stop file watchdog
    try:
        from app.services.file_watchdog import stop_file_watchdog
        await stop_file_watchdog()
        print("[SHUTDOWN] File watchdog stopped")
    except Exception as e:
        print(f"[SHUTDOWN] Failed to stop file watchdog: {e}")
    
    # Stop health monitoring
    try:
        from app.services.health_monitor import health_monitor
        await health_monitor.stop_monitoring()
        print("[SHUTDOWN] Health monitoring stopped")
    except Exception as e:
        print(f"[SHUTDOWN] Failed to stop health monitor: {e}")
    
    # Cancel all running background tasks
    try:
        tasks = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        if tasks:
            print(f"[SHUTDOWN] Cancelling {len(tasks)} background tasks...")
            for task in tasks:
                task.cancel()
            # Wait for tasks to complete cancellation
            await asyncio.gather(*tasks, return_exceptions=True)
            print("[SHUTDOWN] Background tasks cancelled")
    except Exception as e:
        print(f"[SHUTDOWN] Error cancelling tasks: {e}")
    
    # Shutdown the scheduler
    try:
        scheduler.shutdown(wait=False)
        print("[SHUTDOWN] Scheduler stopped")
    except Exception as e:
        print(f"[SHUTDOWN] Failed to stop scheduler: {e}")
    
    # Close database connections
    await close_db()
    print("[SHUTDOWN] Database connections closed")
