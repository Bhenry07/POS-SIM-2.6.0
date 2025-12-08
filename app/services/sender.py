# app/services/sender.py
import asyncio
import json
import time
from typing import Dict, Any, Tuple, List
from pathlib import Path

from .formatters import to_text, to_text_sections
from ..utils.enhanced_logger import get_enhanced_logger
from ..utils.settings import settings, get_base_dir  # ensure settings is available

log = get_enhanced_logger("sender")

# Import health monitor
try:
    from .health_monitor import health_monitor
    _health_monitor_available = True
except ImportError:
    _health_monitor_available = False
    log.warning("Health monitor not available")

OUTBOX_DIR = get_base_dir() / "data" / "outbox"

# Global lock to ensure transactions are sent sequentially
_transaction_lock = asyncio.Lock()

def _build_payload(txn: Dict[str, Any], fmt: str, line_ts: str) -> bytes:
    f = (fmt or "").upper()
    if f == "TEXT":
        # Return list of sections for TEXT
        return to_text_sections(txn)
    if f == "JSON" or f == "MNR_JSON":
        return [(json.dumps(txn, ensure_ascii=False) + "\n")]
    log.warning(f"Unknown message format '{fmt}', falling back to TEXT")
    return to_text_sections(txn)

async def send_udp(host: str, port: int, payload: bytes) -> Tuple[bool, int]:
    loop = asyncio.get_running_loop()
    try:
        transport, _ = await loop.create_datagram_endpoint(
            lambda: asyncio.DatagramProtocol(), remote_addr=(host, port)
        )
        transport.sendto(payload)
        sent = len(payload)
        await asyncio.sleep(0)
        transport.close()
        log.debug(f"UDP send -> {host}:{port} bytes={sent}")
        return True, sent
    except Exception as e:
        log.error(f"UDP send error to {host}:{port}: {e}", exc_info=True)
        return False, 0

async def send_tcp(host: str, port: int, payload: bytes) -> Tuple[bool, int]:
    writer = None
    try:
        t0 = time.monotonic_ns()
        # Add connection timeout to prevent hanging
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(host, port),
            timeout=10.0  # 10 second connection timeout
        )
        writer.write(payload)
        await asyncio.wait_for(writer.drain(), timeout=5.0)  # 5 second write timeout
        sent = len(payload)
        writer.close()
        try:
            await asyncio.wait_for(writer.wait_closed(), timeout=2.0)
        except asyncio.TimeoutError:
            log.warning(f"TCP connection close timeout for {host}:{port}")
        except Exception:
            pass
        dur_ms = (time.monotonic_ns() - t0) / 1e6
        log.debug(f"TCP send -> {host}:{port} bytes={sent} dur_ms={dur_ms:.2f}")
        return True, sent
    except asyncio.TimeoutError:
        log.error(f"TCP send timeout to {host}:{port}")
        return False, 0
    except Exception as e:
        log.error(f"TCP send error to {host}:{port}: {e}", exc_info=True)
        return False, 0
    finally:
        # Ensure connection is closed even on error
        if writer and not writer.is_closing():
            try:
                writer.close()
                await asyncio.wait_for(writer.wait_closed(), timeout=1.0)
            except Exception:
                pass

async def send_tcp_sections(host: str, port: int, sections: List[bytes]) -> Tuple[bool, int]:
    """Open one TCP connection and write all sections sequentially with small delays.
    Per POSSimulator specification, each section (header, items, footer) should be sent
    separately with timing to simulate real register scanning behavior.
    Returns (ok, total_bytes_sent)."""
    writer = None
    try:
        t0 = time.monotonic_ns()
        # Add connection timeout
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(host, port),
            timeout=10.0
        )
        total_sent = 0
        for i, chunk in enumerate(sections):
            writer.write(chunk)
            await asyncio.wait_for(writer.drain(), timeout=5.0)
            total_sent += len(chunk)
            # Add tiny delay between sections to match POSSimulator timing expectations
            # Header and first few items send quickly, then small gaps simulate scanning
            if i == 0:
                # Small gap after header
                await asyncio.sleep(0.003)
            elif i < len(sections) - 1:
                # Tiny gap between item lines (simulate scanning)
                await asyncio.sleep(0.001)
        writer.close()
        try:
            await asyncio.wait_for(writer.wait_closed(), timeout=2.0)
        except asyncio.TimeoutError:
            log.warning(f"TCP multi-send connection close timeout for {host}:{port}")
        except Exception:
            pass
        dur_ms = (time.monotonic_ns() - t0) / 1e6
        log.debug(f"TCP multi-send -> {host}:{port} sections={len(sections)} bytes={total_sent} dur_ms={dur_ms:.2f}")
        return True, total_sent
    except asyncio.TimeoutError:
        log.error(f"TCP multi-send timeout to {host}:{port}")
        return False, 0
    except Exception as e:
        log.error(f"TCP multi-send error to {host}:{port}: {e}", exc_info=True)
        return False, 0
    finally:
        # Ensure connection is closed even on error
        if writer and not writer.is_closing():
            try:
                writer.close()
                await asyncio.wait_for(writer.wait_closed(), timeout=1.0)
            except Exception:
                pass

def _save_text_message(
    txn: Dict[str, Any],
    payload: bytes,
    fmt: str,
    host: str,
    port: int,
    proto: str,
) -> None:
    """Save text message to data/outgoing folder when debug flag is enabled."""
    from ..utils.settings import settings
    if not getattr(settings, "save_text_messages", False):
        return
    try:
        OUTGOING_DIR = get_base_dir() / "data" / "outgoing"
        OUTGOING_DIR.mkdir(parents=True, exist_ok=True)
        ts_ms = int(time.time() * 1000)
        base = f"{ts_ms}_{proto.upper()}_{host}_{port}_{(fmt or 'TEXT').upper()}"
        try:
            text_out = payload.decode("utf-8", errors="replace")
        except Exception:
            text_out = str(payload)
        (OUTGOING_DIR / f"{base}.txt").write_text(text_out, encoding="utf-8")
        log.debug(f"Saved text message to outgoing: {base}.txt")
    except Exception as e:
        log.warning(f"Save text message failed: {e}")

def _audit_write(
    txn: Dict[str, Any],
    payload: bytes,
    fmt: str,
    line_ts: str,
    host: str,
    port: int,
    proto: str,
) -> None:
    from ..utils.settings import settings
    if not getattr(settings, "audit_enabled", True):
        return
    try:
        OUTBOX_DIR.mkdir(parents=True, exist_ok=True)
        ts_ms = int(time.time() * 1000)
        base = f"{ts_ms}_{proto.upper()}_{host}_{port}_{(fmt or 'TEXT').upper()}"
        try:
            text_out = payload.decode("utf-8", errors="replace")
        except Exception:
            text_out = str(payload)
        (OUTBOX_DIR / f"{base}.txt").write_text(text_out, encoding="utf-8")
    except Exception as e:
        log.warning(f"Audit write failed: {e}")

async def send_to_target(
    txn: Dict[str, Any],
    host: str,
    port: int,
    proto: str,
    fmt: str,
    line_ts: str,
) -> Tuple[bool, int]:
    # Use the global lock to ensure transactions are sent sequentially
    async with _transaction_lock:
        # VM Protection - Record transaction and check for overload
        try:
            from app.services.vm_protection import vm_protection
            destination = f"{host}:{port}"
            vertical_type = txn.get("store", "unknown")  # Try to get vertical from transaction
            vm_protection.record_transaction(vertical_type, destination)
        except Exception as e:
            log.warning(f"VM protection monitoring failed: {e}")
        
        log.info(f"Transaction data before formatting: {json.dumps(txn, indent=2)}")
        # Optionally write transaction JSON to a troubleshooting file in outbox
        if getattr(settings, "write_troubleshoot_json", False):
            try:
                OUTBOX_DIR.mkdir(parents=True, exist_ok=True)
                ts_ms = int(time.time() * 1000)
                base = f"{ts_ms}_TROUBLESHOOT"
                (OUTBOX_DIR / f"{base}.json").write_text(
                    json.dumps(txn, indent=2), encoding="utf-8"
                )
            except Exception as e:
                log.warning(f"Troubleshoot log write failed: {e}")
        
        f = (fmt or "").upper()
        if f == "TEXT":
            # For TEXT format, send as individual packets (header, items, footer)
            # Ensure the WHOLE TRANSACTION goes over a single TCP connection to avoid
            # interleaving on the receiver. UDP remains per-packet.
            payload_sections = to_text_sections(txn)
            log.info(f"Sending {len(payload_sections)} sections for TEXT transaction")

            # Prepare bytes and audit per-section prior to network send
            section_bytes_list: List[bytes] = []
            for i, section in enumerate(payload_sections):
                b = section.encode("utf-8")
                section_bytes_list.append(b)
                _audit_write(txn, b, fmt, line_ts, host, port, proto)
                _save_text_message(txn, b, fmt, host, port, proto)

            if (proto or "").upper() == "UDP":
                total_sent = 0
                last_ok = True
                for i, section_bytes in enumerate(section_bytes_list):
                    ok, sent = await send_udp(host, port, section_bytes)
                    log.debug(f"UDP sent section {i+1}/{len(section_bytes_list)}: {sent} bytes, success={ok}")
                    last_ok = last_ok and ok
                    total_sent += sent
                    await asyncio.sleep(0.005)  # tiny pacing
                # Gentle gap after a completed transaction to let receiver flush
                await asyncio.sleep(0.03)
                
                # Update health monitor heartbeat if transaction sent successfully
                if last_ok and _health_monitor_available:
                    health_monitor.update_transaction_heartbeat()
                
                return last_ok, total_sent
            else:
                # TCP: Send all sections in a SINGLE TCP connection so POSSimulator
                # can properly correlate header, items, and footer as one transaction.
                # The global transaction lock ensures no interleaving between transactions.
                ok, total_sent = await send_tcp_sections(host, port, section_bytes_list)
                log.debug(f"TCP sent {len(section_bytes_list)} sections in one connection: {total_sent} bytes, success={ok}")
                # Configurable gap after transaction to control rate (default 100ms = 10 TPS)
                # Note: This is per-connection delay. Multiple terminals will run in parallel.
                post_transaction_delay = getattr(settings, 'post_transaction_delay_seconds', 0.1)
                await asyncio.sleep(post_transaction_delay)
                
                # Update health monitor heartbeat if transaction sent successfully
                if ok and _health_monitor_available:
                    health_monitor.update_transaction_heartbeat()
                
                return ok, total_sent
        else:
            # For JSON and other formats, use the original section-based approach
            payload_sections = _build_payload(txn, fmt, line_ts)
            total_sent = 0
            last_ok = True
            # For JSON, payload_sections is a list with one string
            for section in payload_sections:
                section_bytes = section.encode("utf-8")
                _audit_write(txn, section_bytes, fmt, line_ts, host, port, proto)
                _save_text_message(txn, section_bytes, fmt, host, port, proto)
                if (proto or "").upper() == "UDP":
                    ok, sent = await send_udp(host, port, section_bytes)
                else:
                    ok, sent = await send_tcp(host, port, section_bytes)
                last_ok = last_ok and ok
                total_sent += sent
            
            # Update health monitor heartbeat if transaction sent successfully
            if last_ok and _health_monitor_available:
                health_monitor.update_transaction_heartbeat()
            
            return last_ok, total_sent
