# Transaction Type Enhancement - Refunds, Voids, and Discounts

## Overview

Enhanced the POS Simulator transaction generator to support realistic business scenarios including Refunds, Voids, and Discounts across all verticals (Banking, Retail, QSR) using the POS Simulator TEXT format specification.

## Implementation Date

December 2024

## Transaction Type Probabilities

The system now generates the following transaction type distribution:

- **Normal Transactions**: ~70% (business as usual)
- **Discounts**: ~15% (promotional offers, coupons, employee discounts)
- **Refunds**: ~10% (returns, wrong orders)
- **Voids**: ~5% (cancelled transactions)

These probabilities are configurable via class constants:

```python
REFUND_RATE = 0.10   # 10% of transactions
VOID_RATE = 0.05     # 5% of transactions
DISCOUNT_RATE = 0.15 # 15% of transactions
```

## Banking Transactions

### Features Added

1. **Refunds**: Negative amounts for reversed transactions

   - Uses negative amounts: `-$80.00`
   - Marked with `extStr3 = "REFUND"`
   - Transaction type appended with `_refund` suffix

2. **Voids**: Zero-amount cancelled transactions

   - Amount set to `$0.00`
   - Marked with `extStr3 = "VOID"`
   - Transaction type appended with `_void` suffix

3. **Discounts**: Fee waivers and service charge reductions
   - Reduces transaction fees by $2-$5
   - Marked with `extStr3 = "DISC:{amount}"`
   - Includes `discountAmount` and `originalAmount` fields

### Example Banking Transactions

```json
{
  "transactionType": "WITHDRAWAL REFUND",
  "amount": -80.00,
  "extStr3": "REFUND"
}

{
  "transactionType": "BALANCE INQUIRY VOID",
  "amount": 0.00,
  "extStr3": "VOID"
}

{
  "transactionType": "TRANSFER",
  "amount": 597.72,
  "originalAmount": 600.00,
  "discountAmount": 2.28,
  "extStr3": "DISC:2.28"
}
```

## Retail Transactions

### Features Added

1. **Item Refunds**: Negative quantities for returned items

   - Items have negative quantities: `qty: -2`
   - Total amount is negative
   - Marked with `isRefund: true` and `extStr3 = "REFUND"`

2. **Transaction Voids**: Cancelled sales

   - All amounts zeroed out
   - Marked with `isVoid: true` and `extStr3 = "VOID"`

3. **Item/Total Discounts**: Various discount codes
   - Percentage discounts: 10%, 20%, 25%, 50% (BOGO)
   - Fixed discounts: $2, $5
   - Discount codes: SAVE10, SAVE20, FIXED5, BOGO, EMPLOYEE, COUPON
   - Includes `discountAmount` and `discountCode` fields

### Discount Codes Available

| Code     | Type       | Value | Description         |
| -------- | ---------- | ----- | ------------------- |
| SAVE10   | Percentage | 10%   | 10% OFF             |
| SAVE20   | Percentage | 20%   | 20% OFF             |
| FIXED5   | Fixed      | $5.00 | $5 OFF              |
| BOGO     | Percentage | 50%   | Buy One Get One 50% |
| EMPLOYEE | Percentage | 25%   | Employee Discount   |
| COUPON   | Fixed      | $2.00 | Coupon $2 OFF       |

### Example Retail Transactions

```json
{
  "$type": "PosTransaction",
  "amount": -88.46,
  "items": [
    {
      "description": "EGGS DOZEN",
      "quantity": -2,
      "unitPrice": 4.29,
      "totalPrice": -8.58
    }
  ],
  "isRefund": true,
  "extStr3": "REFUND"
}

{
  "$type": "PosTransaction",
  "amount": 0.00,
  "isVoid": true,
  "extStr3": "VOID"
}

{
  "$type": "PosTransaction",
  "amount": 32.25,
  "discountAmount": 7.46,
  "discountCode": "SAVE20",
  "extStr3": "DISC:SAVE20"
}
```

## QSR (Quick Service Restaurant) Transactions

### Features Added

1. **Order Refunds**: Wrong order scenarios

   - Items have negative quantities: `qty: -1`
   - Total amount is negative
   - Marked with `isRefund: true`, `refundReason: "Wrong Order"`
   - `extStr3 = "REFUND"`

2. **Voided Orders**: Customer cancellations

   - All amounts zeroed out
   - Marked with `isVoid: true`, `voidReason: "Customer Cancelled"`
   - `extStr3 = "VOID"`

3. **Promotional Discounts**: Coupons and combo deals
   - Same discount codes as Retail
   - Applied before tax calculation
   - Includes `discountAmount` and `discountCode` fields

### Example QSR Transactions

```json
{
  "$type": "QSRTransaction",
  "amount": -14.72,
  "items": [
    {
      "description": "HAMBURGER",
      "quantity": -1,
      "unitPrice": 5.99,
      "totalPrice": -5.99
    }
  ],
  "isRefund": true,
  "refundReason": "Wrong Order",
  "extStr3": "REFUND"
}

{
  "$type": "QSRTransaction",
  "amount": 0.00,
  "isVoid": true,
  "voidReason": "Customer Cancelled",
  "extStr3": "VOID"
}

{
  "$type": "QSRTransaction",
  "amount": 11.04,
  "discountAmount": 1.15,
  "discountCode": "SAVE10",
  "extStr3": "DISC:SAVE10"
}
```

## Gilbarco Protocol Compliance

All transaction types follow Gilbarco TEXT format specifications:

### extStr3 Field Usage

The `extStr3` field is used as a transaction modifier indicator:

- `"VOID"` - Transaction is cancelled/voided
- `"REFUND"` - Transaction is a refund/return
- `"DISC:{code}"` or `"DISC:{amount}"` - Transaction has discount applied

### Amount Handling

- **Normal**: Positive amounts
- **Refunds**: Negative amounts (absolute value of original)
- **Voids**: Zero amounts
- **Discounts**: Reduced positive amounts (includes separate discount field)

### Tax Recalculation

For Retail and QSR:

- Discounts are applied to subtotal BEFORE tax calculation
- Tax is recalculated on discounted amount
- Ensures accurate tax reporting

## Testing

A comprehensive test script `test_transaction_types.py` is available to verify functionality:

```bash
python test_transaction_types.py
```

### Test Results (Sample)

**Banking** (30 transactions):

- Normal: 21 (70.0%)
- Refunds: 1 (3.3%)
- Voids: 3 (10.0%)
- Discounts: 5 (16.7%)

**Retail** (30 transactions):

- Normal: 22 (73.3%)
- Refunds: 4 (13.3%)
- Voids: 1 (3.3%)
- Discounts: 3 (10.0%)

**QSR** (30 transactions):

- Normal: 18 (60.0%)
- Refunds: 2 (6.7%)
- Voids: 3 (10.0%)
- Discounts: 7 (23.3%)

## Benefits

1. **Realistic Simulation**: Transactions now reflect real-world POS activity
2. **Edge Case Testing**: Tests systems with negative amounts, voids, and discounts
3. **Format Compliance**: Follows POS Simulator TEXT format specification
4. **Analytics Enhancement**: Provides richer data for reporting and analysis
5. **Training Scenarios**: Operators can train on all transaction types

## Files Modified

- `app/services/transaction_generator.py`
  - Added transaction type probability constants
  - Enhanced `generate_banking_transaction()` with refund/void/discount logic
  - Enhanced `generate_retail_transaction()` with refund/void/discount logic
  - Enhanced `generate_qsr_transaction()` with refund/void/discount logic
  - Added discount code definitions

## Configuration

To adjust transaction type probabilities, modify these constants in `transaction_generator.py`:

```python
class TransactionGenerator:
    REFUND_RATE = 0.10    # 10% refunds (increase for more refunds)
    VOID_RATE = 0.05      # 5% voids
    DISCOUNT_RATE = 0.15  # 15% discounts
```

To add new discount codes:

```python
DISCOUNT_CODES = [
    {"code": "NEWCODE", "type": "percentage", "value": 0.15, "description": "15% OFF"},
    # or
    {"code": "FIXED10", "type": "fixed", "value": 10.00, "description": "$10 OFF"},
]
```

## Future Enhancements

Potential additions:

- Partial refunds (refund only some items from original transaction)
- Exchange transactions (refund + new purchase)
- Multi-tender splits with discounts
- Loyalty program points/rewards
- Manager override logging for voids
- Refund tracking (link to original transaction ID)
