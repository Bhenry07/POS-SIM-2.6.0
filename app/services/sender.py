# app/services/sender.py
import asyncio
import json
import time
from typing import Dict, Any, Tuple
from pathlib import Path

from .formatters import to_text
from ..utils.logger import get_logger
from ..utils.settings import settings  # ensure settings is available

log = get_logger("sender")

OUTBOX_DIR = Path("data/outbox")

def _build_payload(txn: Dict[str, Any], fmt: str, line_ts: str) -> bytes:
    f = (fmt or "").upper()


    if f == "TEXT":
        # Only output plain text, no legacy/translator compatibility
        text = to_text(
            txn,
            line_ts=line_ts or "EPOCH",
            add_blank_lines=True,  # ensure blank lines like your sample
        )
        return text.encode("utf-8")

    if f == "JSON" or f == "MNR_JSON":
        return (json.dumps(txn, ensure_ascii=False) + "\n").encode("utf-8")

    log.warning(f"Unknown message format '{fmt}', falling back to TEXT")
    text = to_text(
        txn,
        line_ts=line_ts or "EPOCH",
        add_blank_lines=True,
    )
    return text.encode("utf-8")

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
    try:
        t0 = time.monotonic_ns()
        reader, writer = await asyncio.open_connection(host, port)
        writer.write(payload)
        await writer.drain()
        sent = len(payload)
        writer.close()
        try:
            await writer.wait_closed()
        except Exception:
            pass
        dur_ms = (time.monotonic_ns() - t0) / 1e6
        log.debug(f"TCP send -> {host}:{port} bytes={sent} dur_ms={dur_ms:.2f}")
        return True, sent
    except Exception as e:
        log.error(f"TCP send error to {host}:{port}: {e}", exc_info=True)
        return False, 0

def _audit_write(
    txn: Dict[str, Any],
    payload: bytes,
    fmt: str,
    line_ts: str,
    host: str,
    port: int,
    proto: str,
) -> None:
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
    log.info(f"Transaction data before formatting: {json.dumps(txn, indent=2)}")
    # Write transaction JSON to a troubleshooting file in outbox
    try:
        OUTBOX_DIR.mkdir(parents=True, exist_ok=True)
        ts_ms = int(time.time() * 1000)
        base = f"{ts_ms}_TROUBLESHOOT"
        (OUTBOX_DIR / f"{base}.json").write_text(json.dumps(txn, indent=2), encoding="utf-8")
    except Exception as e:
        log.warning(f"Troubleshoot log write failed: {e}")
    payload = _build_payload(txn, fmt, line_ts)
    _audit_write(txn, payload, fmt, line_ts, host, port, proto)
    if (proto or "").upper() == "UDP":
        return await send_udp(host, port, payload)
    return await send_tcp(host, port, payload)
