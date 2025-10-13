import asyncio
import time
from typing import List, Optional
from app.services.automation.random_transaction import send_random_transaction

async def start_transaction_automation(terminals: List[str], min_items: int = 1, max_items: int = 5, 
                                     products: List[str] = None, duration_sec: Optional[int] = None, 
                                     vertical_type: str = None):
    """
    Start automated transaction generation for the specified duration.
    
    Args:
        terminals: List of terminal IDs to use
        min_items: Minimum items per transaction  
        max_items: Maximum items per transaction
        products: Optional list of specific product SKUs to use
        duration_sec: How long to keep generating transactions (in seconds)
        vertical_type: Vertical type for catalog and terminal lookup
    """
    print(f"Starting transaction automation: terminals={terminals}, min_items={min_items}, max_items={max_items}, products={products}, duration={duration_sec}, vertical_type={vertical_type}")
    
    if not duration_sec:
        # If no duration specified, just send one transaction
        await send_random_transaction(terminals, min_items, max_items, products, vertical_type)
        print("Single transaction sent (no duration specified)")
        return
    
    start_time = time.time()
    transaction_count = 0
    
    try:
        while time.time() - start_time < duration_sec:
            # Send a transaction
            await send_random_transaction(terminals, min_items, max_items, products, vertical_type)
            transaction_count += 1
            
            # Wait 3-8 seconds between transactions (random interval)
            import random
            interval = random.randint(3, 8)
            print(f"Transaction {transaction_count} sent, waiting {interval} seconds...")
            await asyncio.sleep(interval)
            
    except Exception as e:
        print(f"Error in transaction automation: {e}")
    
    elapsed = time.time() - start_time
    print(f"Transaction automation completed: {transaction_count} transactions sent in {elapsed:.1f} seconds")