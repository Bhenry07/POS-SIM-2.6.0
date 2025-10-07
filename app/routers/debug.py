from fastapi import APIRouter, HTTPException
from typing import Dict, Any, Optional, List
from ..utils.settings import settings
from ..utils.logger import get_logger
import socket
import time
import asyncio
import json
from datetime import datetime
from pathlib import Path

router = APIRouter(prefix="/api/debug", tags=["debug"])
from app.utils.settings import settings, reload_settings_from_disk
@router.get("/audit_enabled")
def get_audit_enabled():
    return {"audit_enabled": getattr(settings, "audit_enabled", True)}

@router.post("/audit_enabled")
def set_audit_enabled(payload: Dict[str, Any]):
    val = bool(payload.get("audit_enabled", True))
    settings.audit_enabled = val
    # Persist to config.json
    from app.utils.settings import CONFIG_PATH
    import json
    current = {}
    try:
        if CONFIG_PATH.exists():
            current = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        pass
    current["audit_enabled"] = val
    CONFIG_PATH.write_text(json.dumps(current, indent=2), encoding="utf-8")
    reload_settings_from_disk()
    return {"audit_enabled": val}
log = get_logger("debug")


@router.get("/ping")
def ping() -> Dict[str, Any]:
    """
    Liveness & quick config snapshot.
    """
    return {
        "ok": True,
        "ts": int(time.time() * 1000),
        "config": {
            "target_host": settings.target_host,
            "target_port": settings.target_port,
            "target_proto": settings.target_proto,
            "message_format": settings.message_format,
            "line_timestamp": settings.line_timestamp,
            "rate_tps": settings.rate_tps,
            "history_retention": settings.history_retention,
            "debug_enabled": settings.debug_enabled,
            "log_level": settings.log_level,
        },
    }


@router.get("/resolve")
def resolve(host: Optional[str] = None) -> Dict[str, Any]:
    """
    DNS/IP resolution helper.
    """
    target = host or settings.target_host
    t0 = time.monotonic_ns()
    try:
        infos = socket.getaddrinfo(target, None, proto=socket.IPPROTO_TCP)
        dur_ms = (time.monotonic_ns() - t0) / 1e6
        addrs = sorted({ai[4][0] for ai in infos})
        return {"host": target, "addresses": addrs, "dur_ms": round(dur_ms, 2)}
    except Exception as e:
        raise HTTPException(400, f"Resolve error for {target}: {e}")


@router.get("/netcheck")
async def netcheck(
    host: Optional[str] = None,
    port: Optional[int] = None,
    proto: Optional[str] = None,
    timeout: float = 2.5,
) -> Dict[str, Any]:
    """
    Quick reachability check:
    - TCP: attempts connect then close
    - UDP: sends 'PING' datagram (fire-and-forget)
    """
    h = host or settings.target_host
    p = int(port or settings.target_port)
    pr = (proto or settings.target_proto).upper()

    if pr not in {"TCP", "UDP"}:
        raise HTTPException(400, "proto must be TCP or UDP")

    t0 = time.monotonic_ns()
    ok, error = False, None

    try:
        if pr == "TCP":
            reader, writer = await asyncio.wait_for(asyncio.open_connection(h, p), timeout=timeout)
            writer.close()
            await writer.wait_closed()
            ok = True
        else:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.settimeout(timeout)
                s.sendto(b"PING", (h, p))
                # best-effort: no read
                ok = True
    except Exception as e:
        error = str(e)

    dur_ms = (time.monotonic_ns() - t0) / 1e6
    log.debug(f"netcheck {pr} {h}:{p} ok={ok} dur_ms={dur_ms:.2f} err={error}")
    return {"host": h, "port": p, "proto": pr, "ok": ok, "dur_ms": round(dur_ms, 2), "error": error}


@router.post("/probe")
async def probe(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Low-level probe that attempts to open a socket and send provided bytes/text.
    body:
      {
        "host": "...",        # optional (defaults to settings)
        "port": 1234,         # optional
        "proto": "TCP|UDP",   # optional
        "data": "text or base64?",  # text—sent as utf-8
        "timeout": 3.0
      }
    """
    h = payload.get("host") or settings.target_host
    p = int(payload.get("port") or settings.target_port)
    pr = (payload.get("proto") or settings.target_proto).upper()
    data = str(payload.get("data", "DEBUG-PROBE")).encode("utf-8")
    timeout = float(payload.get("timeout", 3.0))

    t0 = time.monotonic_ns()
    sent = 0
    error = None

    try:
        if pr == "TCP":
            reader, writer = await asyncio.wait_for(asyncio.open_connection(h, p), timeout=timeout)
            writer.write(data)
            await writer.drain()
            sent = len(data)
            writer.close()
            await writer.wait_closed()
        elif pr == "UDP":
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.settimeout(timeout)
                sent = s.sendto(data, (h, p))
        else:
            raise ValueError("proto must be TCP or UDP")
        ok = True
    except Exception as e:
        ok = False
        error = str(e)

    dur_ms = (time.monotonic_ns() - t0) / 1e6
    log.debug(f"probe {pr} {h}:{p} sent={sent} ok={ok} dur_ms={dur_ms:.2f} err={error}")
    return {"host": h, "port": p, "proto": pr, "ok": ok, "bytes": sent, "dur_ms": round(dur_ms, 2), "error": error}


@router.post("/logs")
async def save_debug_logs(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Save debug logs to file.
    body:
      {
        "logs": [
          {
            "timestamp": "2024-01-01T12:00:00.000Z",
            "level": "info",
            "component": "transactions",
            "message": "Transaction completed",
            "sessionId": "abc123",
            "userAgent": "...",
            "url": "/transactions"
          },
          ...
        ]
      }
    """
    try:
        logs = payload.get("logs", [])
        if not logs:
            return {"success": True, "message": "No logs to save"}
        
        # Create debug logs directory
        debug_dir = Path("data/debug")
        debug_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate filename with current date
        current_date = datetime.now().strftime("%Y%m%d")
        log_file = debug_dir / f"debug_{current_date}.log"
        
        # Format and append logs
        log_entries = []
        for log_entry in logs:
            formatted_entry = {
                "timestamp": log_entry.get("timestamp"),
                "level": log_entry.get("level", "info"),
                "component": log_entry.get("component", "unknown"),
                "message": log_entry.get("message", ""),
                "sessionId": log_entry.get("sessionId"),
                "userAgent": log_entry.get("userAgent"),
                "url": log_entry.get("url")
            }
            log_entries.append(json.dumps(formatted_entry))
        
        # Write to file
        with open(log_file, "a", encoding="utf-8") as f:
            for entry in log_entries:
                f.write(entry + "\n")
        
        log.debug(f"Saved {len(logs)} debug log entries to {log_file}")
        return {
            "success": True, 
            "message": f"Saved {len(logs)} log entries",
            "file": str(log_file)
        }
        
    except Exception as e:
        log.error(f"Error saving debug logs: {e}")
        raise HTTPException(500, f"Error saving debug logs: {str(e)}")
