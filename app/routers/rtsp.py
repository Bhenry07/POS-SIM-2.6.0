from fastapi import APIRouter, Query, UploadFile, File
from fastapi.responses import JSONResponse
from app.services.rtsp_streamer import rtsp_manager, VIDEO_DIR
import shutil
import os

router = APIRouter(prefix="/api/rtsp", tags=["rtsp"])

@router.get("/videos")
def list_videos():
    return JSONResponse({"videos": rtsp_manager.list_videos()})

@router.get("/streams")
def list_streams():
    return JSONResponse({"streams": rtsp_manager.list_streams()})

@router.get("/streams/active")
def list_active_streams():
    """Get currently active/running streams with status"""
    active_streams = rtsp_manager.list_streams()
    return JSONResponse({"active_streams": active_streams})

@router.get("/streams/configured")
def list_configured_streams():
    """Get all 6 configured stream slots with their current status"""
    active_streams = rtsp_manager.list_streams()
    active_urls = {stream['url'] for stream in active_streams}
    
    configured_streams = []
    for i in range(1, 7):
        stream_url = f"rtsp://127.0.0.1:8554/stream{i}"
        is_active = stream_url in active_urls
        
        # Find the active stream info if it exists
        active_info = None
        if is_active:
            active_info = next((s for s in active_streams if s['url'] == stream_url), None)
        
        configured_streams.append({
            "stream_id": f"stream{i}",
            "stream_name": f"Stream {i}",
            "url": stream_url,
            "is_active": is_active,
            "current_video": active_info['video'] if active_info else None
        })
    
    return JSONResponse({"configured_streams": configured_streams})

@router.get("/rtsp_urls")
def list_rtsp_urls():
    videos = rtsp_manager.list_videos()
    urls = [f"rtsp://127.0.0.1:8554/{v}" for v in videos]
    return JSONResponse({"rtsp_urls": urls})

@router.post("/streams/start")
def start_stream(video: str = Query(...), url: str = Query(...)):
    result = rtsp_manager.start_stream(video, url)
    return JSONResponse(result)

@router.post("/streams/stop")
def stop_stream(url: str = Query(...)):
    result = rtsp_manager.stop_stream(url)
    return JSONResponse(result)

@router.post("/videos/upload")
def upload_video(file: UploadFile = File(...)):
    dest_path = os.path.join(VIDEO_DIR, file.filename)
    with open(dest_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"status": "uploaded", "filename": file.filename}

@router.get("/settings")
def get_settings():
    """Get current RTSP/FFmpeg settings"""
    settings = rtsp_manager.get_settings()
    return JSONResponse(settings)

@router.post("/settings")
def save_settings(settings: dict):
    """Save RTSP/FFmpeg settings"""
    try:
        rtsp_manager.save_settings(settings)
        return JSONResponse({"status": "success", "message": "Settings saved successfully"})
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=500)

@router.get("/presets")
def get_presets():
    """Get available preset configurations"""
    presets = rtsp_manager.get_presets()
    return JSONResponse({"presets": presets})

@router.post("/presets/apply")
def apply_preset(preset_name: str = Query(...)):
    """Apply a preset configuration"""
    result = rtsp_manager.apply_preset(preset_name)
    return JSONResponse(result)

@router.get("/hardware")
def get_hardware_info():
    """Get hardware acceleration capabilities and recommended preset"""
    info = rtsp_manager.get_hardware_info()
    return JSONResponse(info)
