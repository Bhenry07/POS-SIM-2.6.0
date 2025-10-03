from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict
from datetime import datetime, time

class Schedule(BaseModel):
    id: str
    name: str
    enabled: bool = True
    start_time: time
    end_time: time
    days_of_week: List[int] = Field(default_factory=list)  # 0=Monday
    recurrence: Optional[Literal['once', 'daily', 'weekly', 'interval']] = 'once'
    interval_minutes: Optional[int] = None  # For interval-based scheduling (5, 10, 15, etc.)

class StreamTaskConfig(BaseModel):
    video: Optional[str] = None  # For backward compatibility
    url: Optional[str] = None   # For backward compatibility
    urls: Optional[List[str]] = None  # New: support multiple URLs
    stream_map: Optional[List[dict]] = None  # New: [{url, video}]
    duration_sec: Optional[int] = None

class TransactionTaskConfig(BaseModel):
    rate_tps: float = 1.0
    terminals: List[str] = Field(default_factory=list)
    randomize_items: bool = True
    min_items: int = 1
    max_items: int = 5

class AutomationTask(BaseModel):
    id: str
    type: Literal['stream', 'transaction']
    schedule_id: str
    config: Dict
    enabled: bool = True
    last_run: Optional[datetime] = None

# Example usage:
# Schedule(id='sched1', name='Morning Rush', start_time=time(8,0), end_time=time(10,0), days_of_week=[0,1,2,3,4], recurrence='daily')
# AutomationTask(id='task1', type='stream', schedule_id='sched1', config={'video': 'video1.mp4', 'url': 'rtsp://...'}, enabled=True)
