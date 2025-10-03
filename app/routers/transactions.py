from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
from ..utils.settings import settings, get_base_dir
from ..models.state import state
from ..services.sender import send_to_target
import asyncio
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import json

router = APIRouter(prefix="/api", tags=["transactions"])

CATALOG_PATH = get_base_dir() / "data" / "catalog.json"
TAX_RATE = 0.13  # match your examples

# ------------------ helpers ------------------

def _price_of(sku: str) -> float:
    try:
        data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        for it in data:
            if str(it.get("sku")).lower() == str(sku).lower():
                return float(it.get("price", 0.0))
    except Exception:
        pass
    return 0.0

def _normalize_items(raw_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for it in raw_items or []:
        # Always resolve name and price from catalog if possible
        sku = str(it.get("sku", it.get("SKU", "")))
        qty = int(it.get("qty", it.get("quantity", 1)) or 1)
        # Try to get name and price from catalog
        name = it.get("name")
        price = it.get("price", it.get("unit_price"))
        voided = bool(it.get("void", False))
        try:
            data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
            for prod in data:
                if str(prod.get("sku")).lower() == sku.lower():
                    if not name:
                        name = prod.get("name", sku)
                    if price is None:
                        price = prod.get("price", 0.0)
                    break
        except Exception:
            pass
        # Fallbacks
        if not name:
            name = sku
        if price is None:
            price = _price_of(sku)
        item = {
            "name": name,
            "qty": qty,
            "price": float(price or 0.0),
        }
        if voided:
            item["void"] = True
        out.append(item)
    return out

async def _next_txn_number() -> int:
    state.txn_counter = (state.txn_counter or 0) + 1
    return state.txn_counter


NY_TZ = ZoneInfo("America/New_York")
def _now_ny() -> Tuple[str, int]:
    now_ny = datetime.now(NY_TZ)
    iso = now_ny.strftime("%Y-%m-%dT%H:%M:%S.000")
    epoch_ms = int(now_ny.timestamp() * 1000)
    return iso, epoch_ms

def _calc_totals(items: List[Dict[str, Any]]) -> Dict[str, float]:
    subtotal = sum((it["qty"] * it["price"]) for it in items)
    tax = round(subtotal * TAX_RATE, 2)
    total = round(subtotal + tax, 2)
    return {"subtotal": round(subtotal, 2), "tax": tax, "total": total}

def _apply_identity_defaults(txn: Dict[str, Any]) -> None:
    txn.setdefault("site_id", str(settings.site_id))
    txn.setdefault("terminal_id", str(settings.terminal_id))
    txn.setdefault("operator", str(settings.operator))
    txn.setdefault("operator_name", str(settings.operator_name))

def _build_txn_from_items(
    items_in: List[Dict[str, Any]],
    payment_method: str,
    store: Optional[str] = None,
    terminal: Optional[str] = None,
    employee_id: Optional[str] = None,
    employee_name: Optional[str] = None,
    transaction_number: Optional[int] = None,
) -> Dict[str, Any]:
    items = _normalize_items(items_in)
    totals = _calc_totals(items)
    start_iso, start_epoch = _now_ny()
    txn = {
        "items": items,
        "payment_label": payment_method or "Cash",
        "start_time": start_iso,
        "end_time": start_iso,
        "internalStartUTC": start_epoch,
        "internalEndUTC": start_epoch,
        "transaction_number": transaction_number,
        **totals,
    }
    # identity
    txn["site_id"] = str(store) if store is not None else str(settings.site_id)
    txn["terminal_id"] = str(terminal) if terminal is not None else str(settings.terminal_id)
    txn["operator"] = str(employee_id) if employee_id is not None else str(settings.operator)
    txn["operator_name"] = str(employee_name) if employee_name is not None else str(settings.operator_name)
    return txn

async def _send_and_record(txn: Dict[str, Any]) -> Dict[str, Any]:
    # If terminal_id is present, try to use its config from config.json terminals
    import json
    from app.routers.config import CONFIG_PATH
    persisted = {}
    try:
        persisted = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        pass
    terminals = persisted.get("terminals", [])
    term_id = txn.get("terminal_id")
    term_cfg = None
    if term_id:
        for t in terminals:
            if t.get("terminal_id") == term_id:
                term_cfg = t
                break
    # Ensure transaction_number is present so 'Id' is never blank in TEXT output
    if not txn.get("transaction_number"):
        try:
            txn["transaction_number"] = await _next_txn_number()
        except Exception:
            # fallback to a timestamp-based id if counter fails
            txn["transaction_number"] = int(time.time() * 1000)

    # Use terminal config if found, else fallback to global settings
    host = settings.target_host
    port = int(settings.target_port)
    proto = settings.target_proto
    fmt = settings.message_format
    line_ts = settings.line_timestamp
    if term_cfg:
        # Optionally allow per-terminal host/port/proto in the future
        txn["site_id"] = term_cfg.get("site_id", txn.get("site_id"))
        txn["operator"] = term_cfg.get("operator", txn.get("operator"))
        txn["operator_name"] = term_cfg.get("operator_name", txn.get("operator_name"))
        # terminal_id already set
    ok, sent = await send_to_target(txn, host, port, proto, fmt, line_ts)
    evt = {
        "ts": int(time.time() * 1000),
        "status": "OK" if ok else "FAILED",
        "bytes": sent,
        "dest": f"{host}:{port}/{proto}",
        "summary": f"{txn.get('transaction_number','')}/{txn.get('total','')}",
    }
    state.history.append(evt)
    return {"status": "OK" if ok else "FAILED", "bytes": sent}

# ------------------ routes ------------------

@router.post("/transactions/send")
async def send_transaction(payload: Dict[str, Any]):
    """
    Accept a FULL transaction JSON and send it.
    If items are present but totals/identity are missing, we fill them.
    """
    try:
        txn = dict(payload or {})
        # If items present and any of totals missing, compute them
        items = txn.get("items") or []
        if items and not all(k in txn for k in ("subtotal", "tax", "total")):
            totals = _calc_totals(_normalize_items(items))
            txn.update(totals)
            txn.setdefault("payment_label", txn.get("payment_method", "Cash"))
            start_iso, start_epoch = _now_ny()
            txn.setdefault("start_time", start_iso)
            txn.setdefault("end_time", start_iso)
            txn.setdefault("internalStartUTC", start_epoch)
            txn.setdefault("internalEndUTC", start_epoch)
        # Ensure identity from settings if absent
        _apply_identity_defaults(txn)
        # Give a transaction_number if none provided
        txn.setdefault("transaction_number", await _next_txn_number())
        return await _send_and_record(txn)
    except Exception as e:
        raise HTTPException(400, f"Invalid transaction payload: {e}")

@router.post("/transactions/from_items")
async def send_from_items(payload: Dict[str, Any]):
    """
    Accepts { items:[{sku, qty}], payment_method?: "Cash" | "Credit", ... }
    """
    raw_items = payload.get("items") or []
    if not raw_items:
        raise HTTPException(400, "items[] required")

    items = _normalize_items(raw_items)
    txn_num = await _next_txn_number()

    import logging
    logging.basicConfig(level=logging.INFO)
    print("[DEBUG] Incoming payload:", payload)
    discount = payload.get("discount")
    discount = float(discount) if discount is not None else 0.0
    # Calculate subtotal
    subtotal = sum(it["qty"] * it["price"] for it in items)
    subtotal_after_discount = subtotal - discount
    tax = round(subtotal_after_discount * TAX_RATE, 2)
    total = round(subtotal_after_discount + tax, 2)
    txn = _build_txn_from_items(
        items_in=items,
        payment_method=payload.get("payment_method", "Cash"),
        store=payload.get("store"),
        terminal=payload.get("terminal"),
        employee_id=payload.get("employee_id"),
        employee_name=payload.get("employee_name"),
        transaction_number=txn_num,
    )
    # Only set discount_amount if discount > 0, otherwise remove it
    if discount > 0:
        txn["discount_amount"] = discount
    else:
        txn.pop("discount_amount", None)
    is_cancel = payload.get("payment_method", "").lower() == "cancel"
    if is_cancel:
        # For TransactionCancelled, set all totals to 0
        txn["subtotal"] = 0.0
        txn["tax"] = 0.0
        txn["total"] = 0.0
        txn["discount_amount"] = 0.0
        txn["payment_label"] = "Cancel"
        txn["tender_label"] = "Cancel"
        txn["tender_amount"] = 0.00
        txn["transaction_cancelled"] = True
    else:
        txn["subtotal"] = round(subtotal_after_discount, 2)
        txn["tax"] = tax
        txn["total"] = total
        # If payment_method is Gift Card, set payment_label to Gift Card
        if payload.get("payment_method", "").lower() == "gift card":
            txn["payment_label"] = "Gift Card"
    print("[DEBUG] Outgoing transaction:", txn)
    return await _send_and_record(txn)
