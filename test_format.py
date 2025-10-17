#!/usr/bin/env python3
"""Test the transaction formatter to verify format"""

import sys
sys.path.insert(0, '.')

from app.services.formatters import to_text_sections

# Test transaction matching the working format
test_txn = {
    "items": [
        {"sku": "OUT001", "name": "Outerwear", "price": 10.21, "qty": 1},
        {"sku": "SWI001", "name": "Swimwear", "price": 65.62, "qty": 2}
    ],
    "subtotal": 86.05,
    "tax": 11.19,
    "total": 97.24,
    "payment_method": "Cash",
    "terminal": "POSSIM",
    "store": "POSSIM",
    "employee_name": "Test User",
    "employee_id": "1000"
}

# Format and print
lines = to_text_sections(test_txn)
print("=== FORMATTED TRANSACTION ===")
for line in lines:
    # Show the actual content including escape sequences
    print(repr(line))

print("\n=== RENDERED OUTPUT ===")
for line in lines:
    print(line, end='')
