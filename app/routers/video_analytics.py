# app/routers/video_analytics.py

"""
Video Analytics Router
Handles integration of video analytics system into POS-Sim-UI
Proxies requests to Node.js Express server running on port 3051
"""

import httpx
from fastapi import APIRouter, Request, HTTPException, UploadFile, File, Depends
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from pathlib import Path
import json
from typing import Optional

from app.utils.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from app.utils.auth import get_optional_current_user
from app.models.auth import User

router = APIRouter()

# Configuration
EXPRESS_BASE_URL = "http://localhost:3051"
TIMEOUT = 300.0  # 5 minutes for video uploads

# Define paths relative to the app
BASE_DIR = Path(__file__).resolve().parent.parent.parent
VIDEO_ANALYTICS_DIR = BASE_DIR / "app" / "modules" / "video_analytics"
UPLOADS_DIR = VIDEO_ANALYTICS_DIR / "uploads"
MODELS_DIR = VIDEO_ANALYTICS_DIR / "models"
TRAINING_DIR = VIDEO_ANALYTICS_DIR / "training"

# Ensure directories exist
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)
TRAINING_DIR.mkdir(parents=True, exist_ok=True)

# Jinja2 environment
import os
from jinja2 import Environment, FileSystemLoader

def get_app_base_path():
    import sys
    if getattr(sys, 'frozen', False):
        return getattr(sys, '_MEIPASS', os.getcwd())
    else:
        return os.getenv('APP_BASE_PATH', os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

env = Environment(
    loader=FileSystemLoader([
        os.path.join(get_app_base_path(), "app/templates"),
        os.path.join(get_app_base_path(), "app/templates/layouts")
    ]),
    auto_reload=True,
    cache_size=0
)


@router.get("/video-analytics", response_class=HTMLResponse)
async def video_analytics_page(
    request: Request,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Main video analytics page
    Renders the Jinja2 template with March Horizon theme
    """
    # Check authentication (optional - can be enforced if needed)
    # if not current_user:
    #     return RedirectResponse(url="/login")
    
    try:
        template = env.get_template("pages/video-analytics.html")
        return HTMLResponse(template.render(
            request=request,
            user=current_user,
            page_title="Video Analytics - AI Detection"
        ))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Template error: {str(e)}")


@router.api_route("/video-analytics/api/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_api_requests(
    path: str,
    request: Request,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Proxy API requests to Express server
    Forwards authentication headers and handles responses
    """
    try:
        # Build target URL
        target_url = f"{EXPRESS_BASE_URL}/api/{path}"
        
        # Get request body if present
        body = None
        if request.method in ["POST", "PUT", "PATCH"]:
            body = await request.body()
        
        # Forward headers (excluding host)
        headers = dict(request.headers)
        headers.pop("host", None)
        
        # Add user info if authenticated
        if current_user:
            headers["X-User-ID"] = str(current_user.id)
            headers["X-User-Name"] = str(current_user.username)
        
        # Make request to Express server
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            response = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                content=body,
                params=dict(request.query_params)
            )
        
        # Return response
        return JSONResponse(
            content=response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text,
            status_code=response.status_code,
            headers=dict(response.headers)
        )
    
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Request to video analytics service timed out")
    except httpx.ConnectError:
        raise HTTPException(status_code=503, detail="Video analytics service is not available. Please ensure the Node.js server is running on port 3051.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Proxy error: {str(e)}")


@router.post("/video-analytics/upload")
async def upload_video(
    request: Request,
    video: UploadFile = File(...),
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Handle video file uploads
    Forwards multipart data to Express server
    """
    try:
        # Prepare multipart data
        files = {
            "video": (video.filename, await video.read(), video.content_type)
        }
        
        # Add user info
        headers = {}
        if current_user:
            headers["X-User-ID"] = str(current_user.id)
            headers["X-User-Name"] = str(current_user.username)
        
        # Forward to Express
        target_url = f"{EXPRESS_BASE_URL}/api/upload"
        
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            response = await client.post(
                target_url,
                files=files,
                headers=headers
            )
        
        return JSONResponse(
            content=response.json(),
            status_code=response.status_code
        )
    
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Upload timed out")
    except httpx.ConnectError:
        raise HTTPException(status_code=503, detail="Video analytics service is not available")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload error: {str(e)}")


@router.get("/video-analytics/static/{path:path}")
async def serve_static_files(path: str):
    """
    Serve static files from video analytics (JS modules, CSS)
    """
    try:
        target_url = f"{EXPRESS_BASE_URL}/{path}"
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(target_url)
        
        return StreamingResponse(
            iter([response.content]),
            status_code=response.status_code,
            media_type=response.headers.get("content-type", "application/octet-stream")
        )
    
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Static file not found: {path}")


@router.get("/video-analytics/health")
async def check_video_analytics_service():
    """
    Health check for video analytics Express service
    """
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{EXPRESS_BASE_URL}/")
        
        return {
            "status": "healthy",
            "service": "video-analytics",
            "express_server": "running",
            "status_code": response.status_code
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "service": "video-analytics",
            "express_server": "not running",
            "error": str(e),
            "message": "Please start the Node.js Express server on port 3051"
        }
