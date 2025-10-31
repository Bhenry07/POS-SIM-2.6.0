from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path

router = APIRouter()
templates_dir = Path(__file__).parent.parent / "templates"
templates = Jinja2Templates(directory=str(templates_dir))

@router.get("/video-timeline-player", response_class=HTMLResponse)
async def video_timeline_player(request: Request):
    """Video Timeline Player - Testing Console"""
    return templates.TemplateResponse("pages/video-timeline-player.html", {"request": request})
