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

@router.post("/streams/start")
def start_stream(video: str = Query(...), url: str = Query(...)):
    result = rtsp_manager.start_stream(video, url)
    return JSONResponse(result)

@router.post("/streams/stop")
def stop_stream(url: str = Query(...)):
    result = rtsp_manager.stop_stream(url)
    return JSONResponse(result)

# New: Upload video endpoint
@router.post("/videos/upload")
def upload_video(file: UploadFile = File(...)):
    dest_path = os.path.join(VIDEO_DIR, file.filename)
    with open(dest_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"status": "uploaded", "filename": file.filename}
