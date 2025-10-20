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
    """
    Normalize items from raw input and expand multiple quantities into individual items.
    This ensures that if qty > 1, each item is listed individually in the transaction.
    """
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
        
        # Add each item individually (qty times) instead of one item with qty > 1
        # This ensures proper line-by-line display in transaction output
        for _ in range(qty):
            item = {
                "name": name,
                "qty": 1,  # Each line item has qty=1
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

def _calc_totals(items: List[Dict[str, Any]], discount: float = 0.0) -> Dict[str, float]:
    """Calculate accurate totals with proper rounding"""
    # Calculate subtotal from items (excluding voided items)
    subtotal = sum(
        (it["qty"] * it["price"]) for it in items 
        if not it.get("void", False)
    )
    
    # Round subtotal to 2 decimal places
    subtotal = round(subtotal, 2)
    
    # Apply discount
    discount = round(discount, 2)
    subtotal_after_discount = round(subtotal - discount, 2)
    
    # Ensure subtotal after discount is not negative
    if subtotal_after_discount < 0:
        subtotal_after_discount = 0.0
    
    # Calculate tax on subtotal after discount
    tax = round(subtotal_after_discount * TAX_RATE, 2)
    total = round(subtotal_after_discount + tax, 2)
    
    return {
        "subtotal": subtotal,
        "subtotal_after_discount": subtotal_after_discount, 
        "tax": tax, 
        "total": total,
        "discount_amount": discount
    }

def _validate_transaction_math(txn: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and correct transaction math to ensure accuracy and completeness"""
    items = txn.get("items", [])
    if not items:
        return txn
    
    # Calculate expected totals from items
    discount = float(txn.get("discount_amount", 0.0))
    expected_totals = _calc_totals(_normalize_items(items), discount)
    
    # Check if current totals exist and match expected totals (within 1 cent tolerance)
    current_subtotal = txn.get("subtotal")
    current_tax = txn.get("tax")
    current_total = txn.get("total")
    
    # Handle missing (blank) totals
    missing_totals = []
    if current_subtotal is None or current_subtotal == "":
        missing_totals.append("subtotal")
        current_subtotal = 0.0
    else:
        current_subtotal = float(current_subtotal)
        
    if current_tax is None or current_tax == "":
        missing_totals.append("tax")
        current_tax = 0.0
    else:
        current_tax = float(current_tax)
        
    if current_total is None or current_total == "":
        missing_totals.append("total")
        current_total = 0.0
    else:
        current_total = float(current_total)
    
    tolerance = 0.01
    
    subtotal_mismatch = abs(current_subtotal - expected_totals["subtotal_after_discount"]) > tolerance
    tax_mismatch = abs(current_tax - expected_totals["tax"]) > tolerance
    total_mismatch = abs(current_total - expected_totals["total"]) > tolerance
    
    if missing_totals or subtotal_mismatch or tax_mismatch or total_mismatch:
        if missing_totals:
            print(f"[WARNING] Missing totals detected: {', '.join(missing_totals)}")
        if subtotal_mismatch or tax_mismatch or total_mismatch:
            print(f"[WARNING] Transaction math correction:")
            print(f"  Original: subtotal={current_subtotal}, tax={current_tax}, total={current_total}")
        
        print(f"  Corrected: subtotal={expected_totals['subtotal_after_discount']}, tax={expected_totals['tax']}, total={expected_totals['total']}")
        
        # Correct the transaction
        txn["subtotal"] = expected_totals["subtotal_after_discount"]
        txn["tax"] = expected_totals["tax"]
        txn["total"] = expected_totals["total"]
        txn["discount_amount"] = expected_totals["discount_amount"]
        
        # Ensure tender amount matches total if not set
        if not txn.get("tender_amount"):
            txn["tender_amount"] = expected_totals["total"]
    
    return txn

def _apply_identity_defaults(txn: Dict[str, Any]) -> None:
    txn.setdefault("site_id", str(settings.site_id))
    txn.setdefault("terminal_id", str(settings.terminal_id))
    txn.setdefault("operator", str(settings.operator))
    txn.setdefault("operator_name", str(settings.operator_name))

def _build_txn_from_items(
    items_in: List[Dict[str, Any]],
    payment_method: str,
    discount: float = 0.0,
    store: Optional[str] = None,
    terminal: Optional[str] = None,
    employee_id: Optional[str] = None,
    employee_name: Optional[str] = None,
    transaction_number: Optional[int] = None,
) -> Dict[str, Any]:
    items = _normalize_items(items_in)
    totals = _calc_totals(items, discount)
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
    
    # Track successful POS transactions in debug stats
    if ok and sent > 0:
        try:
            from app.services.debug.stats_collector import get_stats_collector
            collector = get_stats_collector()
            collector.increment_transaction()
        except Exception as e:
            # Don't let stats tracking break transaction processing
            pass
    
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
            # Get discount if present
            discount = float(txn.get("discount_amount", 0.0))
            totals = _calc_totals(_normalize_items(items), discount)
            txn.update(totals)
            # Use subtotal_after_discount for display
            txn["subtotal"] = totals["subtotal_after_discount"]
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
        
        # Validate transaction math before sending
        txn = _validate_transaction_math(txn)
        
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
    
    # Get discount and ensure it's a float
    discount = payload.get("discount")
    discount = float(discount) if discount is not None else 0.0
    
    # Build transaction with accurate calculations
    txn = _build_txn_from_items(
        items_in=items,
        payment_method=payload.get("payment_method", "Cash"),
        discount=discount,
        store=payload.get("store"),
        terminal=payload.get("terminal"),
        employee_id=payload.get("employee_id"),
        employee_name=payload.get("employee_name"),
        transaction_number=txn_num,
    )
    
    # Handle special transaction types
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
        # Use the calculated totals from _calc_totals
        # Note: subtotal in txn should be the subtotal after discount for display
        txn["subtotal"] = txn["subtotal_after_discount"]
        # If payment_method is Gift Card, set payment_label to Gift Card
        if payload.get("payment_method", "").lower() == "gift card":
            txn["payment_label"] = "Gift Card"
    
    print("[DEBUG] Outgoing transaction:", txn)
    
    # Validate transaction math before sending
    txn = _validate_transaction_math(txn)
    
    return await _send_and_record(txn)


# ------------------ Enhanced POS Features ------------------

@router.post("/transactions/return")
async def process_return(payload: Dict[str, Any]):
    """
    Process a return transaction
    Expected payload: {
        "original_transaction_id": "12345",
        "items": [{"sku": "SKU-001", "qty": 1, "reason": "defective"}],
        "terminal": "Terminal1",
        "employee_id": "001",
        "employee_name": "Manager"
    }
    """
    try:
        items = _normalize_items(payload.get("items", []))
        if not items:
            raise HTTPException(400, "Items required for return")
        
        # Calculate return amounts (negative values)
        for item in items:
            item["qty"] = -abs(item["qty"])  # Ensure negative quantity
            item["return_reason"] = item.get("reason", "customer_request")
        
        txn = _build_txn_from_items(
            items_in=items,
            payment_method="Return",
            terminal=payload.get("terminal"),
            employee_id=payload.get("employee_id"),
            employee_name=payload.get("employee_name"),
            transaction_number=await _next_txn_number()
        )
        
        # Mark as return transaction
        txn["transaction_type"] = "RETURN"
        txn["original_transaction_id"] = payload.get("original_transaction_id")
        txn["return_reason"] = payload.get("return_reason", "customer_request")
        
        # Validate and send
        txn = _validate_transaction_math(txn)
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Return processing failed: {e}")


@router.post("/transactions/exchange")
async def process_exchange(payload: Dict[str, Any]):
    """
    Process an exchange transaction
    Expected payload: {
        "returned_items": [{"sku": "SKU-001", "qty": 1}],
        "new_items": [{"sku": "SKU-002", "qty": 1}],
        "terminal": "Terminal1",
        "employee_id": "001"
    }
    """
    try:
        returned_items = _normalize_items(payload.get("returned_items", []))
        new_items = _normalize_items(payload.get("new_items", []))
        
        if not returned_items or not new_items:
            raise HTTPException(400, "Both returned_items and new_items required")
        
        # Combine items: negative quantities for returns, positive for new
        all_items = []
        
        for item in returned_items:
            item["qty"] = -abs(item["qty"])  # Negative for returns
            item["exchange_type"] = "returned"
            all_items.append(item)
            
        for item in new_items:
            item["qty"] = abs(item["qty"])   # Positive for new items
            item["exchange_type"] = "new"
            all_items.append(item)
        
        txn = _build_txn_from_items(
            items_in=all_items,
            payment_method=payload.get("payment_method", "Even Exchange"),
            terminal=payload.get("terminal"),
            employee_id=payload.get("employee_id"),
            employee_name=payload.get("employee_name"),
            transaction_number=await _next_txn_number()
        )
        
        # Mark as exchange
        txn["transaction_type"] = "EXCHANGE"
        txn["exchange_reason"] = payload.get("exchange_reason", "size_color_change")
        
        txn = _validate_transaction_math(txn)
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Exchange processing failed: {e}")


@router.post("/transactions/employee_purchase")
async def process_employee_purchase(payload: Dict[str, Any]):
    """
    Process employee purchase with discount
    Expected payload: {
        "items": [{"sku": "SKU-001", "qty": 1}],
        "employee_id": "001",
        "employee_name": "John Doe",
        "discount_percent": 15.0,
        "terminal": "Terminal1"
    }
    """
    try:
        items = _normalize_items(payload.get("items", []))
        if not items:
            raise HTTPException(400, "Items required for employee purchase")
        
        discount_percent = float(payload.get("discount_percent", 15.0))
        
        # Calculate discount amount
        subtotal = sum(item["price"] * item["qty"] for item in items)
        discount_amount = subtotal * (discount_percent / 100)
        
        txn = _build_txn_from_items(
            items_in=items,
            payment_method=payload.get("payment_method", "Employee Card"),
            discount=discount_amount,
            terminal=payload.get("terminal"),
            employee_id=payload.get("employee_id"),
            employee_name=payload.get("employee_name"),
            transaction_number=await _next_txn_number()
        )
        
        # Mark as employee purchase
        txn["transaction_type"] = "EMPLOYEE_PURCHASE"
        txn["employee_discount_percent"] = discount_percent
        txn["employee_discount_amount"] = discount_amount
        
        txn = _validate_transaction_math(txn)
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Employee purchase failed: {e}")


@router.post("/transactions/void")
async def process_void(payload: Dict[str, Any]):
    """
    Process a void transaction
    Expected payload: {
        "original_transaction_id": "12345",
        "void_reason": "customer_request",
        "terminal": "Terminal1",
        "employee_id": "001",
        "manager_override": True
    }
    """
    try:
        original_txn_id = payload.get("original_transaction_id")
        if not original_txn_id:
            raise HTTPException(400, "original_transaction_id required")
        
        txn = {
            "transaction_type": "VOID",
            "original_transaction_id": original_txn_id,
            "void_reason": payload.get("void_reason", "customer_request"),
            "manager_override": payload.get("manager_override", False),
            "items": [],
            "subtotal": 0.0,
            "tax": 0.0,
            "total": 0.0,
            "payment_method": "Void",
            "transaction_number": await _next_txn_number()
        }
        
        # Apply identity defaults
        _apply_identity_defaults(txn)
        if payload.get("terminal"):
            txn["terminal_id"] = payload["terminal"]
        if payload.get("employee_id"):
            txn["operator"] = payload["employee_id"]
        if payload.get("employee_name"):
            txn["operator_name"] = payload["employee_name"]
        
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Void processing failed: {e}")


# ------------------ Vertical Integration ------------------

@router.get("/transactions/verticals")
async def get_available_verticals():
    """Get list of available verticals for transaction testing"""
    from app.services.vertical_manager import vertical_manager
    
    verticals = []
    for vertical_type in vertical_manager.get_available_verticals():
        summary = vertical_manager.get_vertical_summary(vertical_type)
        verticals.append(summary)
    
    return {"verticals": verticals}


@router.get("/transactions/vertical/{vertical_type}/terminals")
async def get_vertical_terminals(vertical_type: str):
    """Get terminals for a specific vertical"""
    from app.services.vertical_manager import vertical_manager
    
    config = vertical_manager.load_vertical_config(vertical_type)
    if not config:
        raise HTTPException(404, f"Vertical {vertical_type} not found")
    
    terminals = vertical_manager.get_all_terminals(vertical_type)
    return {
        "vertical_type": vertical_type,
        "chain_name": config.chain_name,
        "terminals": [
            {
                "terminal_id": t.terminal_id,
                "terminal_name": t.terminal_name,
                "site_id": next((s.site_id for s in config.sites for term in s.terminals if term.terminal_id == t.terminal_id), None),
                "operator_id": t.operator_id,
                "operator_name": t.operator_name,
                "rtsp_url": t.rtsp_url
            }
            for t in terminals
        ]
    }


@router.get("/transactions/vertical/{vertical_type}/catalog")
async def get_vertical_catalog(vertical_type: str):
    """Get product catalog for a specific vertical"""
    from app.services.vertical_manager import vertical_manager
    
    catalog = vertical_manager.load_vertical_catalog(vertical_type)
    if not catalog:
        raise HTTPException(404, f"Catalog for {vertical_type} not found")
    
    return {
        "vertical_type": catalog.vertical_type,
        "chain_name": catalog.chain_name,
        "items": [
            {
                "sku": item.sku,
                "name": item.name,
                "price": item.price,
                "category": item.category,
                "description": item.description,
                "returnable": item.returnable,
                "exchangeable": item.exchangeable,
                "loyalty_points": item.loyalty_points
            }
            for item in catalog.items
        ],
        "categories": list(set(item.category for item in catalog.items))
    }


# ------------------ QSR Transaction Types ------------------

@router.post("/transactions/qsr/dine_in")
async def process_dine_in(payload: Dict[str, Any]):
    """
    Process a dine-in transaction for QSR
    Expected payload: {
        "items": [{"sku": "BURGER-001", "qty": 1}],
        "table_number": "T5",
        "customer_name": "John Doe",
        "terminal": "FB001_Register1",
        "payment_method": "Credit Card"
    }
    """
    try:
        items = _normalize_items(payload.get("items", []))
        if not items:
            raise HTTPException(400, "Items required for dine-in order")
        
        txn = _build_txn_from_items(
            items_in=items,
            payment_method=payload.get("payment_method", "Cash"),
            terminal=payload.get("terminal"),
            employee_id=payload.get("employee_id"),
            employee_name=payload.get("employee_name"),
            transaction_number=await _next_txn_number()
        )
        
        # Mark as dine-in transaction
        txn["transaction_type"] = "DINE_IN"
        txn["table_number"] = payload.get("table_number")
        txn["customer_name"] = payload.get("customer_name")
        txn["order_type"] = "dine_in"
        txn["estimated_wait_time"] = "15-20 minutes"
        
        txn = _validate_transaction_math(txn)
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Dine-in processing failed: {e}")


@router.post("/transactions/qsr/takeout")
async def process_takeout(payload: Dict[str, Any]):
    """
    Process a takeout transaction for QSR
    Expected payload: {
        "items": [{"sku": "COMBO-001", "qty": 2}],
        "customer_name": "Jane Smith",
        "phone_number": "555-0123",
        "estimated_ready_time": "12 minutes",
        "terminal": "FB001_Register2"
    }
    """
    try:
        items = _normalize_items(payload.get("items", []))
        if not items:
            raise HTTPException(400, "Items required for takeout order")
        
        txn = _build_txn_from_items(
            items_in=items,
            payment_method=payload.get("payment_method", "Cash"),
            terminal=payload.get("terminal"),
            employee_id=payload.get("employee_id"),
            employee_name=payload.get("employee_name"),
            transaction_number=await _next_txn_number()
        )
        
        # Mark as takeout transaction
        txn["transaction_type"] = "TAKEOUT"
        txn["customer_name"] = payload.get("customer_name")
        txn["phone_number"] = payload.get("phone_number")
        txn["order_type"] = "takeout"
        txn["estimated_ready_time"] = payload.get("estimated_ready_time", "10-15 minutes")
        
        txn = _validate_transaction_math(txn)
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Takeout processing failed: {e}")


@router.post("/transactions/qsr/delivery")
async def process_delivery(payload: Dict[str, Any]):
    """
    Process a delivery transaction for QSR
    Expected payload: {
        "items": [{"sku": "PIZZA-001", "qty": 1}],
        "delivery_address": "123 Main St, City, State 12345",
        "customer_name": "Bob Johnson",
        "phone_number": "555-0456",
        "delivery_instructions": "Ring doorbell",
        "terminal": "FB001_Register1"
    }
    """
    try:
        items = _normalize_items(payload.get("items", []))
        if not items:
            raise HTTPException(400, "Items required for delivery order")
        
        # Add delivery fee
        delivery_fee_item = {
            "sku": "DELIVERY-FEE",
            "name": "Delivery Fee",
            "qty": 1,
            "price": 2.99,
            "void": False
        }
        items.append(delivery_fee_item)
        
        txn = _build_txn_from_items(
            items_in=items,
            payment_method=payload.get("payment_method", "Credit Card"),
            terminal=payload.get("terminal"),
            employee_id=payload.get("employee_id"),
            employee_name=payload.get("employee_name"),
            transaction_number=await _next_txn_number()
        )
        
        # Mark as delivery transaction
        txn["transaction_type"] = "DELIVERY"
        txn["customer_name"] = payload.get("customer_name")
        txn["phone_number"] = payload.get("phone_number")
        txn["delivery_address"] = payload.get("delivery_address")
        txn["delivery_instructions"] = payload.get("delivery_instructions")
        txn["order_type"] = "delivery"
        txn["estimated_delivery_time"] = "30-45 minutes"
        txn["delivery_fee"] = 2.99
        
        txn = _validate_transaction_math(txn)
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Delivery processing failed: {e}")


@router.post("/transactions/qsr/drive_thru")
async def process_drive_thru(payload: Dict[str, Any]):
    """
    Process a drive-thru transaction for QSR
    Expected payload: {
        "items": [{"sku": "COMBO-002", "qty": 1}],
        "lane_number": 1,
        "car_make_model": "Honda Civic",
        "terminal": "FB001_Register1"
    }
    """
    try:
        items = _normalize_items(payload.get("items", []))
        if not items:
            raise HTTPException(400, "Items required for drive-thru order")
        
        txn = _build_txn_from_items(
            items_in=items,
            payment_method=payload.get("payment_method", "Credit Card"),
            terminal=payload.get("terminal"),
            employee_id=payload.get("employee_id"),
            employee_name=payload.get("employee_name"),
            transaction_number=await _next_txn_number()
        )
        
        # Mark as drive-thru transaction
        txn["transaction_type"] = "DRIVE_THRU"
        txn["lane_number"] = payload.get("lane_number")
        txn["car_make_model"] = payload.get("car_make_model")
        txn["order_type"] = "drive_thru"
        txn["service_time"] = "3-5 minutes"
        
        txn = _validate_transaction_math(txn)
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Drive-thru processing failed: {e}")


# ------------------ Retail Transaction Types ------------------

@router.post("/transactions/retail/return_to_gift_card")
async def process_return_to_gift_card(payload: Dict[str, Any]):
    """
    Process a return to gift card for retail
    Expected payload: {
        "items": [{"sku": "SHOE-001", "qty": 1, "reason": "wrong_size"}],
        "original_transaction_id": "12345",
        "gift_card_number": "GC123456789",
        "terminal": "FL001_Register1"
    }
    """
    try:
        items = _normalize_items(payload.get("items", []))
        if not items:
            raise HTTPException(400, "Items required for gift card return")
        
        # Convert to negative quantities for returns
        for item in items:
            item["qty"] = -abs(item["qty"])
            item["return_reason"] = item.get("reason", "customer_request")
        
        txn = _build_txn_from_items(
            items_in=items,
            payment_method="Gift Card Return",
            terminal=payload.get("terminal"),
            employee_id=payload.get("employee_id"),
            employee_name=payload.get("employee_name"),
            transaction_number=await _next_txn_number()
        )
        
        # Mark as gift card return
        txn["transaction_type"] = "RETURN_TO_GIFT_CARD"
        txn["original_transaction_id"] = payload.get("original_transaction_id")
        txn["gift_card_number"] = payload.get("gift_card_number")
        txn["return_method"] = "gift_card"
        
        txn = _validate_transaction_math(txn)
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Gift card return processing failed: {e}")


@router.post("/transactions/retail/return_without_receipt")
async def process_return_without_receipt(payload: Dict[str, Any]):
    """
    Process a return without receipt (store credit only)
    Expected payload: {
        "items": [{"sku": "SHIRT-001", "qty": 1}],
        "customer_id": "123456789",
        "id_type": "drivers_license",
        "manager_approval": true,
        "terminal": "FL001_Register2"
    }
    """
    try:
        items = _normalize_items(payload.get("items", []))
        if not items:
            raise HTTPException(400, "Items required for no-receipt return")
        
        # Check daily/monthly limits (simplified)
        total_return_value = sum(abs(item["qty"]) * item["price"] for item in items)
        if total_return_value > 50.00:
            raise HTTPException(400, "Return amount exceeds no-receipt limit of $50.00")
        
        # Convert to negative quantities for returns
        for item in items:
            item["qty"] = -abs(item["qty"])
            item["return_reason"] = "no_receipt"
        
        txn = _build_txn_from_items(
            items_in=items,
            payment_method="Store Credit",
            terminal=payload.get("terminal"),
            employee_id=payload.get("employee_id"),
            employee_name=payload.get("employee_name"),
            transaction_number=await _next_txn_number()
        )
        
        # Mark as no-receipt return
        txn["transaction_type"] = "RETURN_WITHOUT_RECEIPT"
        txn["customer_id"] = payload.get("customer_id")
        txn["id_type"] = payload.get("id_type")
        txn["manager_approval"] = payload.get("manager_approval", False)
        txn["return_method"] = "store_credit"
        txn["requires_id"] = True
        
        txn = _validate_transaction_math(txn)
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"No-receipt return processing failed: {e}")


@router.post("/transactions/retail/split_payment")
async def process_split_payment(payload: Dict[str, Any]):
    """
    Process a split payment transaction
    Expected payload: {
        "items": [{"sku": "SHOE-001", "qty": 2}],
        "payments": [
            {"method": "gift_card", "amount": 50.00, "card_number": "GC123456"},
            {"method": "credit_card", "amount": 89.99, "last_four": "1234"}
        ],
        "terminal": "FL001_Register1"
    }
    """
    try:
        items = _normalize_items(payload.get("items", []))
        payments = payload.get("payments", [])
        
        if not items:
            raise HTTPException(400, "Items required for split payment")
        if len(payments) < 2:
            raise HTTPException(400, "At least 2 payment methods required for split payment")
        if len(payments) > 4:
            raise HTTPException(400, "Maximum 4 payment methods allowed")
        
        # Validate payment amounts match total
        totals = _calc_totals(items)
        total_payment = sum(p["amount"] for p in payments)
        if abs(total_payment - totals["total"]) > 0.01:
            raise HTTPException(400, f"Payment total {total_payment} doesn't match transaction total {totals['total']}")
        
        txn = _build_txn_from_items(
            items_in=items,
            payment_method="Split Payment",
            terminal=payload.get("terminal"),
            employee_id=payload.get("employee_id"),
            employee_name=payload.get("employee_name"),
            transaction_number=await _next_txn_number()
        )
        
        # Mark as split payment
        txn["transaction_type"] = "SPLIT_PAYMENT"
        txn["payment_methods"] = payments
        txn["payment_count"] = len(payments)
        
        txn = _validate_transaction_math(txn)
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Split payment processing failed: {e}")


# ------------------ Banking Transaction Types ------------------

@router.post("/transactions/banking/deposit")
async def process_deposit(payload: Dict[str, Any]):
    """
    Process a banking deposit transaction
    Expected payload: {
        "account_number": "123456789",
        "deposit_type": "cash" | "check",
        "amount": 500.00,
        "cash_breakdown": {"twenties": 20, "tens": 10, "fives": 0},
        "checks": [{"check_number": "1001", "amount": 250.00, "bank": "Other Bank"}],
        "terminal": "FNB001_Teller1"
    }
    """
    try:
        account_number = payload.get("account_number")
        if not account_number:
            raise HTTPException(400, "Account number required for deposit")
        
        amount = float(payload.get("amount", 0))
        if amount <= 0:
            raise HTTPException(400, "Deposit amount must be greater than 0")
        
        # Create deposit transaction
        txn = {
            "transaction_type": "DEPOSIT",
            "account_number": account_number,
            "deposit_type": payload.get("deposit_type", "cash"),
            "amount": amount,
            "terminal_id": payload.get("terminal"),
            "teller_id": payload.get("employee_id"),
            "teller_name": payload.get("employee_name"),
            "transaction_number": await _next_txn_number(),
            "requires_id_over": amount > 3000.00,
            "customer_id_verified": payload.get("customer_id_verified", False)
        }
        
        # Add cash breakdown if provided
        if payload.get("cash_breakdown"):
            txn["cash_breakdown"] = payload["cash_breakdown"]
        
        # Add check details if provided
        if payload.get("checks"):
            txn["checks"] = payload["checks"]
            txn["check_hold_policy"] = "next_business_day"
        
        # Apply identity defaults
        _apply_identity_defaults(txn)
        
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Deposit processing failed: {e}")


@router.post("/transactions/banking/withdrawal")
async def process_withdrawal(payload: Dict[str, Any]):
    """
    Process a banking withdrawal transaction
    Expected payload: {
        "account_number": "123456789",
        "amount": 200.00,
        "denomination_preference": {"twenties": 8, "tens": 2},
        "customer_id_verified": true,
        "terminal": "FNB001_Teller1"
    }
    """
    try:
        account_number = payload.get("account_number")
        if not account_number:
            raise HTTPException(400, "Account number required for withdrawal")
        
        amount = float(payload.get("amount", 0))
        if amount <= 0:
            raise HTTPException(400, "Withdrawal amount must be greater than 0")
        if amount > 500.00:
            raise HTTPException(400, "Withdrawal amount exceeds daily limit of $500.00")
        if amount % 20 != 0:
            raise HTTPException(400, "Withdrawal amount must be in $20 increments")
        
        # Create withdrawal transaction
        txn = {
            "transaction_type": "WITHDRAWAL",
            "account_number": account_number,
            "amount": amount,
            "terminal_id": payload.get("terminal"),
            "teller_id": payload.get("employee_id"),
            "teller_name": payload.get("employee_name"),
            "transaction_number": await _next_txn_number(),
            "customer_id_verified": payload.get("customer_id_verified", False),
            "requires_id": True
        }
        
        # Add denomination preference if provided
        if payload.get("denomination_preference"):
            txn["denomination_preference"] = payload["denomination_preference"]
        
        # Apply identity defaults
        _apply_identity_defaults(txn)
        
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Withdrawal processing failed: {e}")


@router.post("/transactions/banking/transfer")
async def process_transfer(payload: Dict[str, Any]):
    """
    Process a banking transfer transaction
    Expected payload: {
        "from_account": "123456789",
        "to_account": "987654321",
        "transfer_type": "internal" | "external" | "wire",
        "amount": 1000.00,
        "memo": "Transfer to savings",
        "terminal": "FNB001_Teller1"
    }
    """
    try:
        from_account = payload.get("from_account")
        to_account = payload.get("to_account")
        
        if not from_account or not to_account:
            raise HTTPException(400, "Both from_account and to_account required")
        
        amount = float(payload.get("amount", 0))
        if amount <= 0:
            raise HTTPException(400, "Transfer amount must be greater than 0")
        
        transfer_type = payload.get("transfer_type", "internal")
        if transfer_type == "wire" and amount > 2500.00:
            raise HTTPException(400, "Wire transfer amount exceeds daily limit of $2,500.00")
        
        # Create transfer transaction
        txn = {
            "transaction_type": "TRANSFER",
            "from_account": from_account,
            "to_account": to_account,
            "transfer_type": transfer_type,
            "amount": amount,
            "memo": payload.get("memo", ""),
            "terminal_id": payload.get("terminal"),
            "teller_id": payload.get("employee_id"),
            "teller_name": payload.get("employee_name"),
            "transaction_number": await _next_txn_number(),
            "processing_time": "same_day" if transfer_type == "internal" else "1-3_business_days"
        }
        
        # Add fees based on transfer type
        if transfer_type == "wire":
            txn["transfer_fee"] = 25.00
        elif transfer_type == "external":
            txn["transfer_fee"] = 3.00
        else:
            txn["transfer_fee"] = 0.00
        
        # Apply identity defaults
        _apply_identity_defaults(txn)
        
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Transfer processing failed: {e}")


@router.post("/transactions/banking/balance_inquiry")
async def process_balance_inquiry(payload: Dict[str, Any]):
    """
    Process a balance inquiry transaction
    Expected payload: {
        "account_number": "123456789",
        "inquiry_type": "balance" | "statement" | "recent_activity",
        "include_pending": true,
        "terminal": "FNB001_Teller1"
    }
    """
    try:
        account_number = payload.get("account_number")
        if not account_number:
            raise HTTPException(400, "Account number required for balance inquiry")
        
        # Create balance inquiry transaction
        txn = {
            "transaction_type": "BALANCE_INQUIRY",
            "account_number": account_number,
            "inquiry_type": payload.get("inquiry_type", "balance"),
            "include_pending": payload.get("include_pending", True),
            "terminal_id": payload.get("terminal"),
            "teller_id": payload.get("employee_id"),
            "teller_name": payload.get("employee_name"),
            "transaction_number": await _next_txn_number(),
            "fee": 0.00,
            "provides_mini_statement": True
        }
        
        # Simulate account balance data
        txn["account_balance"] = {
            "available_balance": 1250.75,
            "current_balance": 1275.75,
            "pending_transactions": [
                {"description": "Pending Deposit", "amount": 25.00}
            ],
            "recent_activity": [
                {"date": "2025-10-02", "description": "ATM Withdrawal", "amount": -60.00},
                {"date": "2025-10-01", "description": "Direct Deposit", "amount": 1200.00}
            ]
        }
        
        # Apply identity defaults
        _apply_identity_defaults(txn)
        
        return await _send_and_record(txn)
        
    except Exception as e:
        raise HTTPException(400, f"Balance inquiry processing failed: {e}")

