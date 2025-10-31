import random
import json
from app.routers.transactions import _build_txn_from_items, _send_and_record
from app.utils.settings import settings, get_base_dir
from app.models.state import state
from typing import List
from pathlib import Path

# This function generates and sends a random transaction
async def send_random_transaction(terminals: List[str], min_items=1, max_items=5, products: list = None, vertical_type: str = None):
    # VM Protection - Check if we should throttle this vertical
    if vertical_type:
        try:
            from app.services.vm_protection import vm_protection
            if vm_protection.should_throttle_vertical(vertical_type):
                print(f"THROTTLED: Skipping {vertical_type} transaction to protect Command Media Archiver VM")
                return
        except Exception as e:
            print(f"VM protection check failed: {e}")
    
    # Use vertical-specific catalog if vertical_type is provided
    if vertical_type:
        from app.services.vertical_manager import vertical_manager
        try:
            catalog = vertical_manager.load_vertical_catalog(vertical_type)
            if catalog and catalog.items:
                data = [
                    {
                        "sku": item.sku,
                        "name": item.name,
                        "price": item.price,
                        "category": item.category
                    }
                    for item in catalog.items
                ]
                print(f"Using vertical-specific catalog for {vertical_type}: {len(data)} products")
            else:
                print(f"No catalog found for vertical {vertical_type}, falling back to default")
                CATALOG_PATH = get_base_dir() / "data" / "catalog.json"
                data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"Error loading vertical catalog for {vertical_type}: {e}, falling back to default")
            CATALOG_PATH = get_base_dir() / "data" / "catalog.json"
            data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    else:
        CATALOG_PATH = get_base_dir() / "data" / "catalog.json"
        data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    
    # Filter catalog if products specified
    if products:
        data = [prod for prod in data if prod["sku"] in products]
        if not data:
            raise Exception("No matching products in catalog for automation task.")
    
    # Load vertical-specific terminal configurations if vertical_type provided
    terminal_configs = {}
    if vertical_type:
        try:
            from app.services.vertical_manager import vertical_manager
            vertical_config = vertical_manager.load_vertical_config(vertical_type)  # Fixed method name
            if vertical_config and vertical_config.sites:
                for site in vertical_config.sites:
                    for terminal in site.terminals:
                        terminal_configs[terminal.terminal_id] = {
                            "terminal_id": terminal.terminal_id,
                            "terminal_name": terminal.terminal_name,
                            "site_id": site.site_id,
                            "site_name": site.site_name,
                            "operator": terminal.operator_id,
                            "operator_name": terminal.operator_name,
                            "terminal_type": getattr(terminal, 'terminal_type', 'POS')
                        }
                print(f"Loaded {len(terminal_configs)} terminal configs for {vertical_type}")
        except Exception as e:
            print(f"Error loading vertical terminal configs: {e}")
            import traceback
            traceback.print_exc()
    
    # Get available terminals - prioritize passed terminals, then vertical configs, then settings
    available_terminals = []
    if terminals:
        available_terminals = terminals
    elif terminal_configs:
        available_terminals = list(terminal_configs.keys())
    elif settings.terminals:
        available_terminals = [term["terminal_id"] for term in settings.terminals]
    else:
        available_terminals = [settings.terminal_id]
    
    # Select terminal sequentially (round-robin)
    terminal_index = await state.next_terminal_index(len(available_terminals))
    selected_terminal_id = available_terminals[terminal_index]
    
    # Get terminal configuration (prioritize vertical config, then settings)
    terminal_config = None
    if terminal_configs and selected_terminal_id in terminal_configs:
        terminal_config = terminal_configs[selected_terminal_id]
    elif settings.terminals:
        for term in settings.terminals:
            if term["terminal_id"] == selected_terminal_id:
                terminal_config = term
                break
    
    print(f"Using terminal {selected_terminal_id} (index {terminal_index} of {len(available_terminals)} terminals)")
    if terminal_config:
        print(f"Terminal config: Site={terminal_config.get('site_id')}, Operator={terminal_config.get('operator')}, Name={terminal_config.get('operator_name')}, Type={terminal_config.get('terminal_type')}")
    else:
        print(f"No terminal config found for {selected_terminal_id}, using basic setup")
    # Generate random items
    items = []
    
    # Check if this should be a void transaction based on vertical config
    should_void = False
    if vertical_type:
        try:
            from app.services.vertical_manager import vertical_manager
            vertical_config = vertical_manager.load_vertical_config(vertical_type)
            void_rate = getattr(vertical_config, 'void_refund_rate', 0.0)
            if void_rate > 0 and random.random() < void_rate:
                should_void = True
                print(f"Generating VOID transaction for {vertical_type} (rate: {void_rate:.1%})")
        except Exception as e:
            print(f"Error checking void rate for {vertical_type}: {e}")
    
    for _ in range(random.randint(min_items, max_items)):
        prod = random.choice(data)
        item = {
            "sku": prod["sku"],
            "name": prod["name"],
            "price": prod["price"],
            "qty": random.randint(1, 3)
        }
        
        # Apply void to items if this is a void transaction
        if should_void:
            item["void"] = True
            
        items.append(item)
    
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
    
    # If vertical_type provided, try to override sending target from vertical config
    if vertical_type:
        try:
            from app.services.vertical_manager import vertical_manager
            vcfg = vertical_manager.load_vertical_config(vertical_type)
            if vcfg:
                # Temporarily override global settings for this send
                from app.utils import settings as settings_mod
                prev = (
                    settings.target_host,
                    settings.target_port,
                    settings.target_proto,
                    settings.message_format,
                    settings.line_timestamp,
                )
                try:
                    settings.target_host = getattr(vcfg, 'target_host', settings.target_host)
                    settings.target_port = int(getattr(vcfg, 'target_port', settings.target_port))
                    settings.target_proto = getattr(vcfg, 'target_proto', settings.target_proto)
                    settings.message_format = getattr(vcfg, 'message_format', settings.message_format)
                    settings.line_timestamp = getattr(vcfg, 'line_timestamp', settings.line_timestamp)
                    await _send_and_record(txn)
                finally:
                    (settings.target_host,
                     settings.target_port,
                     settings.target_proto,
                     settings.message_format,
                     settings.line_timestamp) = prev
                return
        except Exception:
            pass
    await _send_and_record(txn)
