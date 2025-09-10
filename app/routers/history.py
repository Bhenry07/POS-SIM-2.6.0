from fastapi import APIRouter, Query
from typing import Optional
from ..models.state import state
from fastapi.responses import PlainTextResponse
import json

router = APIRouter(prefix="/api", tags=["history"])


@router.get("/history")
def get_history(limit: int = 200, q: Optional[str] = Query(default=None)):
    data = list(state.history)[-limit:]
    if q:
        ql = q.lower()
        data = [d for d in data if ql in json.dumps(d, ensure_ascii=False).lower()]
    return {"items": data, "count": len(data)}


@router.get("/export.json")
def export_json():
    return {"items": list(state.history)}


@router.get("/export.csv", response_class=PlainTextResponse)
def export_csv():
    lines = ["ts,status,bytes,summary"]
    for e in state.history:
        summary = (e.get("summary") or "").replace('"', "''")
        lines.append(f"{e.get('ts')},{e.get('status')},{e.get('bytes')},\"{summary}\"")
    return "\n".join(lines)
