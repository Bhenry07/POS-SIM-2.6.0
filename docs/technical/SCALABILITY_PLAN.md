# POS Simulation UI - Scalability Plan

## Scaling from 6 streams to 50-100 streams with Multi-Vertical Support

### **Executive Summary**

Scaling to 50-100 concurrent streams requires fundamental architectural changes across stream management, transaction processing, data storage, and resource orchestration. This document outlines the transformation needed for enterprise-grade multi-vertical support.

---

## **1. Multi-Vertical Transaction System**

### **Current State**

- Single generic catalog with basic retail items
- One transaction format (convenience store style)
- Fixed terminal configurations

### **Target Architecture**

#### **Vertical-Specific Transaction Models**

```python
# app/models/verticals.py
from enum import Enum
from pydantic import BaseModel
from typing import Dict, List, Optional, Union

class VerticalType(str, Enum):
    CSTORE = "c-store"          # Convenience Store
    QSR = "qsr"                 # Quick Service Restaurant
    BANKING = "banking"         # Financial Services
    RETAIL = "retail"           # General Retail
    PHARMACY = "pharmacy"       # Pharmacy/Healthcare
    GROCERY = "grocery"         # Grocery/Supermarket
    GAS = "gas"                 # Gas Station
    HOTEL = "hotel"             # Hospitality

class VerticalConfig(BaseModel):
    vertical_type: VerticalType
    transaction_patterns: Dict[str, float]  # weighted probabilities
    payment_methods: List[str]
    item_categories: List[str]
    average_transaction_value: float
    peak_hours: List[tuple[int, int]]
    customer_flow_multiplier: float
```

#### **Vertical-Specific Catalogs**

```json
// data/verticals/c-store/catalog.json
{
  "vertical": "c-store",
  "items": [
    {"sku": "CS-001", "name": "Marlboro Red", "price": 8.99, "category": "tobacco", "age_restricted": true},
    {"sku": "CS-002", "name": "Red Bull 8.4oz", "price": 2.49, "category": "energy_drinks"},
    {"sku": "CS-003", "name": "Scratch-off Lottery", "price": 5.00, "category": "lottery", "age_restricted": true},
    {"sku": "CS-004", "name": "Gasoline Regular", "price": 3.79, "category": "fuel", "unit": "gallon"}
  ],
  "transaction_patterns": {
    "fuel_only": 0.4,
    "fuel_and_store": 0.2,
    "store_only": 0.3,
    "lottery_tobacco": 0.1
  }
}

// data/verticals/qsr/catalog.json
{
  "vertical": "qsr",
  "items": [
    {"sku": "QSR-001", "name": "Big Mac Meal", "price": 12.99, "category": "combo", "prep_time": 180},
    {"sku": "QSR-002", "name": "Large Fries", "price": 4.29, "category": "sides", "prep_time": 60},
    {"sku": "QSR-003", "name": "McFlurry", "price": 5.49, "category": "dessert", "prep_time": 45}
  ],
  "transaction_patterns": {
    "combo_meal": 0.6,
    "a_la_carte": 0.25,
    "drinks_only": 0.1,
    "dessert_add_on": 0.05
  }
}

// data/verticals/banking/catalog.json
{
  "vertical": "banking",
  "items": [
    {"sku": "BANK-001", "name": "Cash Withdrawal", "price": 0.00, "category": "atm", "transaction_type": "withdrawal"},
    {"sku": "BANK-002", "name": "Balance Inquiry", "price": 0.00, "category": "atm", "transaction_type": "inquiry"},
    {"sku": "BANK-003", "name": "Check Deposit", "price": 0.00, "category": "teller", "transaction_type": "deposit"}
  ],
  "transaction_patterns": {
    "atm_withdrawal": 0.5,
    "atm_inquiry": 0.2,
    "teller_deposit": 0.2,
    "account_opening": 0.1
  }
}
```

#### **Smart Transaction Generation**

```python
# app/services/automation/vertical_transaction_generator.py
class VerticalTransactionGenerator:
    def __init__(self, vertical_type: VerticalType):
        self.vertical = vertical_type
        self.config = self._load_vertical_config()
        self.catalog = self._load_vertical_catalog()

    async def generate_realistic_transaction(self, terminal_id: str) -> Dict:
        """Generate contextually appropriate transaction for vertical"""

        # Select transaction pattern based on vertical probabilities
        pattern = self._select_transaction_pattern()

        # Generate time-aware transactions (lunch rush for QSR, etc.)
        current_hour = datetime.now().hour
        if self._is_peak_hour(current_hour):
            complexity_multiplier = 1.5
        else:
            complexity_multiplier = 0.8

        # Vertical-specific transaction logic
        if self.vertical == VerticalType.CSTORE:
            return await self._generate_cstore_transaction(pattern, complexity_multiplier)
        elif self.vertical == VerticalType.QSR:
            return await self._generate_qsr_transaction(pattern, complexity_multiplier)
        elif self.vertical == VerticalType.BANKING:
            return await self._generate_banking_transaction(pattern, complexity_multiplier)

    async def _generate_cstore_transaction(self, pattern: str, multiplier: float):
        if pattern == "fuel_and_store":
            # Fuel purchase + convenience items
            items = [
                {"sku": "CS-004", "qty": random.uniform(8, 20), "unit": "gallon"},  # Gas
                {"sku": "CS-002", "qty": 1},  # Energy drink
                {"sku": random.choice(self.catalog["snacks"]), "qty": 1}
            ]
        elif pattern == "lottery_tobacco":
            # Age verification required
            items = [
                {"sku": "CS-001", "qty": 1, "age_verified": True},  # Cigarettes
                {"sku": "CS-003", "qty": random.randint(1, 5)}      # Lottery tickets
            ]
        # ... more patterns

        return self._build_transaction(items, "cash", terminal_id)
```

---

## **2. Scalable Stream Orchestration Architecture**

<function_calls>
<invoke name="manage_todo_list">
<parameter name="operation">write
