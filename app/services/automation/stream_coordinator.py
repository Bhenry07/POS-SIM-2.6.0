from app.services.rtsp_streamer import rtsp_manager
from typing import Optional
import asyncio

async def start_stream_automation(video: str, url: str, duration_sec: Optional[int] = None):
    result = rtsp_manager.start_stream(video, url)
    if result.get('status') == 'started' and duration_sec:
        await asyncio.sleep(duration_sec)
        rtsp_manager.stop_stream(url)
    return result
