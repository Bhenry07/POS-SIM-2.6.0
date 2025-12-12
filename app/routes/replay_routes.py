"""
Transaction Replay API Routes (FastAPI)
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
import os
from pathlib import Path
from typing import Dict, List

from app.services.transaction_replay_manager import replay_manager

router = APIRouter()

UPLOAD_FOLDER = 'data/transaction_replays/uploads'
Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {'csv', 'txt', 'json'}


def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@router.post('/api/replay/upload')
async def upload_transaction_file(file: UploadFile = File(...)):
    """Upload and analyze transaction file"""
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail='No file selected')
        
        print(f"📤 Received file: {file.filename}")
        print(f"   Extension check: {allowed_file(file.filename)}")
        
        if not allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else 'none'
            raise HTTPException(status_code=400, detail=f'Invalid file type "{ext}". Allowed: csv, txt, json')
        
        # Save file
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        
        content = await file.read()
        
        # Write in thread pool to avoid blocking
        import asyncio
        await asyncio.to_thread(lambda: open(file_path, 'wb').write(content))
        
        print(f"📁 File saved: {file_path}")
        
        # Analyze file
        result = replay_manager.upload_file(file_path, file.filename)
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Upload error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.get('/api/replay/{set_id}/preview')
async def get_transaction_preview(set_id: str):
    """Get preview of transaction set"""
    try:
        preview = replay_manager.get_preview(set_id)
        return preview
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post('/api/replay/{set_id}/config')
async def save_replay_config(set_id: str, config: Dict):
    """Save replay configuration"""
    try:
        result = replay_manager.save_config(set_id, config)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post('/api/replay/{set_id}/start')
async def start_replay(set_id: str):
    """Start transaction replay"""
    try:
        result = await replay_manager.start_replay(set_id)
        return result
    except Exception as e:
        print(f"❌ Start replay error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post('/api/replay/{session_id}/stop')
async def stop_replay(session_id: str):
    """Stop transaction replay"""
    try:
        result = await replay_manager.stop_replay(session_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get('/api/replay/{session_id}/status')
async def get_replay_status(session_id: str):
    """Get replay session status"""
    try:
        status = replay_manager.get_session_status(session_id)
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete('/api/replay/{set_id}')
async def delete_transaction_set(set_id: str):
    """Delete transaction set"""
    try:
        result = replay_manager.delete_transaction_set(set_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get('/api/replay/sets')
async def list_transaction_sets():
    """List all transaction sets"""
    try:
        sets = replay_manager.get_all_sets()
        return {'success': True, 'data': sets}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get('/api/verticals')
async def get_verticals():
    """Get available verticals"""
    # Load from actual vertical configs
    try:
        vertical_dir = Path('data/verticals')
        if vertical_dir.exists():
            verticals_list = [
                {
                    "vertical_type": d.name,
                    "name": d.name.replace('_', ' ').title()
                }
                for d in vertical_dir.iterdir()
                if d.is_dir()
            ]
            return {"verticals": verticals_list}
        return {"verticals": [
            {"vertical_type": "retail", "name": "Retail"},
            {"vertical_type": "banking", "name": "Banking"},
            {"vertical_type": "qsr", "name": "QSR"}
        ]}
    except:
        return {"verticals": [
            {"vertical_type": "retail", "name": "Retail"},
            {"vertical_type": "banking", "name": "Banking"},
            {"vertical_type": "qsr", "name": "QSR"}
        ]}


@router.get('/api/verticals/{vertical}/videos')
async def get_vertical_videos(vertical: str):
    """Get videos for a vertical"""
    try:
        video_dir = Path(f'data/verticals/{vertical}/videos')
        if video_dir.exists():
            videos = [f.name for f in video_dir.glob('*.mp4')]
            return videos
        return []
    except Exception as e:
        return []


@router.get('/api/video-metadata/read')
async def read_video_metadata(path: str):
    """Read video metadata JSON file"""
    import json
    try:
        file_path = Path(path)
        if not file_path.exists():
            raise HTTPException(status_code=404, detail='Metadata file not found')
        
        # Read file in thread pool to avoid blocking
        import asyncio
        def read_json():
            with open(file_path, 'r') as f:
                return json.load(f)
        
        metadata = await asyncio.to_thread(read_json)
        
        return metadata
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail='Metadata file not found')
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail='Invalid JSON in metadata file')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# This route is now handled in main.py

@router.get('/api/video-metadata/check')
async def check_video_metadata(path: str):
    """Lightweight existence/health check for a video metadata JSON file.
    Always returns 200 OK and never raises, to avoid noisy error logs when files are missing.
    Response shape:
      { exists: bool, valid?: bool, duration?: number|null, error?: string }
    """
    import json
    try:
        file_path = Path(path)
        if not file_path.exists():
            return {"exists": False}

        # Try reading a small portion: duration is useful for UI. If JSON invalid, still report exists.
        try:
            import asyncio
            def read_json():
                with open(file_path, 'r') as f:
                    return json.load(f)
            
            data = await asyncio.to_thread(read_json)
            dur = data.get('duration') if isinstance(data, dict) else None
            return {
                "exists": True,
                "valid": True,
                "duration": dur if isinstance(dur, (int, float)) else None,
            }
        except Exception:
            # File exists but could not parse JSON
            return {"exists": True, "valid": False, "duration": None}
    except Exception as e:
        # Defensive: never raise
        return {"exists": False, "error": str(e)}
