# app/services/transaction_generator.py
"""
Dynamic Transaction Generator
Generates realistic transaction data for Banking, Retail, and QSR verticals
synchronized with video playback.
"""
import random
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from decimal import Decimal

from ..utils.enhanced_logger import get_enhanced_logger

log = get_enhanced_logger("transaction_generator")


class TransactionGenerator:
    """Generates realistic transactions for different verticals."""
    
    # Banking products and services
    BANKING_PRODUCTS = {
        "atm": {
            "withdrawal": {"code": 36, "min": 20, "max": 500, "multiples": 20},
            "deposit": {"code": 50, "min": 50, "max": 2000, "multiples": 10},
            "balance_inquiry": {"code": 31, "min": 0, "max": 0, "multiples": 0},
            "transfer": {"code": 40, "min": 100, "max": 5000, "multiples": 50},
        },
        "teller": {
            "cash_deposit": {"code": 110, "min": 100, "max": 10000, "multiples": 100},
            "cash_withdrawal": {"code": 101, "min": 50, "max": 5000, "multiples": 50},
            "check_deposit": {"code": 115, "min": 200, "max": 15000, "multiples": 100},
            "account_inquiry": {"code": 120, "min": 0, "max": 0, "multiples": 0},
        }
    }
    
    # Retail products
    RETAIL_PRODUCTS = [
        {"name": "MILK GALLON", "upc": "041512103063", "price": 3.99, "category": "dairy"},
        {"name": "BREAD WHEAT", "upc": "004122012345", "price": 2.49, "category": "bakery"},
        {"name": "EGGS DOZEN", "upc": "007188401234", "price": 4.29, "category": "dairy"},
        {"name": "BANANAS LB", "upc": "000000040111", "price": 0.59, "category": "produce"},
        {"name": "APPLES LB", "upc": "000000030671", "price": 1.99, "category": "produce"},
        {"name": "ORANGE JUICE", "upc": "005250020062", "price": 5.99, "category": "beverages"},
        {"name": "CEREAL BOX", "upc": "001600010234", "price": 4.79, "category": "grocery"},
        {"name": "PASTA 16OZ", "upc": "007646801256", "price": 1.99, "category": "grocery"},
        {"name": "TOMATO SAUCE", "upc": "004128010123", "price": 2.29, "category": "canned"},
        {"name": "GROUND BEEF", "upc": "002100050432", "price": 6.99, "category": "meat"},
        {"name": "CHICKEN BREAST", "upc": "002100090876", "price": 8.99, "category": "meat"},
        {"name": "LETTUCE HEAD", "upc": "000000046128", "price": 2.49, "category": "produce"},
        {"name": "TOMATOES LB", "upc": "000000045672", "price": 2.99, "category": "produce"},
        {"name": "POTATO CHIPS", "upc": "002840003456", "price": 3.99, "category": "snacks"},
        {"name": "SODA 2L", "upc": "001200090123", "price": 1.99, "category": "beverages"},
        {"name": "BOTTLED WATER", "upc": "005250001267", "price": 4.99, "category": "beverages"},
        {"name": "ICE CREAM", "upc": "007045000123", "price": 5.49, "category": "frozen"},
        {"name": "PIZZA FROZEN", "upc": "007188200987", "price": 6.99, "category": "frozen"},
    ]
    
    # QSR (Quick Service Restaurant) menu items
    QSR_MENU = [
        {"name": "HAMBURGER", "sku": "100", "price": 5.99, "category": "burger"},
        {"name": "CHEESEBURGER", "sku": "101", "price": 6.49, "category": "burger"},
        {"name": "DBL CHEESEBURGER", "sku": "102", "price": 7.99, "category": "burger"},
        {"name": "BACON BURGER", "sku": "103", "price": 8.49, "category": "burger"},
        {"name": "CHICKEN SANDWICH", "sku": "200", "price": 6.99, "category": "chicken"},
        {"name": "SPICY CHICKEN", "sku": "201", "price": 7.49, "category": "chicken"},
        {"name": "CHICKEN NUGGETS", "sku": "210", "price": 4.99, "category": "chicken"},
        {"name": "FRIES SMALL", "sku": "300", "price": 1.99, "category": "sides"},
        {"name": "FRIES MEDIUM", "sku": "301", "price": 2.49, "category": "sides"},
        {"name": "FRIES LARGE", "sku": "302", "price": 2.99, "category": "sides"},
        {"name": "ONION RINGS", "sku": "310", "price": 3.49, "category": "sides"},
        {"name": "SODA SMALL", "sku": "400", "price": 1.49, "category": "beverage"},
        {"name": "SODA MEDIUM", "sku": "401", "price": 1.79, "category": "beverage"},
        {"name": "SODA LARGE", "sku": "402", "price": 1.99, "category": "beverage"},
        {"name": "SHAKE VANILLA", "sku": "410", "price": 3.99, "category": "beverage"},
        {"name": "SHAKE CHOCOLATE", "sku": "411", "price": 3.99, "category": "beverage"},
        {"name": "SHAKE STRAWBERRY", "sku": "412", "price": 3.99, "category": "beverage"},
        {"name": "SALAD", "sku": "500", "price": 5.99, "category": "healthy"},
        {"name": "APPLE SLICES", "sku": "510", "price": 1.49, "category": "healthy"},
    ]
    
    # Payment methods
    PAYMENT_METHODS = ["CASH", "CREDIT", "DEBIT", "MOBILE_PAY", "CHECK"]
    
    # Transaction type probabilities (percentage) - Updated for more realistic distribution
    REFUND_RATE = 0.10  # 10% of transactions are refunds (1 in 10)
    VOID_RATE = 0.10     # 10% of transactions are voids (1 in 10)
    DISCOUNT_RATE = 0.30 # 30% of transactions have discounts (3 in 10)
    GIFT_CARD_RATE = 0.30 # 30% of transactions use gift cards (3 in 10)
    
    # Gift card denominations (added $10 for QSR/smaller purchases)
    GIFT_CARD_AMOUNTS = [10.00, 25.00, 50.00, 75.00, 100.00]
    
    # Discount codes for retail/QSR - Enhanced variety
    DISCOUNT_CODES = [
        {"code": "SAVE10", "type": "percentage", "value": 0.10, "description": "10% OFF"},
        {"code": "SAVE15", "type": "percentage", "value": 0.15, "description": "15% OFF"},
        {"code": "SAVE20", "type": "percentage", "value": 0.20, "description": "20% OFF"},
        {"code": "SAVE25", "type": "percentage", "value": 0.25, "description": "25% OFF"},
        {"code": "FIXED3", "type": "fixed", "value": 3.00, "description": "$3 OFF"},
        {"code": "FIXED5", "type": "fixed", "value": 5.00, "description": "$5 OFF"},
        {"code": "FIXED10", "type": "fixed", "value": 10.00, "description": "$10 OFF"},
        {"code": "BOGO50", "type": "percentage", "value": 0.50, "description": "Buy One Get One 50% OFF"},
        {"code": "EMPLOYEE", "type": "percentage", "value": 0.25, "description": "Employee Discount"},
        {"code": "SENIOR", "type": "percentage", "value": 0.13, "description": "Senior Discount (13% OFF)"},
        {"code": "LOYALTY", "type": "percentage", "value": 0.18, "description": "Loyalty Member (18% OFF)"},
    ]
    
    def __init__(self, vertical_type: str, terminal_id: str = "TERMINAL01"):
        """
        Initialize transaction generator.
        
        Args:
            vertical_type: Type of business (banking, retail, qsr)
            terminal_id: Terminal identifier
        """
        self.vertical_type = vertical_type.lower()
        self.terminal_id = terminal_id
        self.transaction_counter = 1000
        
    def generate_banking_transaction(
        self,
        transaction_type: Optional[str] = None,
        sub_type: str = "atm"
    ) -> Dict[str, Any]:
        """Generate a banking transaction (ATM or Teller) with refund/void/discount support."""
        
        products = self.BANKING_PRODUCTS.get(sub_type, self.BANKING_PRODUCTS["atm"])
        
        if transaction_type is None:
            transaction_type = random.choice(list(products.keys()))
        
        config = products[transaction_type]
        
        # Determine transaction variant (normal, refund, void, discount)
        variant_roll = random.random()
        is_void = variant_roll < self.VOID_RATE
        is_refund = not is_void and variant_roll < (self.VOID_RATE + self.REFUND_RATE)
        is_discount = not is_void and not is_refund and variant_roll < (self.VOID_RATE + self.REFUND_RATE + self.DISCOUNT_RATE)
        
        # Generate amount
        if config["max"] == 0:
            amount = 0.0
        else:
            multiples = config["multiples"] or 1
            num_multiples = random.randint(
                config["min"] // multiples,
                config["max"] // multiples
            )
            amount = float(num_multiples * multiples)
        
        # Apply transaction variant
        original_amount = amount
        discount_amount = 0.0
        extStr3 = ""  # Transaction modifier indicator
        
        if is_void:
            amount = 0.0
            extStr3 = "VOID"
            transaction_type = f"{transaction_type}_void"
        elif is_refund:
            amount = -abs(amount)  # Make negative
            extStr3 = "REFUND"
            transaction_type = f"{transaction_type}_refund"
        elif is_discount and amount > 0:
            # Apply fee waiver/discount for banking (typically applies to fees)
            if "inquiry" not in transaction_type.lower():  # Don't discount free services
                discount_amount = round(random.uniform(2.0, 5.0), 2)  # Fee discount
                amount = max(0, amount - discount_amount)
                extStr3 = f"DISC:{discount_amount:.2f}"
        
        self.transaction_counter += 1
        
        # Generate account number
        account = f"{random.randint(1000000, 9999999)}"
        
        # Load banking catalog to get proper items
        items = []
        try:
            from app.services.vertical_manager import vertical_manager
            catalog = vertical_manager.load_vertical_catalog("banking")
            
            # Find matching product from catalog based on transaction_type (without suffix)
            base_transaction_type = transaction_type.replace("_void", "").replace("_refund", "")
            matching_products = [
                item for item in catalog.items 
                if item.transaction_type and item.transaction_type.lower() == base_transaction_type.lower()
            ]
            
            if matching_products:
                # Select a random matching product
                product = random.choice(matching_products)
                items.append({
                    "sku": product.sku,
                    "name": product.name,
                    "price": amount,  # Use modified amount
                    "qty": 1
                })
            else:
                # Fallback: create a generic item
                items.append({
                    "sku": f"BANK-{base_transaction_type.upper()[:3]}-001",
                    "name": base_transaction_type.upper().replace("_", " "),
                    "price": amount,
                    "qty": 1
                })
        except Exception as e:
            # Fallback if catalog loading fails
            base_transaction_type = transaction_type.replace("_void", "").replace("_refund", "")
            print(f"Warning: Could not load banking catalog: {e}")
            items.append({
                "sku": f"BANK-{base_transaction_type.upper()[:3]}-001",
                "name": base_transaction_type.upper().replace("_", " "),
                "price": amount,
                "qty": 1
            })
        
        transaction = {
            "$type": "BankingTransaction" if sub_type == "teller" else "ATMTransaction",
            "transactionId": str(self.transaction_counter),
            "terminalId": self.terminal_id,
            "transactionType": transaction_type.upper().replace("_", " "),
            "typeCode": config["code"],
            "amount": amount,
            "accountNumber": account,
            "extStr2": account,  # Account Number
            "extStr3": extStr3,  # Transaction modifier (VOID/REFUND/DISC)
            "items": items,
            "timestamp": datetime.now().isoformat(),
            "internalStartUTC": int(time.time() * 1000),
            "protocolId": "POSSimulator.Banking"
        }
        
        # Add discount info if applicable
        if discount_amount > 0:
            transaction["discountAmount"] = discount_amount
            transaction["originalAmount"] = original_amount
        
        return transaction
    
    def generate_retail_transaction(
        self,
        min_items: int = 1,
        max_items: int = 10
    ) -> Dict[str, Any]:
        """Generate a retail transaction with refund/void/discount/gift card support."""
        
        # Determine transaction variant - Updated probabilities
        variant_roll = random.random()
        is_void = variant_roll < self.VOID_RATE
        is_refund = not is_void and variant_roll < (self.VOID_RATE + self.REFUND_RATE)
        is_discount = not is_void and not is_refund and variant_roll < (self.VOID_RATE + self.REFUND_RATE + self.DISCOUNT_RATE)
        
        # Separate roll for gift card payment (can combine with discount but not void/refund)
        gift_card_roll = random.random()
        use_gift_card = not is_void and not is_refund and gift_card_roll < self.GIFT_CARD_RATE
        
        num_items = random.randint(min_items, max_items)
        items = []
        total_amount = 0.0
        
        selected_products = random.sample(self.RETAIL_PRODUCTS, min(num_items, len(self.RETAIL_PRODUCTS)))
        
        for product in selected_products:
            quantity = random.randint(1, 3)
            
            # For refunds, make quantities negative
            if is_refund:
                quantity = -abs(quantity)
            
            item_total = product["price"] * quantity
            total_amount += item_total
            
            items.append({
                "description": product["name"],
                "upc": product["upc"],
                "quantity": quantity,
                "unitPrice": product["price"],
                "totalPrice": round(item_total, 2),
                "category": product["category"]
            })
        
        self.transaction_counter += 1
        
        # Apply discount if applicable
        discount_amount = 0.0
        discount_code = None
        extStr3 = ""
        
        if is_void:
            # Void transaction - zero out amounts
            total_amount = 0.0
            tax = 0.0
            grand_total = 0.0
            extStr3 = "VOID"
        else:
            # Apply tax
            tax = round(total_amount * 0.08, 2)  # 8% tax
            
            if is_discount and not is_refund:
                # Apply discount
                discount_info = random.choice(self.DISCOUNT_CODES)
                discount_code = discount_info["code"]
                
                if discount_info["type"] == "percentage":
                    discount_amount = round(total_amount * discount_info["value"], 2)
                else:  # fixed
                    discount_amount = min(discount_info["value"], total_amount)  # Can't discount more than total
                
                total_amount -= discount_amount
                tax = round(total_amount * 0.08, 2)  # Recalculate tax after discount
                extStr3 = f"DISC:{discount_code}"
            
            grand_total = round(total_amount + tax, 2)
        
        # Handle payment method with gift card support
        payment_method = random.choice(self.PAYMENT_METHODS)
        gift_card_amount = 0.0
        
        if use_gift_card and grand_total > 0:
            # Select gift card amount that doesn't exceed transaction total
            available_gift_cards = [amt for amt in self.GIFT_CARD_AMOUNTS if amt <= grand_total]
            if available_gift_cards:
                gift_card_amount = random.choice(available_gift_cards)
                # Some transactions use gift card only, others use gift card + another payment
                if random.random() < 0.5 and grand_total > gift_card_amount:
                    # Split payment: gift card + regular payment
                    payment_method = "GIFT"  # Primary payment shown as Gift
                else:
                    # Gift card covers entire amount
                    gift_card_amount = grand_total
                    payment_method = "GIFT"
        
        transaction = {
            "$type": "PosTransaction",
            "transactionId": str(self.transaction_counter),
            "terminalId": self.terminal_id,
            "operator": f"OP{random.randint(1000, 9999)}",
            "items": items,
            "subtotal": round(total_amount, 2),
            "tax": tax,
            "amount": grand_total,
            "paymentMethod": payment_method,
            "extStr3": extStr3,  # VOID/REFUND/DISC indicator
            "timestamp": datetime.now().isoformat(),
            "internalStartUTC": int(time.time() * 1000),
            "protocolId": "POSSimulator.Retail"
        }
        
        # Add gift card details if applicable
        if gift_card_amount > 0:
            transaction["giftCardAmount"] = gift_card_amount
            transaction["payment_label"] = "GIFT"
            transaction["payment_amount"] = gift_card_amount
            # If split payment, remaining amount on another method
            if gift_card_amount < grand_total:
                transaction["extStr4"] = f"SPLIT:{payment_method}"  # Indicate split payment
        
        # Add discount details if applicable
        if discount_amount > 0:
            transaction["discountAmount"] = discount_amount
            transaction["discount_amount"] = discount_amount  # Also add this for formatter
            transaction["discountCode"] = discount_code
        
        # Mark refund transactions - Items should have (Refund) flag per documentation
        if is_refund:
            transaction["isRefund"] = True
            transaction["extStr3"] = "REFUND"
            # Mark all items as refunds for proper formatting
            for item in items:
                item["refund"] = True
        
        # Mark void transactions
        if is_void:
            transaction["isVoid"] = True
            # Mark all items as void for proper formatting per documentation
            for item in items:
                item["void"] = True
        
        return transaction
    
    def generate_qsr_transaction(
        self,
        min_items: int = 1,
        max_items: int = 6
    ) -> Dict[str, Any]:
        """Generate a QSR (fast food) transaction with refund/void/discount/gift card support."""
        
        # Determine transaction variant - Updated probabilities
        variant_roll = random.random()
        is_void = variant_roll < self.VOID_RATE
        is_refund = not is_void and variant_roll < (self.VOID_RATE + self.REFUND_RATE)
        is_discount = not is_void and not is_refund and variant_roll < (self.VOID_RATE + self.REFUND_RATE + self.DISCOUNT_RATE)
        
        # Separate roll for gift card payment (can combine with discount but not void/refund)
        gift_card_roll = random.random()
        use_gift_card = not is_void and not is_refund and gift_card_roll < self.GIFT_CARD_RATE
        
        num_items = random.randint(min_items, max_items)
        items = []
        total_amount = 0.0
        
        # Build meal-like combinations
        has_entree = False
        has_side = False
        has_drink = False
        
        selected_items = []
        
        # Ensure at least one entree
        entrees = [i for i in self.QSR_MENU if i["category"] in ["burger", "chicken"]]
        selected_items.append(random.choice(entrees))
        has_entree = True
        
        # Add sides and drinks
        for _ in range(num_items - 1):
            if not has_side and random.random() < 0.7:
                sides = [i for i in self.QSR_MENU if i["category"] == "sides"]
                selected_items.append(random.choice(sides))
                has_side = True
            elif not has_drink and random.random() < 0.8:
                drinks = [i for i in self.QSR_MENU if i["category"] == "beverage"]
                selected_items.append(random.choice(drinks))
                has_drink = True
            else:
                selected_items.append(random.choice(self.QSR_MENU))
        
        for menu_item in selected_items:
            quantity = 1  # QSR typically single quantity
            
            # For refunds, make quantities negative
            if is_refund:
                quantity = -1
            
            item_total = menu_item["price"] * quantity
            total_amount += item_total
            
            items.append({
                "description": menu_item["name"],
                "sku": menu_item["sku"],
                "quantity": quantity,
                "unitPrice": menu_item["price"],
                "totalPrice": round(item_total, 2),
                "category": menu_item["category"]
            })
        
        self.transaction_counter += 1
        
        # Apply discount if applicable
        discount_amount = 0.0
        discount_code = None
        extStr3 = ""
        
        if is_void:
            # Void transaction - order cancelled
            total_amount = 0.0
            tax = 0.0
            grand_total = 0.0
            extStr3 = "VOID"
        else:
            # Apply tax
            tax = round(total_amount * 0.07, 2)  # 7% tax
            
            if is_discount and not is_refund:
                # Apply promotional discount (combo deals, coupons)
                discount_info = random.choice(self.DISCOUNT_CODES)
                discount_code = discount_info["code"]
                
                if discount_info["type"] == "percentage":
                    discount_amount = round(total_amount * discount_info["value"], 2)
                else:  # fixed
                    discount_amount = min(discount_info["value"], total_amount)
                
                total_amount -= discount_amount
                tax = round(total_amount * 0.07, 2)  # Recalculate tax after discount
                extStr3 = f"DISC:{discount_code}"
            
            grand_total = round(total_amount + tax, 2)
        
        # Handle payment method with gift card support (QSR often more card payments)
        payment_method = random.choices(
            self.PAYMENT_METHODS,
            weights=[0.2, 0.4, 0.3, 0.1, 0.0],  # Less cash, more cards
            k=1
        )[0]
        
        gift_card_amount = 0.0
        if use_gift_card and grand_total > 0:
            # Select gift card amount that doesn't exceed transaction total
            available_gift_cards = [amt for amt in self.GIFT_CARD_AMOUNTS if amt <= grand_total]
            if available_gift_cards:
                gift_card_amount = random.choice(available_gift_cards)
                # Some transactions use gift card only, others use gift card + another payment
                if random.random() < 0.5 and grand_total > gift_card_amount:
                    # Split payment: gift card + regular payment
                    payment_method = "GIFT"  # Primary payment shown as Gift
                else:
                    # Gift card covers entire amount
                    gift_card_amount = grand_total
                    payment_method = "GIFT"
        
        transaction = {
            "$type": "QSRTransaction",
            "transactionId": str(self.transaction_counter),
            "terminalId": self.terminal_id,
            "operator": f"CSR{random.randint(100, 999)}",
            "orderNumber": random.randint(1, 999),
            "items": items,
            "subtotal": round(total_amount, 2),
            "tax": tax,
            "amount": grand_total,
            "paymentMethod": payment_method,
            "extStr3": extStr3,  # VOID/REFUND/DISC indicator
            "timestamp": datetime.now().isoformat(),
            "internalStartUTC": int(time.time() * 1000),
            "protocolId": "POSSimulator.QSR"
        }
        
        # Add gift card details if applicable
        if gift_card_amount > 0:
            transaction["giftCardAmount"] = gift_card_amount
            transaction["payment_label"] = "GIFT"
            transaction["payment_amount"] = gift_card_amount
            # If split payment, remaining amount on another method
            if gift_card_amount < grand_total:
                transaction["extStr4"] = f"SPLIT:{payment_method}"  # Indicate split payment
        
        # Add discount details if applicable
        if discount_amount > 0:
            transaction["discountAmount"] = discount_amount
            transaction["discount_amount"] = discount_amount  # Also add this for formatter
            transaction["discountCode"] = discount_code
        
        # Mark refund transactions (wrong order) - Items should have (Refund) flag per documentation
        if is_refund:
            transaction["isRefund"] = True
            transaction["extStr3"] = "REFUND"
            transaction["refundReason"] = "Wrong Order"
            # Mark all items as refunds for proper formatting
            for item in items:
                item["refund"] = True
        
        # Mark void transactions (customer cancellation)
        if is_void:
            transaction["isVoid"] = True
            transaction["voidReason"] = "Customer Cancelled"
            # Mark all items as void for proper formatting per documentation
            for item in items:
                item["void"] = True
        
        return transaction
    
    def generate_transaction(self, **kwargs) -> Dict[str, Any]:
        """
        Generate a transaction based on vertical type.
        
        Args:
            **kwargs: Additional parameters for specific vertical types
        
        Returns:
            Transaction dictionary
        """
        if self.vertical_type == "banking":
            return self.generate_banking_transaction(**kwargs)
        elif self.vertical_type == "retail":
            return self.generate_retail_transaction(**kwargs)
        elif self.vertical_type == "qsr":
            return self.generate_qsr_transaction(**kwargs)
        else:
            log.warning(f"Unknown vertical type: {self.vertical_type}, defaulting to retail")
            return self.generate_retail_transaction(**kwargs)
    
    def generate_transaction_stream(
        self,
        duration_seconds: int,
        transactions_per_minute: float = 2.0,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Generate a stream of transactions distributed over time.
        
        Args:
            duration_seconds: Total duration in seconds
            transactions_per_minute: Average transaction rate
            **kwargs: Additional parameters for transaction generation
        
        Returns:
            List of transactions with relative timestamps
        """
        total_transactions = int((duration_seconds / 60) * transactions_per_minute)
        transactions = []
        
        log.info(f"Generating {total_transactions} transactions over {duration_seconds}s")
        
        # Generate transactions with realistic timing
        for i in range(total_transactions):
            # Create more realistic clustering (busy periods)
            if random.random() < 0.3:  # 30% chance of burst
                # Cluster transactions
                offset = random.uniform(0, duration_seconds * 0.8)
            else:
                # Evenly distributed
                offset = (i / total_transactions) * duration_seconds
            
            # Add some randomness
            offset += random.uniform(-10, 10)
            offset = max(0, min(offset, duration_seconds))
            
            txn = self.generate_transaction(**kwargs)
            txn["relativeTimestamp"] = round(offset, 2)
            
            transactions.append(txn)
        
        # Sort by timestamp
        transactions.sort(key=lambda x: x["relativeTimestamp"])
        
        return transactions
