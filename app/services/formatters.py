from typing import Dict, Any, List, Optional
import time

_ITEM_NAME_W = 12  # unused now, but left for compatibility

def _epoch_now():
    now = time.time()
    return f"{now:.3f}", str(int(now))

def _iso_ms_noz(dt: Optional[str]) -> str:
    """
    Normalize to 'YYYY-MM-DDTHH:MM:SS.mmm' (no trailing Z).
    Accepts strings with/without millis and optional 'Z'.
    """
    s = (dt or "").strip()
    if not s:
        t = time.gmtime()
        return (f"{t.tm_year:04d}-{t.tm_mon:02d}-{t.tm_mday:02d}T"
                f"{t.tm_hour:02d}:{t.tm_min:02d}:{t.tm_sec:02d}.000")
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
    """
    # Pull internal/external times (ms since epoch if provided)
    internal_start_ms = int(_num(txn, "internalStartUTC", default=int(time.time() * 1000)) or 0)
    internal_end_ms   = int(_num(txn, "internalEndUTC",   default=internal_start_ms) or internal_start_ms)

    # Convert to seconds with 3 decimals for prefixes
    def _sec3(ms: int) -> str:
        return f"{ms/1000:.3f}"

    # Header fields (your mapping first; POSSimulator fallbacks second)
    site_id  = _first(txn, "storeId", "site_id", "siteId", "store", "Store", default="1")
    term_id  = _first(txn, "terminalId", "terminal_id", "terminalId", "terminal", "Terminal", default="1")
    emp_name = _first(txn, "name", "operator_name", "operatorName", "employee_name", "EmployeeName", default="Joe")
    emp_id   = _first(txn, "id", "operator", "employee_id", "EmployeeId", default="1000")
    txn_no   = _first(txn, "transactionNumber", "transaction_number", "Id", default="")

    txn_type = _first(txn, "transactionTypeCode", "transaction_type", default="SALE")

    # Start/End times (ISO with millis, no Z)
    start_iso = _iso_ms_noz(_first(
        txn, "StartTime", "start_time", "externalStartISO",
        default=_first(txn, "externalStartISO")
    ))
    end_iso = _iso_ms_noz(_first(
        txn, "EndTime", "end_time", "externalEndISO",
        default=_first(txn, "externalEndISO")
    ))

    # Items come from array; in your JSON, sale items: {text, quantity, amount} :contentReference[oaicite:2]{index=2}
    items: List[Dict[str, Any]] = []
    for it in (txn.get("items") or []):
        t = (it.get("type") or "").lower()
        if t == "sale" or ("text" in it and "amount" in it):  # be lenient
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

    # Build output lines in the exact order/prefix pattern of your sample. :contentReference[oaicite:4]{index=4}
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

    # Item lines (each with a small increasing epoch; start just after internalStartUTC)
    ts = internal_start_ms
    for it in items:
        ts += 1  # +1ms per item (any tiny increment is fine)
        name  = _first(it, "text", "name", "item", "Item", default="Item")
        qty   = _int(it, "quantity", "qty", default=1)
        price = _num(it, "amount", "price", "unit_price", default=0.0) or 0.0
        # "* {name}\t {qty} ${price}" with a TAB before qty
        out.append(f"{_sec3(ts)} * {name}\t {qty} ${price:.2f}")

    # SubTotal line with epoch prefix == internalEndUTC
    out.append(f"{_sec3(internal_end_ms)} SubTotal: ${subtotal:.2f}")

    # Remaining totals WITHOUT epoch prefix, in fixed order
    out.append(f"Tax: ${tax:.2f}")
    out.append(f"Total: ${total:.2f}")
    out.append(f"Discount: ${discount_total:.2f}")
    out.append(f"{tender_label}: ${tender_amount:.2f}")
    out.append(f"EndTime: {end_iso}")

    return "\n".join(out)
