from typing import Optional, List

async def start_stream_map_automation(stream_map: list, duration_sec: Optional[int] = None):
    print(f"Starting stream map automation: {stream_map}, duration={duration_sec}")
    results = []
    for entry in stream_map:
        url = entry.get('url')
        video = entry.get('video')
        if not url or not video:
            continue
        result = rtsp_manager.start_stream(video, url)
        print(f"Stream start result for {url} ({video}): {result}")
        results.append(result)
    if duration_sec and any(r.get('status') == 'started' for r in results):
        print(f"At least one stream started, will stop all after {duration_sec} seconds")
        await asyncio.sleep(duration_sec)
        for entry in stream_map:
            url = entry.get('url')
            stop_result = rtsp_manager.stop_stream(url)
            print(f"Stream stop result for {url}: {stop_result}")
    return results

from typing import Optional, List
from app.services.rtsp_streamer import rtsp_manager
import asyncio

async def start_stream_automation(video: str, url: str, duration_sec: Optional[int] = None):
    # Backward compatible single-stream automation
    return await start_multiple_streams_automation(video, [url], duration_sec)

async def start_multiple_streams_automation(video: str, urls: List[str], duration_sec: Optional[int] = None):
    print(f"Starting stream automation: video='{video}', urls={urls}, duration={duration_sec}")
    if not video:
        print("Error: No video specified for stream automation")
        return {"status": "error", "message": "No video specified"}
    if not urls or not isinstance(urls, list) or not any(urls):
        print("Error: No URLs specified for stream automation")
        return {"status": "error", "message": "No URLs specified"}
    results = []
    for url in urls:
        if not url:
            continue
        result = rtsp_manager.start_stream(video, url)
        print(f"Stream start result for {url}: {result}")
        results.append(result)
    if duration_sec and any(r.get('status') == 'started' for r in results):
        print(f"At least one stream started, will stop all after {duration_sec} seconds")
        await asyncio.sleep(duration_sec)
        for url in urls:
            stop_result = rtsp_manager.stop_stream(url)
            print(f"Stream stop result for {url}: {stop_result}")
    return results
