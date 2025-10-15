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


@router.get("/save_text_messages")
def get_save_text_messages():
    """Get the current save text messages setting."""
    return {"enabled": getattr(settings, "save_text_messages", False)}


@router.post("/save_text_messages")
def set_save_text_messages(payload: Dict[str, Any]):
    """
    Enable/disable saving transaction text messages to data/outgoing folder.
    body:
      {
        "enabled": true/false
      }
    """
    enabled = bool(payload.get("enabled", False))
    settings.save_text_messages = enabled
    
    # Persist to config.json
    from app.utils.settings import CONFIG_PATH
    import json
    current = {}
    try:
        if CONFIG_PATH.exists():
            current = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        pass
    
    current["save_text_messages"] = enabled
    CONFIG_PATH.write_text(json.dumps(current, indent=2), encoding="utf-8")
    reload_settings_from_disk()
    
    log.info(f"Save text messages {'enabled' if enabled else 'disabled'}")
    return {"enabled": enabled}


# =====================================================
# Network Tools Endpoints
# =====================================================

@router.post("/tools/ping")
async def ping_tool(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Ping a host multiple times.
    body:
      {
        "host": "localhost",
        "count": 4,
        "timeout": 1.0
      }
    returns:
      {
        "host": "localhost",
        "results": [
          {"seq": 1, "time_ms": 12.5, "success": true},
          {"seq": 2, "time_ms": 13.2, "success": true},
          ...
        ],
        "statistics": {
          "sent": 4,
          "received": 4,
          "lost": 0,
          "loss_percent": 0.0,
          "min_ms": 12.5,
          "avg_ms": 12.8,
          "max_ms": 13.2
        }
      }
    """
    try:
        host = payload.get("host", "localhost")
        count = int(payload.get("count", 4))
        timeout = float(payload.get("timeout", 1.0))
        
        results = []
        times = []
        
        for seq in range(1, count + 1):
            t0 = time.monotonic_ns()
            success = False
            time_ms = 0.0
            
            try:
                # Try TCP connection as a ping alternative
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(host, 80), 
                    timeout=timeout
                )
                writer.close()
                await writer.wait_closed()
                success = True
                time_ms = (time.monotonic_ns() - t0) / 1e6
                times.append(time_ms)
            except:
                # If port 80 fails, try DNS resolution as fallback
                try:
                    await asyncio.wait_for(
                        asyncio.get_event_loop().run_in_executor(
                            None, socket.getaddrinfo, host, None
                        ),
                        timeout=timeout
                    )
                    success = True
                    time_ms = (time.monotonic_ns() - t0) / 1e6
                    times.append(time_ms)
                except:
                    pass
            
            results.append({
                "seq": seq,
                "time_ms": round(time_ms, 2) if success else 0,
                "success": success
            })
            
            # Small delay between pings
            if seq < count:
                await asyncio.sleep(0.2)
        
        # Calculate statistics
        sent = count
        received = len(times)
        lost = sent - received
        loss_percent = (lost / sent * 100) if sent > 0 else 0
        
        stats = {
            "sent": sent,
            "received": received,
            "lost": lost,
            "loss_percent": round(loss_percent, 1),
            "min_ms": round(min(times), 2) if times else 0,
            "avg_ms": round(sum(times) / len(times), 2) if times else 0,
            "max_ms": round(max(times), 2) if times else 0
        }
        
        log.debug(f"Ping {host}: {received}/{sent} replies")
        return {
            "host": host,
            "results": results,
            "statistics": stats
        }
        
    except Exception as e:
        log.error(f"Ping tool error: {e}")
        return {"error": str(e)}


@router.post("/tools/dnslookup")
async def dns_lookup_tool(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Perform DNS lookup.
    body:
      {
        "query": "example.com",
        "record_type": "A"
      }
    returns:
      {
        "query": "example.com",
        "type": "A",
        "records": ["93.184.216.34"],
        "time_ms": 25.3
      }
    """
    try:
        query = payload.get("query", "")
        record_type = payload.get("record_type", "A").upper()
        
        if not query:
            return {"error": "Query parameter is required"}
        
        t0 = time.monotonic_ns()
        records = []
        
        try:
            if record_type == "A":
                # Get IPv4 addresses
                infos = await asyncio.get_event_loop().run_in_executor(
                    None, socket.getaddrinfo, query, None, socket.AF_INET
                )
                records = sorted({ai[4][0] for ai in infos})
            
            elif record_type == "AAAA":
                # Get IPv6 addresses
                try:
                    infos = await asyncio.get_event_loop().run_in_executor(
                        None, socket.getaddrinfo, query, None, socket.AF_INET6
                    )
                    records = sorted({ai[4][0] for ai in infos})
                except:
                    records = []
            
            else:
                # For other record types, try to resolve and return note
                infos = await asyncio.get_event_loop().run_in_executor(
                    None, socket.getaddrinfo, query, None
                )
                if infos:
                    records = [f"{record_type} lookup requires DNS library (dnspython)"]
        
        except Exception as e:
            return {"error": f"DNS lookup failed: {str(e)}"}
        
        time_ms = (time.monotonic_ns() - t0) / 1e6
        
        log.debug(f"DNS lookup {record_type} {query}: {len(records)} record(s)")
        return {
            "query": query,
            "type": record_type,
            "records": records,
            "time_ms": round(time_ms, 2)
        }
        
    except Exception as e:
        log.error(f"DNS lookup tool error: {e}")
        return {"error": str(e)}


@router.post("/tools/portscan")
async def port_scan_tool(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Scan ports on target host.
    body:
      {
        "host": "localhost",
        "ports": "1-1000",  // or "80,443,8080"
        "timeout": 1.0
      }
    returns:
      {
        "host": "localhost",
        "results": [
          {
            "port": 80,
            "status": "open",
            "service": "HTTP",
            "banner": null
          },
          ...
        ],
        "summary": {
          "total": 1000,
          "open": 5,
          "closed": 995
        }
      }
    """
    try:
        host = payload.get("host", "localhost")
        ports_input = payload.get("ports", "80,443")
        timeout = float(payload.get("timeout", 1.0))
        
        # Parse ports (comma-separated or range)
        ports = []
        for part in str(ports_input).split(','):
            part = part.strip()
            if '-' in part:
                try:
                    start, end = map(int, part.split('-'))
                    ports.extend(range(start, min(end + 1, start + 100)))  # Limit to 100 ports in range
                except:
                    pass
            else:
                try:
                    ports.append(int(part))
                except:
                    pass
        
        if not ports:
            return {"error": "No valid ports specified"}
        
        # Limit total ports to scan
        ports = ports[:50]  # Max 50 ports
        
        # Common service names
        service_names = {
            20: "FTP-DATA", 21: "FTP", 22: "SSH", 23: "TELNET",
            25: "SMTP", 53: "DNS", 80: "HTTP", 110: "POP3",
            143: "IMAP", 443: "HTTPS", 445: "SMB", 3306: "MySQL",
            3389: "RDP", 5432: "PostgreSQL", 5900: "VNC",
            8080: "HTTP-Alt", 8090: "HTTP-Alt", 8443: "HTTPS-Alt",
            27017: "MongoDB"
        }
        
        results = []
        open_count = 0
        
        # Scan each port
        for port in ports:
            try:
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(host, port),
                    timeout=timeout
                )
                writer.close()
                await writer.wait_closed()
                
                results.append({
                    "port": port,
                    "status": "open",
                    "service": service_names.get(port),
                    "banner": None
                })
                open_count += 1
            except:
                results.append({
                    "port": port,
                    "status": "closed",
                    "service": service_names.get(port),
                    "banner": None
                })
        
        summary = {
            "total": len(ports),
            "open": open_count,
            "closed": len(ports) - open_count
        }
        
        log.debug(f"Port scan {host}: {open_count}/{len(ports)} open")
        return {
            "host": host,
            "results": results,
            "summary": summary
        }
        
    except Exception as e:
        log.error(f"Port scan tool error: {e}")
        return {"error": str(e)}


@router.post("/tools/http-test")
async def http_test_tool(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Test HTTP/HTTPS endpoint.
    body:
      {
        "method": "GET",
        "url": "http://localhost:8090/api/ping",
        "headers": {"User-Agent": "POS-Debug"},
        "body": null
      }
    returns:
      {
        "status_code": 200,
        "headers": {...},
        "body": "...",
        "time_ms": 45.2,
        "size_bytes": 256
      }
    """
    try:
        import aiohttp
        
        method = payload.get("method", "GET").upper()
        url = payload.get("url", "")
        headers = payload.get("headers", {})
        body = payload.get("body")
        
        if not url:
            return {"error": "URL is required"}
        
        t0 = time.monotonic_ns()
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.request(
                    method, 
                    url, 
                    headers=headers,
                    data=body,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    status_code = response.status
                    resp_headers = dict(response.headers)
                    resp_body = await response.text()
                    time_ms = (time.monotonic_ns() - t0) / 1e6
                    size_bytes = len(resp_body.encode('utf-8'))
                    
                    log.debug(f"HTTP {method} {url}: {status_code}")
                    return {
                        "status_code": status_code,
                        "headers": resp_headers,
                        "body": resp_body,
                        "time_ms": round(time_ms, 2),
                        "size_bytes": size_bytes
                    }
        except Exception as e:
            return {"error": f"HTTP request failed: {str(e)}"}
            
    except ImportError:
        return {"error": "aiohttp library not installed. Install with: pip install aiohttp"}
    except Exception as e:
        log.error(f"HTTP test tool error: {e}")
        return {"error": str(e)}


@router.post("/tools/traceroute")
async def traceroute_tool(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Trace route to target host.
    body:
      {
        "host": "8.8.8.8",
        "max_hops": 30,
        "timeout": 2.0
      }
    returns:
      {
        "host": "8.8.8.8",
        "hops": [
          {
            "hop": 1,
            "ip": "192.168.1.1",
            "hostname": "router.local",
            "times_ms": [1.2, 1.1, 1.3],
            "avg_ms": 1.2
          },
          ...
        ]
      }
    """
    try:
        host = payload.get("host", "8.8.8.8")
        max_hops = int(payload.get("max_hops", 15))
        timeout = float(payload.get("timeout", 2.0))
        
        # Simplified traceroute using increasing TTL
        hops = []
        
        # Note: True traceroute requires raw sockets or platform-specific commands
        # This is a simplified version using TCP connections with timeout
        log.debug(f"Traceroute to {host} (simplified version)")
        
        # For now, just try direct connection and return note
        try:
            t0 = time.monotonic_ns()
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(host, 80),
                timeout=timeout
            )
            writer.close()
            await writer.wait_closed()
            time_ms = (time.monotonic_ns() - t0) / 1e6
            
            # Try to resolve hostname
            try:
                hostname = await asyncio.get_event_loop().run_in_executor(
                    None, socket.gethostbyaddr, host
                )
                hostname = hostname[0]
            except:
                hostname = host
            
            hops.append({
                "hop": 1,
                "ip": host,
                "hostname": hostname,
                "times_ms": [round(time_ms, 2)],
                "avg_ms": round(time_ms, 2)
            })
        except:
            pass
        
        if not hops:
            return {
                "host": host,
                "hops": [],
                "error": "Traceroute requires platform-specific tools. Consider using system tracert/traceroute command."
            }
        
        return {
            "host": host,
            "hops": hops
        }
        
    except Exception as e:
        log.error(f"Traceroute tool error: {e}")
        return {"error": str(e)}


# =====================================================
# Monitoring Endpoints
# =====================================================

@router.get("/monitoring/system-metrics")
async def get_system_metrics() -> Dict[str, Any]:
    """
    Get current system metrics.
    returns:
      {
        "cpu": {
          "percent": 25.5,
          "count": 8
        },
        "memory": {
          "total": 16777216,
          "available": 8388608,
          "percent": 50.0,
          "used": 8388608
        },
        "disk": {
          "total": 500107862016,
          "used": 250053931008,
          "free": 250053931008,
          "percent": 50.0
        },
        "network": {
          "bytes_sent": 1024000,
          "bytes_recv": 2048000
        },
        "processes": {
          "total": 150,
          "running": 5,
          "sleeping": 145
        }
      }
    """
    try:
        import psutil
        
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=0.1)
        cpu_count = psutil.cpu_count()
        
        # Memory metrics
        memory = psutil.virtual_memory()
        
        # Disk metrics
        disk = psutil.disk_usage('/')
        
        # Network metrics
        network = psutil.net_io_counters()
        
        # Process metrics
        process_count = len(psutil.pids())
        running = sleeping = 0
        for proc in psutil.process_iter(['status']):
            try:
                status = proc.info['status']
                if status == psutil.STATUS_RUNNING:
                    running += 1
                elif status == psutil.STATUS_SLEEPING:
                    sleeping += 1
            except:
                pass
        
        return {
            "cpu": {
                "percent": round(cpu_percent, 1),
                "count": cpu_count
            },
            "memory": {
                "total": memory.total,
                "available": memory.available,
                "percent": round(memory.percent, 1),
                "used": memory.used
            },
            "disk": {
                "total": disk.total,
                "used": disk.used,
                "free": disk.free,
                "percent": round(disk.percent, 1)
            },
            "network": {
                "bytes_sent": network.bytes_sent,
                "bytes_recv": network.bytes_recv
            },
            "processes": {
                "total": process_count,
                "running": running,
                "sleeping": sleeping
            }
        }
        
    except ImportError:
        return {"error": "psutil library not installed. Install with: pip install psutil"}
    except Exception as e:
        log.error(f"System metrics error: {e}")
        return {"error": str(e)}


@router.get("/monitoring/processes")
async def get_processes(
    sort_by: str = "cpu",
    limit: int = 50,
    filter: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get list of running processes.
    params:
      - sort_by: cpu, memory, name, pid (default: cpu)
      - limit: max number of processes to return (default: 50)
      - filter: filter by process name (optional)
    returns:
      {
        "processes": [
          {
            "pid": 1234,
            "name": "python.exe",
            "username": "user",
            "status": "running",
            "cpu_percent": 25.5,
            "memory_percent": 10.2
          },
          ...
        ]
      }
    """
    try:
        import psutil
        
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'username', 'status', 'cpu_percent', 'memory_percent']):
            try:
                info = proc.info
                
                # Apply filter if specified
                if filter and filter.lower() not in info['name'].lower():
                    continue
                
                processes.append({
                    "pid": info['pid'],
                    "name": info['name'],
                    "username": info['username'] or "N/A",
                    "status": info['status'],
                    "cpu_percent": round(info['cpu_percent'] or 0, 1),
                    "memory_percent": round(info['memory_percent'] or 0, 1)
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        # Sort processes
        if sort_by == "cpu":
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
        elif sort_by == "memory":
            processes.sort(key=lambda x: x['memory_percent'], reverse=True)
        elif sort_by == "name":
            processes.sort(key=lambda x: x['name'].lower())
        elif sort_by == "pid":
            processes.sort(key=lambda x: x['pid'])
        
        # Limit results
        processes = processes[:limit]
        
        return {"processes": processes}
        
    except ImportError:
        return {"error": "psutil library not installed. Install with: pip install psutil"}
    except Exception as e:
        log.error(f"Process list error: {e}")
        return {"error": str(e)}


@router.get("/monitoring/health-checks")
async def get_health_checks() -> Dict[str, Any]:
    """
    Perform health checks on various services.
    returns:
      {
        "checks": [
          {
            "service": "FastAPI Server",
            "status": "healthy",
            "message": "Server responding normally",
            "response_time_ms": 1.5
          },
          ...
        ]
      }
    """
    try:
        checks = []
        
        # 1. Check FastAPI server (self) - measure actual response time
        t0 = time.monotonic_ns()
        # Simple check that we're running
        _ = settings.target_host  # Access a setting to verify app is working
        time_ms = (time.monotonic_ns() - t0) / 1e6
        checks.append({
            "name": "FastAPI Server",
            "status": "healthy",
            "message": "Server responding normally",
            "response_time_ms": round(time_ms, 2)
        })
        
        # 2. Check database connection
        try:
            from app.utils.database import check_db_health
            t0 = time.monotonic_ns()
            db_health = await check_db_health()
            time_ms = (time.monotonic_ns() - t0) / 1e6
            
            if db_health["status"] == "healthy":
                checks.append({
                    "name": "Database Connection",
                    "status": "healthy",
                    "message": f"{db_health.get('database_type', 'Database')} accessible",
                    "response_time_ms": round(time_ms, 2)
                })
            else:
                checks.append({
                    "name": "Database Connection",
                    "status": "unhealthy",
                    "message": db_health.get("error", "Database connection failed"),
                    "response_time_ms": 0
                })
        except Exception as e:
            checks.append({
                "name": "Database Connection",
                "status": "unhealthy",
                "message": f"Error: {str(e)}",
                "response_time_ms": 0
            })
        
        # 3. Check file system access
        try:
            t0 = time.monotonic_ns()
            Path("data").mkdir(exist_ok=True)
            test_file = Path("data/.health_check")
            test_file.write_text("ok")
            test_file.unlink()
            time_ms = (time.monotonic_ns() - t0) / 1e6
            checks.append({
                "name": "File System",
                "status": "healthy",
                "message": "Read/write access confirmed",
                "response_time_ms": round(time_ms, 2)
            })
        except Exception as e:
            checks.append({
                "name": "File System",
                "status": "unhealthy",
                "message": f"Error: {str(e)}",
                "response_time_ms": 0
            })
        
        # 4. Check target host connectivity (reduced timeout for faster response)
        try:
            t0 = time.monotonic_ns()
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(settings.target_host, settings.target_port),
                timeout=1.0  # Reduced from 2.0 to 1.0 second
            )
            writer.close()
            await writer.wait_closed()
            time_ms = (time.monotonic_ns() - t0) / 1e6
            checks.append({
                "name": f"Target Host ({settings.target_host}:{settings.target_port})",
                "status": "healthy",
                "message": "Connection successful",
                "response_time_ms": round(time_ms, 2)
            })
        except asyncio.TimeoutError:
            checks.append({
                "name": f"Target Host ({settings.target_host}:{settings.target_port})",
                "status": "unhealthy",
                "message": "Connection timeout (>1s)",
                "response_time_ms": 1000
            })
        except Exception as e:
            checks.append({
                "name": f"Target Host ({settings.target_host}:{settings.target_port})",
                "status": "unhealthy",
                "message": "Unreachable",
                "response_time_ms": 0
            })
        
        return {"checks": checks}
        
    except Exception as e:
        log.error(f"Health checks error: {e}")
        return {"error": str(e)}
