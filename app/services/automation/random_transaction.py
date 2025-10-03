import random
import json
from app.routers.transactions import _build_txn_from_items, _send_and_record
from app.utils.settings import settings, get_base_dir
from app.models.state import state
from typing import List
from pathlib import Path

# This function generates and sends a random transaction
async def send_random_transaction(terminals: List[str], min_items=1, max_items=5, products: list = None):
    CATALOG_PATH = get_base_dir() / "data" / "catalog.json"
    data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    
    # Filter catalog if products specified
    if products:
        data = [prod for prod in data if prod["sku"] in products]
        if not data:
            raise Exception("No matching products in catalog for automation task.")
    
    # Get available terminals - use configured terminals or fallback
    available_terminals = []
    if settings.terminals:
        # Use configured terminals from settings
        available_terminals = [term["terminal_id"] for term in settings.terminals]
    elif terminals:
        # Use terminals passed to function
        available_terminals = terminals
    else:
        # Fallback to default terminal
        available_terminals = [settings.terminal_id]
    
    # Select terminal sequentially (round-robin)
    terminal_index = await state.next_terminal_index(len(available_terminals))
    selected_terminal_id = available_terminals[terminal_index]
    
    # Get terminal-specific configuration for this terminal
    terminal_config = None
    if settings.terminals:
        for term in settings.terminals:
            if term["terminal_id"] == selected_terminal_id:
                terminal_config = term
                break
    
    print(f"Using terminal {selected_terminal_id} (index {terminal_index} of {len(available_terminals)} terminals)")
    if terminal_config:
        print(f"Terminal config: Site={terminal_config.get('site_id')}, Operator={terminal_config.get('operator')}, Name={terminal_config.get('operator_name')}")
    
    # Generate random items
    items = []
    for _ in range(random.randint(min_items, max_items)):
        prod = random.choice(data)
        items.append({
            "sku": prod["sku"],
            "qty": random.randint(1, 3)
        })
    
    # Build transaction with terminal-specific information
    if terminal_config:
        txn = _build_txn_from_items(
            items, 
            payment_method="Cash", 
            terminal=selected_terminal_id,
            store=terminal_config.get("site_id"),
            employee_id=terminal_config.get("operator"),
            employee_name=terminal_config.get("operator_name")
        )
    else:
        # Fallback to basic terminal ID
        txn = _build_txn_from_items(items, payment_method="Cash", terminal=selected_terminal_id)
    
    await _send_and_record(txn)
