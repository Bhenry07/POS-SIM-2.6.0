from typing import Dict, Any, List, Optional

def to_text_sections(txn: Dict[str, Any]) -> list:
    """
    Returns a list of strings: [header, *item_lines, footer].
    Header: banner line and all header fields per Transaction Scheme.
    Each item line: one string per product line.
    Footer: SubTotal, Tax, Total, Discount, Tender, EndTime per Transaction Scheme.
    """
    now_ny = datetime.now(NY_TZ)
    internal_start_ms = int(now_ny.timestamp() * 1000)
    internal_end_ms = internal_start_ms
    def _sec3(ms: int) -> str:
        return f"{ms/1000:.3f}"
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

    # Transaction Scheme Field Mapping (prioritize Transaction Scheme field names)
    site_id  = _first(txn, "Store", "storeId", "site_id", "siteId", "store", default="1")
    term_id  = _first(txn, "Terminal", "terminalId", "terminal_id", "terminal", default="1")
    emp_name = _first(txn, "EmployeeName", "name", "operator_name", "operatorName", "employee_name", default="Joe")
    emp_id   = _first(txn, "EmployeeId", "id", "operator", "employee_id", default="1000")
    txn_no   = _first(txn, "Id", "transactionNumber", "transaction_number", default="")
    txn_type = _first(txn, "transactionTypeCode", "transaction_type", default="SALE")

    start_iso = _iso_ms_noz(_first(
        txn, "StartTime", "start_time", "externalStartISO",
        default=_first(txn, "externalStartISO")
    ), fallback_epoch_ms=internal_start_ms)
    end_iso = _iso_ms_noz(_first(
        txn, "EndTime", "end_time", "externalEndISO",
        default=_first(txn, "externalEndISO")
    ), fallback_epoch_ms=internal_end_ms)

    items: List[Dict[str, Any]] = []
    for it in (txn.get("items") or []):
        if "name" in it and "price" in it:
            items.append(it)

    subtotal = _num(txn, "subtotal", default=None)
    tax      = _num(txn, "tax", default=None)
    total    = _num(txn, "total", "amount", default=None)
    discount_total = _num(txn, "discount_amount", "discount_total", default=None)
    tender_label = _first(txn, "payment_label", "tender_label", "extStr1", default="Cash")
    tender_amount = _num(txn, "payment_amount", "tender_amount", default=None)
    
    # Extract extStr fields for customer data
    ext_str2 = _first(txn, "extStr2", default=None)
    ext_str3 = _first(txn, "extStr3", default=None)
    ext_str4 = _first(txn, "extStr4", default=None)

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
            if tender_label == "Cash":
                tl = _first(it, "subType", default=None)
                if tl:
                    tender_label = tl

    subtotal = subtotal if subtotal is not None else 0.0
    tax      = tax if tax is not None else 0.0
    if total is None:
        total = round((subtotal or 0.0) + (tax or 0.0), 2)
    if discount_total is None:
        discount_total = 0.0
    if tender_amount is None:
        tender_amount = total

    # Header - Transaction Scheme format
    # Banner with transaction type
    header = f"-------------- {txn_type} ---------------\n"
    # Header fields per Transaction Scheme specification
    header += f"StartTime: {start_iso}\n"
    header += f"Store: {site_id}\n"
    header += f"Terminal: {term_id}\n"
    header += f"EmployeeName: {emp_name}\n"
    header += f"EmployeeId: {emp_id}\n"
    header += f"Id: {txn_no}\n"
    # Include extStr fields if present (customer data)
    if ext_str2:
        header += f"extStr2: {ext_str2}\n"
    if ext_str3:
        header += f"extStr3: {ext_str3}\n"
    if ext_str4:
        header += f"extStr4: {ext_str4}\n"

    # Item lines - Transaction Scheme format
    # Format per PDF spec: Each item line sent separately with blank line after
    # Example from PDF: 
    #   1634924336.583 * Outerwear\t 1 $10.21\n
    #   1634924336.583 \n
    # Each item and its blank line are separate sections to simulate scanning
    item_lines = []
    for it in items:
        name  = it.get("name", "Item")
        qty   = it.get("qty", 1)
        price = it.get("price", 0.0)
        voided = it.get("void", False)
        refunded = it.get("refund", False)
        
        # Per POS Simulator documentation:
        # VOID items: "* Cameras\t 2 (VOID) $301.82\n"
        # REFUND items: "* Beauty & Cosmetics 1 (Refund) $16.72\n"
        if voided:
            item_lines.append(f"* {name}\t {qty} (VOID) ${abs(price):.2f}\n")
            item_lines.append("\n")  # Blank line as separate section
        elif refunded:
            item_lines.append(f"* {name} {abs(qty)} (Refund) ${abs(price):.2f}\n")
            item_lines.append("\n")  # Blank line as separate section
        else:
            item_lines.append(f"* {name}\t {qty} ${price:.2f}\n")
            item_lines.append("\n")  # Blank line as separate section
    
    # Add discount as separate line item if present
    # Per documentation: "* 18.00% Discount: $298.60\n"
    if discount_total is not None and discount_total > 0:
        # Check if we have discount code info
        discount_code = _first(txn, "discountCode", default=None)
        if discount_code:
            item_lines.append(f"* Discount ({discount_code}): ${discount_total:.2f}\n")
        else:
            item_lines.append(f"* Discount: ${discount_total:.2f}\n")
        item_lines.append("\n")  # Blank line as separate section

    # Footer - Transaction Scheme format
    # SubTotal, then Tax, Total, Discount (if applicable), Tender, EndTime
    footer = f"SubTotal: ${subtotal:.2f}\n"
    footer += f"Tax: ${tax:.2f}\n"
    footer += f"Total: ${total:.2f}\n"
    
    # Include Discount line only if discount exists and is > 0
    if discount_total is not None and discount_total > 0:
        footer += f"Discount: ${discount_total:.2f}\n"
    
    footer += f"{tender_label}: ${tender_amount:.2f}\n"
    
    # Include extStr fields in footer if present (customer data)
    if ext_str2:
        footer += f"extStr2: {ext_str2}\n"
    if ext_str3:
        footer += f"extStr3: {ext_str3}\n"
    if ext_str4:
        footer += f"extStr4: {ext_str4}\n"
    
    footer += f"EndTime: {end_iso}\n"

    return [header] + item_lines + [footer]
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

def _iso_ms_noz(dt: Optional[str], fallback_epoch_ms: Optional[int] = None) -> str:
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

def to_text(txn: Dict[str, Any], line_ts: str = "", **__) -> str:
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

    # Header fields - Transaction Scheme mapping (prioritize Transaction Scheme field names)
    site_id  = _first(txn, "Store", "storeId", "site_id", "siteId", "store", default="1")
    term_id  = _first(txn, "Terminal", "terminalId", "terminal_id", "terminal", default="1")
    emp_name = _first(txn, "EmployeeName", "name", "operator_name", "operatorName", "employee_name", default="Joe")
    emp_id   = _first(txn, "EmployeeId", "id", "operator", "employee_id", default="1000")
    txn_no   = _first(txn, "Id", "transactionNumber", "transaction_number", default="")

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

    # Items: always output each item in the items array, using name/description, qty/quantity, price/unitPrice
    items: List[Dict[str, Any]] = []
    for it in (txn.get("items") or []):
        # Accept any item with a name and price (support multiple field names)
        has_name = "name" in it or "description" in it
        has_price = "price" in it or "unitPrice" in it or "totalPrice" in it
        if has_name and has_price:
            # Normalize field names for consistent access
            normalized_item = {
                "name": it.get("name") or it.get("description", "Item"),
                "qty": it.get("qty") or it.get("quantity", 1),
                "price": it.get("price") or it.get("unitPrice") or it.get("totalPrice", 0.0),
                "void": it.get("void", False),
                "refund": it.get("refund", False)
            }
            items.append(normalized_item)

    # Totals: SubTotal, Tax, Total, Discount, Tender (Credit/Cash/Gift/etc.)
    # Prefer reading from items[] like the translator does; fall back to top-level numbers.
    subtotal = _num(txn, "subtotal", default=None)
    tax      = _num(txn, "tax", default=None)
    total    = _num(txn, "total", "amount", default=None)
    discount_total = _num(txn, "discount_amount", "discount_total", default=None)
    
    # Check for gift card payment first (per documentation: "Gift: $165.89")
    gift_card_amount = _num(txn, "giftCardAmount", default=None)
    if gift_card_amount and gift_card_amount > 0:
        tender_label = "Gift"
        tender_amount = gift_card_amount
    else:
        tender_label = _first(txn, "payment_label", "tender_label", "paymentMethod", "extStr1", default="Cash")
        tender_amount = _num(txn, "payment_amount", "tender_amount", default=None)
        
        # Capitalize tender labels for consistency (CASH -> Cash, CREDIT -> Credit, etc.)
        if tender_label and tender_label.isupper():
            tender_label = tender_label.capitalize()
    
    # Extract extStr fields for customer data
    ext_str2 = _first(txn, "extStr2", default=None)
    ext_str3 = _first(txn, "extStr3", default=None)
    ext_str4 = _first(txn, "extStr4", default=None)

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
    # Banner (no epoch prefix)
    out.append(f"-------------- {txn_type} ---------------")

    # Header block (no epoch prefix)
    out.append(f"StartTime: {start_iso}")
    out.append(f"Store: {site_id}")
    out.append(f"Terminal: {term_id}")
    out.append(f"EmployeeName: {emp_name}")
    out.append(f"EmployeeId: {emp_id}")
    out.append(f"Id: {txn_no}")
    # Include extStr fields if present (customer data)
    if ext_str2:
        out.append(f"extStr2: {ext_str2}")
    if ext_str3:
        out.append(f"extStr3: {ext_str3}")
    if ext_str4:
        out.append(f"extStr4: {ext_str4}")

    # Insert \n after header (after the blank line)
    header = "\n".join(out) + "\n"
    out = []

    # Item lines - Format per PDF spec: Each item line sent separately
    # Example from PDF showing separate timestamps for each line:
    #   1634924336.583 * Outerwear\t 1 $10.21\n
    #   1634924336.583 \n
    # VOID items: "* Cameras\t 2 (VOID) $301.82\n"
    # REFUND items: "* Beauty & Cosmetics 1 (Refund) $16.72\n"
    item_lines = []
    for it in items:
        name  = it.get("name", "Item")
        qty   = it.get("qty", 1)
        price = it.get("price", 0.0)
        voided = it.get("void", False)
        refunded = it.get("refund", False)
        
        if voided:
            item_lines.append(f"* {name}\t {qty} (VOID) ${abs(price):.2f}\n")
            item_lines.append("\n")  # Blank line as separate entry
        elif refunded:
            item_lines.append(f"* {name} {abs(qty)} (Refund) ${abs(price):.2f}\n")
            item_lines.append("\n")  # Blank line as separate entry
        else:
            item_lines.append(f"* {name}\t {qty} ${price:.2f}\n")
            item_lines.append("\n")  # Blank line as separate entry
    
    # Discount line (if discount present and > 0)
    # Per documentation: "* 18.00% Discount: $298.60\n"
    if discount_total and discount_total > 0:
        discount_code = _first(txn, "discountCode", default=None)
        if discount_code:
            item_lines.append(f"* Discount ({discount_code}): ${discount_total:.2f}\n")
        else:
            item_lines.append(f"* Discount: ${discount_total:.2f}\n")
        item_lines.append("\n")  # Blank line as separate entry

    # SubTotal line
    item_lines.append(f"SubTotal: ${subtotal:.2f}\n")

    # Items already have \n at the end, so just concatenate them
    items_block = "".join(item_lines)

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
        # Only one \n at the end for cancelled
        return header + items_block + "\n".join(cancel_lines) + "\n"

    # Remaining totals WITHOUT epoch prefix, in fixed order
    summary_lines = [
        f"Tax: ${tax:.2f}",
        f"Total: ${total:.2f}",
        f"Discount: ${discount_total:.2f}",
        f"{tender_label}: ${tender_amount:.2f}"
    ]
    
    # Include extStr fields in footer if present (customer data)
    if ext_str2:
        summary_lines.append(f"extStr2: {ext_str2}")
    if ext_str3:
        summary_lines.append(f"extStr3: {ext_str3}")
    if ext_str4:
        summary_lines.append(f"extStr4: {ext_str4}")
    
    summary_lines.append(f"EndTime: {end_iso}")

    # Final output: header + items + summary, with \n only after header, after last product, and at the end
    return header + items_block + "\n".join(summary_lines) + "\n"
