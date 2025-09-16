import random
from app.routers.transactions import _build_txn_from_items, _send_and_record
from app.utils.settings import settings
from app.models.state import state
from typing import List

# This function generates and sends a random transaction
async def send_random_transaction(terminals: List[str], min_items=1, max_items=5, products: list = None):
    from pathlib import Path
    import json
    CATALOG_PATH = Path("data/catalog.json")
    data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    # Filter catalog if products specified
    if products:
        data = [prod for prod in data if prod["sku"] in products]
        if not data:
            raise Exception("No matching products in catalog for automation task.")
    items = []
    for _ in range(random.randint(min_items, max_items)):
        prod = random.choice(data)
        items.append({
            "sku": prod["sku"],
            "qty": random.randint(1, 3)
        })
    terminal = random.choice(terminals) if terminals else settings.terminal_id
    txn = _build_txn_from_items(items, payment_method="Cash", terminal=terminal)
    await _send_and_record(txn)
