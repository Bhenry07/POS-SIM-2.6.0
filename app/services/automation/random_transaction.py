import random
import json
from app.routers.transactions import _build_txn_from_items, _send_and_record
from app.utils.settings import settings, get_base_dir
from app.models.state import state
from typing import List, Optional, Dict
from pathlib import Path

# Cache for customer data
_customer_cache: Dict[str, list] = {}

def load_customers(vertical_type: str) -> Optional[list]:
    """Load customer data for a specific vertical"""
    if vertical_type in _customer_cache:
        return _customer_cache[vertical_type]
    
    try:
        customers_path = get_base_dir() / "data" / "verticals" / vertical_type / "customers.json"
        if customers_path.exists():
            with open(customers_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                customers = data.get('customers', [])
                _customer_cache[vertical_type] = customers
                print(f"Loaded {len(customers)} customers for {vertical_type} vertical")
                return customers
    except Exception as e:
        print(f"Error loading customers for {vertical_type}: {e}")
    
    return None

def select_random_customer(customers: list) -> Optional[Dict]:
    """Select a random customer from the list"""
    if customers:
        return random.choice(customers)
    return None

# This function generates and sends a random transaction
import logging

logger = logging.getLogger(__name__)

async def send_random_transaction(terminals: List[str], min_items=1, max_items=5, products: list = None, vertical_type: str = None):
    # VM Protection - Check if we should throttle this vertical
    if vertical_type:
        try:
            from app.services.vm_protection import vm_protection
            if vm_protection.should_throttle_vertical(vertical_type):
                logger.debug(f"THROTTLED: Skipping {vertical_type} transaction (rate limiting active)")
                return
        except Exception as e:
            logger.error(f"VM protection check failed: {e}", exc_info=True)
    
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
                            "terminal_type": getattr(terminal, 'terminal_type', 'POS'),
                            "destination_host": getattr(terminal, 'destination_host', settings.target_host),
                            "destination_port": getattr(terminal, 'destination_port', settings.target_port)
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
    # Generate random items using weighted selection for realism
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
    
    # Categorize items by price tier for realistic selection
    # Expensive (top 25%), Medium (middle 50%), Cheap (bottom 25%)
    sorted_products = sorted(data, key=lambda x: x["price"], reverse=True)
    total_products = len(sorted_products)
    
    expensive_threshold = int(total_products * 0.25)
    cheap_threshold = int(total_products * 0.75)
    
    expensive_items = sorted_products[:expensive_threshold] if expensive_threshold > 0 else []
    medium_items = sorted_products[expensive_threshold:cheap_threshold] if cheap_threshold > expensive_threshold else []
    cheap_items = sorted_products[cheap_threshold:] if cheap_threshold < total_products else []
    
    # Fallback if categorization fails
    if not expensive_items and not medium_items and not cheap_items:
        expensive_items = sorted_products
    
    # Determine transaction pattern: 
    # 70% chance: Start with 1 expensive item, fill rest with medium/cheap
    # 20% chance: All medium items
    # 10% chance: Many cheap items
    pattern_roll = random.random()
    
    num_items = random.randint(min_items, max_items)
    remaining_budget_weight = 100.0  # Start with 100% budget
    
    print(f"Generating transaction with {num_items} items using pattern roll: {pattern_roll:.2f}")
    
    for item_index in range(num_items):
        # First item selection logic
        if item_index == 0:
            if pattern_roll < 0.7 and expensive_items:
                # 70% chance: Start with expensive item
                prod = random.choice(expensive_items)
                qty = 1  # Usually buy 1 of expensive items
                remaining_budget_weight -= 25.0
                print(f"  Item {item_index+1}: Expensive ({prod['name']}, ${prod['price']})")
            elif pattern_roll < 0.9 and medium_items:
                # 20% chance: Start with medium item
                prod = random.choice(medium_items)
                qty = random.randint(1, 2)
                remaining_budget_weight -= 15.0
                print(f"  Item {item_index+1}: Medium ({prod['name']}, ${prod['price']}) x{qty}")
            else:
                # 10% chance: Start with cheap item
                prod = random.choice(cheap_items if cheap_items else medium_items if medium_items else expensive_items)
                qty = random.randint(1, 3)
                remaining_budget_weight -= 10.0
                print(f"  Item {item_index+1}: Cheap ({prod['name']}, ${prod['price']}) x{qty}")
        else:
            # Subsequent items: weighted by remaining budget
            if remaining_budget_weight > 50 and medium_items:
                # Still have budget, can buy medium items
                prod = random.choice(medium_items)
                qty = random.randint(1, 2)
                remaining_budget_weight -= 15.0
                print(f"  Item {item_index+1}: Medium ({prod['name']}, ${prod['price']}) x{qty}")
            elif remaining_budget_weight > 20 and cheap_items:
                # Lower budget, stick to cheap items
                prod = random.choice(cheap_items)
                qty = random.randint(1, 3)
                remaining_budget_weight -= 10.0
                print(f"  Item {item_index+1}: Cheap ({prod['name']}, ${prod['price']}) x{qty}")
            else:
                # Very low budget or no categorization, pick randomly
                prod = random.choice(data)
                qty = 1
                print(f"  Item {item_index+1}: Random ({prod['name']}, ${prod['price']})")
        
        item = {
            "sku": prod["sku"],
            "name": prod["name"],
            "price": prod["price"],
            "qty": qty
        }
        
        # Apply void to items if this is a void transaction
        if should_void:
            item["void"] = True
            
        items.append(item)
    
    # Load customer data if this is a banking vertical
    customer = None
    if vertical_type == "banking":
        customers = load_customers(vertical_type)
        if customers:
            customer = select_random_customer(customers)
            if customer:
                print(f"Selected customer: {customer['name']} (Account: {customer['masked_account']})")
    
    # Build transaction with terminal-specific information and customer data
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
    
    # Add customer information to transaction if available
    if customer:
        txn["customer_name"] = customer["name"]
        txn["account_number"] = customer["masked_account"]
        txn["customer_id"] = customer["customer_id"]
        # Generate card number based on account number
        card_number = f"****{customer['masked_account'][-4:]}"
        # Map to extStr fields for POSSimulator
        txn["extStr2"] = customer["masked_account"]  # Account Number
        txn["extStr3"] = card_number  # Card Number
        txn["extStr4"] = str(customer["customer_id"])  # Customer ID
        print(f"Added customer info to transaction: {customer['name']} - {customer['masked_account']}")
    
    # Use terminal-specific or vertical-level settings for destination
    send_host = settings.target_host
    send_port = settings.target_port
    
    # Try terminal-specific settings first
    if terminal_config:
        send_host = terminal_config.get("destination_host", settings.target_host)
        send_port = terminal_config.get("destination_port", settings.target_port)
        print(f"Using terminal-specific destination: {send_host}:{send_port}")
    # Fall back to vertical-level settings
    elif vertical_type:
        try:
            from app.services.vertical_manager import vertical_manager
            vcfg = vertical_manager.load_vertical_config(vertical_type)
            if vcfg:
                send_host = getattr(vcfg, 'target_host', settings.target_host)
                send_port = int(getattr(vcfg, 'target_port', settings.target_port))
                print(f"Using vertical-level destination: {send_host}:{send_port}")
        except Exception as e:
            print(f"Error getting vertical settings: {e}")
    
    # Temporarily override global settings for this send
    prev = (
        settings.target_host,
        settings.target_port,
        settings.target_proto,
        settings.message_format,
        settings.line_timestamp,
    )
    try:
        settings.target_host = send_host
        settings.target_port = send_port
        if vertical_type:
            try:
                from app.services.vertical_manager import vertical_manager
                vcfg = vertical_manager.load_vertical_config(vertical_type)
                if vcfg:
                    settings.target_proto = getattr(vcfg, 'target_proto', settings.target_proto)
                    settings.message_format = getattr(vcfg, 'message_format', settings.message_format)
                    settings.line_timestamp = getattr(vcfg, 'line_timestamp', settings.line_timestamp)
            except Exception:
                pass
        await _send_and_record(txn)
    finally:
        (settings.target_host,
         settings.target_port,
         settings.target_proto,
         settings.message_format,
         settings.line_timestamp) = prev
