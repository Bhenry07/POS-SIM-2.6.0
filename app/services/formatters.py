from typing import Dict, Any, List, Optional

import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

_ITEM_NAME_W = 12  # unused now, but left for compatibility

def _epoch_now():
    now = time.time()
    return f"{now:.3f}", str(int(now))


# Always use America/New_York timezone for transaction times
NY_TZ = ZoneInfo("America/New_York")



def _iso_ms_noz_from_epoch(epoch_ms: int) -> str:
    """
    Convert epoch ms (assumed UTC) to America/New_York local time ISO string with actual millis.
    """
    dt_utc = datetime.fromtimestamp(epoch_ms / 1000, tz=timezone.utc)
    dt_ny = dt_utc.astimezone(NY_TZ)
    ms = int(epoch_ms % 1000)
    return dt_ny.strftime(f"%Y-%m-%dT%H:%M:%S.{ms:03d}")

def _iso_ms_noz(dt: Optional[str], fallback_epoch_ms: int = None) -> str:
    """
    Normalize to 'YYYY-MM-DDTHH:MM:SS.mmm' (no trailing Z).
    Accepts strings with/without millis and optional 'Z'.
    If dt is None/empty, use fallback_epoch_ms (converted to NY), else current NY time.
    """
    s = (dt or "").strip()
    if not s:
        if fallback_epoch_ms is not None:
            return _iso_ms_noz_from_epoch(fallback_epoch_ms)
        now = datetime.now(NY_TZ)
        ms = int(now.microsecond / 1000)
        return now.strftime(f"%Y-%m-%dT%H:%M:%S.{ms:03d}")
    if s.endswith("Z"):
        s = s[:-1]
    if "." not in s:
        return s + ".000"
    head, tail = s.split(".", 1)
    ms = (tail + "000")[:3]
    return f"{head}.{ms}"

def _first(d: Dict[str, Any], *keys: str, default: Optional[str] = "") -> str:
    for k in keys:
        if k in d and d[k] not in (None, ""):
            return str(d[k])
    return "" if default is None else str(default)

def _num(d: Dict[str, Any], *keys: str, default: Optional[float] = 0.0) -> Optional[float]:
    for k in keys:
        if k in d and d[k] not in (None, ""):
            try:
                return float(d[k])
            except Exception:
                continue
    if default is None:
        return None
    try:
        return float(default)
    except Exception:
        return None

def _int(d: Dict[str, Any], *keys: str, default: int = 1) -> int:
    for k in keys:
        if k in d and d[k] not in (None, ""):
            try:
                return int(d[k])
            except Exception:
                continue
    try:
        return int(default)
    except Exception:
        return 1

def to_text(txn: Dict[str, Any], *_, **__) -> str:
    """
    EXACT recorder-style formatting to match your working sample:
    - Epoch prefix on banner, each item line, and SubTotal line only.
    - No epoch prefix on Start/Store/Terminal/Employee/Id, nor on Tax/Total/Discount/Tender/EndTime.
    - Tabs between item name and quantity.
    - All times reflect America/New_York local time.
    """
    # Get NY local time for transaction
    now_ny = datetime.now(NY_TZ)
    internal_start_ms = int(now_ny.timestamp() * 1000)
    internal_end_ms = internal_start_ms

    def _sec3(ms: int) -> str:
        return f"{ms/1000:.3f}"

    # If the transaction provides explicit Start/End UTC, use those (converted to NY), else use now
    provided_start_utc = _num(txn, "internalStartUTC", default=None)
    provided_end_utc = _num(txn, "internalEndUTC", default=None)
    if provided_start_utc:
        dt_utc = datetime.fromtimestamp(provided_start_utc / 1000, tz=timezone.utc)
        dt_ny = dt_utc.astimezone(NY_TZ)
        internal_start_ms = int(dt_ny.timestamp() * 1000)
    if provided_end_utc:
        dt_utc = datetime.fromtimestamp(provided_end_utc / 1000, tz=timezone.utc)
        dt_ny = dt_utc.astimezone(NY_TZ)
        internal_end_ms = int(dt_ny.timestamp() * 1000)

    # Header fields (your mapping first; POSSimulator fallbacks second)
    site_id  = _first(txn, "storeId", "site_id", "siteId", "store", "Store", default="1")
    term_id  = _first(txn, "terminalId", "terminal_id", "terminalId", "terminal", "Terminal", default="1")
    emp_name = _first(txn, "name", "operator_name", "operatorName", "employee_name", "EmployeeName", default="Joe")
    emp_id   = _first(txn, "id", "operator", "employee_id", "EmployeeId", default="1000")
    txn_no   = _first(txn, "transactionNumber", "transaction_number", "Id", default="")

    txn_type = _first(txn, "transactionTypeCode", "transaction_type", default="SALE")

    # Start/End times (ISO with millis, no Z, always America/New_York, from internal UTC epoch if present)
    start_iso = _iso_ms_noz(_first(
        txn, "StartTime", "start_time", "externalStartISO",
        default=_first(txn, "externalStartISO")
    ), fallback_epoch_ms=internal_start_ms)
    end_iso = _iso_ms_noz(_first(
        txn, "EndTime", "end_time", "externalEndISO",
        default=_first(txn, "externalEndISO")
    ), fallback_epoch_ms=internal_end_ms)

    # Items: always output each item in the items array, using name, qty, price
    items: List[Dict[str, Any]] = []
    for it in (txn.get("items") or []):
        # Accept any item with a name and price
        if "name" in it and "price" in it:
            items.append(it)

    # Totals: SubTotal, Tax, Total, Discount, Tender (Credit/Cash/etc.) :contentReference[oaicite:3]{index=3}
    # Prefer reading from items[] like the translator does; fall back to top-level numbers.
    subtotal = _num(txn, "subtotal", default=None)
    tax      = _num(txn, "tax", default=None)
    total    = _num(txn, "total", "amount", default=None)
    discount_total = _num(txn, "discount_amount", "discount_total", default=None)
    tender_label = _first(txn, "payment_label", "tender_label", "extStr1", default="Cash")
    tender_amount = _num(txn, "payment_amount", "tender_amount", default=None)

    # Derive from items[] when not provided
    for it in (txn.get("items") or []):
        t = (it.get("type") or "").lower()
        if t == "total":
            sub = (it.get("subType") or "").lower()
            if sub == "subtotal" and subtotal is None:
                subtotal = _num(it, "amount", default=0.0)
            elif not sub and total is None:
                total = _num(it, "amount", default=0.0)
            elif sub == "total discount" and discount_total is None:
                discount_total = _num(it, "amount", default=0.0)
        elif t == "tax" and tax is None:
            tax = _num(it, "amount", default=0.0)
        elif t in ("credittendertotal", "creditdebittender") and tender_amount is None:
            tender_amount = _num(it, "amount", default=0.0)
            if tender_label == "Cash":  # prefer item subType label if present
                tl = _first(it, "subType", default=None)
                if tl:
                    tender_label = tl

    # Final fallbacks
    subtotal = subtotal if subtotal is not None else 0.0
    tax      = tax if tax is not None else 0.0
    # If still none, total = subtotal + tax as a safe fallback
    if total is None:
        total = round((subtotal or 0.0) + (tax or 0.0), 2)
    if discount_total is None:
        discount_total = 0.0
    if tender_amount is None:
        tender_amount = total

    # Build output lines in the exact order/prefix pattern of your sample.
    out: List[str] = []
    # Banner (with epoch prefix = internalStartUTC)
    out.append(f"{_sec3(internal_start_ms)} -------------- {txn_type} ---------------")

    # Header block (no epoch prefix)
    out.append(f"StartTime: {start_iso}")
    out.append(f"Store: {site_id}")
    out.append(f"Terminal: {term_id}")
    out.append(f"EmployeeName: {emp_name}")
    out.append(f"EmployeeId: {emp_id}")
    out.append(f"Id: {txn_no}")

    # Insert \n\r after header (after the blank line)
    header = "\n".join(out) + "\n\r"
    out = []

    # Item lines (each with a small increasing epoch; start just after internalStartUTC)
    ts = internal_start_ms
    item_lines = []
    for it in items:
        ts += 1  # +1ms per item (any tiny increment is fine)
        name  = it.get("name", "Item")
        qty   = it.get("qty", 1)
        price = it.get("price", 0.0)
        voided = it.get("void", False)
        if voided:
            item_lines.append(f"{_sec3(ts)} * {name}\t {qty} (VOID) ${price:.2f}")
        else:
            item_lines.append(f"{_sec3(ts)} * {name}\t {qty} ${price:.2f}")
    # No extra blank line after each item

    # Discount line (if discount present and > 0)
    if discount_total and discount_total > 0:
        ts += 1
        item_lines.append(f"{_sec3(ts)} * Discount\t 1 -${discount_total:.2f}")

    # SubTotal line with epoch prefix == internalEndUTC
    item_lines.append(f"{_sec3(internal_end_ms)} SubTotal: ${subtotal:.2f}")

    # Insert \n\r after the last product/discount/subtotal line
    items_block = "\n".join(item_lines) + "\n\r"

    # For TransactionCancelled, output TransactionCancelled and set all totals to 0
    if txn.get("transaction_cancelled") or tender_label.lower() == "cancel":
        cancel_lines = [
            "TransactionCancelled",
            f"Tax: $0.00",
            f"Total: $0.00",
            f"Discount: $0.00",
            f"{tender_label}: $0.00",
            f"EndTime: {end_iso}"
        ]
        # Only one \n\r at the end for cancelled
        return header + items_block + "\n".join(cancel_lines) + "\n\r"

    # Remaining totals WITHOUT epoch prefix, in fixed order
    summary_lines = [
        f"Tax: ${tax:.2f}",
        f"Total: ${total:.2f}",
        f"Discount: ${discount_total:.2f}",
        f"{tender_label}: ${tender_amount:.2f}",
        f"EndTime: {end_iso}"
    ]

    # Final output: header + items + summary, with \n\r only after header, after last product, and at the end
    return header + items_block + "\n".join(summary_lines) + "\n\r"
