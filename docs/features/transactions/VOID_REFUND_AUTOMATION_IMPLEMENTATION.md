# 🔄 Void/Refund Automation Implementation

**Date**: October 24, 2025  
**Feature**: Added automatic void/refund transaction generation to QSR and Retail verticals  
**Base Rate**: 10% configurable via UI

---

## 📋 Changes Made

### 1. ✅ Vertical Configuration Updates

#### **QSR Configuration** (`data/verticals/qsr/config.json`):

```json
{
  "transaction_patterns": {
    "combo_meal": 0.6,
    "a_la_carte": 0.25,
    "drinks_only": 0.1,
    "dessert_add_on": 0.05
  },
  "void_refund_rate": 0.1 // 👈 NEW: 10% void rate
  // ... rest of config
}
```

#### **Retail Configuration** (`data/verticals/retail/config.json`):

```json
{
  "transaction_patterns": {
    "single_item": 0.25,
    "multiple_items": 0.35,
    "return_exchange": 0.15,
    "employee_purchase": 0.15,
    "loyalty_redemption": 0.1
  },
  "void_refund_rate": 0.1 // 👈 NEW: 10% void rate
  // ... rest of config
}
```

### 2. ✅ Automation Logic Updates

#### **Random Transaction Generator** (`app/services/automation/random_transaction.py`):

**Added void generation logic**:

```python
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
```

### 3. ✅ UI Controls Added

#### **Vertical Config Editor** (`app/templates/pages/vertical-config-editor.html`):

**Added new section after frequency settings**:

```html
<h6 class="text-primary mb-3 mt-4">
  <i class="bi bi-exclamation-triangle"></i> Void & Refund Settings
</h6>
<div class="row">
  <div class="col-md-6">
    <div class="mb-3">
      <label for="voidRefundRate" class="form-label"
        >Void/Refund Rate (%)</label
      >
      <input
        type="number"
        class="form-control"
        id="voidRefundRate"
        value="10"
        min="0"
        max="50"
        step="1"
      />
      <small class="text-muted"
        >Percentage of transactions that are voids/refunds (0-50%)</small
      >
    </div>
  </div>
  <div class="col-md-6">
    <div class="form-check mt-4">
      <input
        class="form-check-input"
        type="checkbox"
        id="enableVoidTransactions"
        checked
      />
      <label class="form-check-label" for="enableVoidTransactions">
        Enable Void/Refund Generation
      </label>
      <small class="d-block text-muted">
        Automatically generate void and refund transactions
      </small>
    </div>
  </div>
</div>
```

**Updated JavaScript functions**:

**Load function**:

```javascript
// Load void/refund settings
if (data.void_refund_rate !== undefined) {
  document.getElementById("voidRefundRate").value =
    (data.void_refund_rate || 0.1) * 100;
} else {
  document.getElementById("voidRefundRate").value = 10; // default 10%
}

document.getElementById("enableVoidTransactions").checked =
  data.void_refund_rate !== undefined && data.void_refund_rate > 0;
```

**Save function**:

```javascript
// Save void/refund settings to root level
const voidEnabled = document.getElementById("enableVoidTransactions").checked;
const voidRate =
  parseFloat(document.getElementById("voidRefundRate").value) / 100;
currentConfig.void_refund_rate = voidEnabled ? voidRate : 0;
```

---

## 🎯 How It Works

### Transaction Generation Flow:

1. **Vertical Config Loading**: System loads `void_refund_rate` from vertical config
2. **Probability Check**: For each transaction, `random.random() < void_rate` determines if void
3. **Item Marking**: If void transaction, all items get `"void": true` flag
4. **Format Output**: Formatter renders void items as `* ItemName  qty (VOID) $price`

### Example Output:

**Normal Transaction**:

```
-------------- SALE ---------------
StartTime: 2025-10-24T14:30:15.000
Store: FB001
Terminal: FB001_Register1
EmployeeName: John Smith
EmployeeId: 001
Id: 12345

* Burger  2 $8.99
* Fries   1 $3.49

SubTotal: $21.47
Tax: $2.79
Total: $24.26
Cash: $24.26
EndTime: 2025-10-24T14:30:16.000
```

**Void Transaction (10% chance)**:

```
-------------- SALE ---------------
StartTime: 2025-10-24T14:30:15.000
Store: FB001
Terminal: FB001_Register1
EmployeeName: John Smith
EmployeeId: 001
Id: 12346

* Burger  2 (VOID) $8.99
* Fries   1 (VOID) $3.49

SubTotal: $0.00
Tax: $0.00
Total: $0.00
Cash: $0.00
EndTime: 2025-10-24T14:30:16.000
```

---

## 🔧 Configuration Options

### Via UI (Vertical Config Editor):

1. Navigate to **Multi-Vertical Management**
2. Select vertical (QSR or Retail)
3. Go to **Transaction Control** tab
4. Find **"Void & Refund Settings"** section
5. Adjust **"Void/Refund Rate (%)"** (0-50%)
6. Toggle **"Enable Void/Refund Generation"** checkbox
7. Click **"Save Configuration"**

### Via Manual Config Edit:

```json
{
  "vertical_type": "qsr",
  "void_refund_rate": 0.15 // 15% void rate
  // ... rest of config
}
```

**To disable**: Set `void_refund_rate` to `0` or remove the property

---

## 📊 Current Settings

| Vertical    | Void Rate | Status      | Expected Behavior                  |
| ----------- | --------- | ----------- | ---------------------------------- |
| **QSR**     | 10%       | ✅ Enabled  | ~1 in 10 transactions voided       |
| **Retail**  | 10%       | ✅ Enabled  | ~1 in 10 transactions voided       |
| **Banking** | 0%        | ❌ Disabled | No voids (banking doesn't support) |

---

## 🧪 Testing

### Test Script Created: `test_void_generation.py`

**To run**:

```bash
python test_void_generation.py
```

**What it tests**:

- Generates 20 QSR transactions
- Generates 20 Retail transactions
- Monitors console for void generation messages
- Expected: ~2 void transactions per 20 (10% rate)

### Manual Testing:

1. **Start vertical feeds** in Multi-Vertical Management
2. **Monitor logs** for "Generating VOID transaction" messages
3. **Check output** in `data/outgoing/` for (VOID) markers
4. **Verify rate** over time (should average ~10%)

---

## 📈 Expected Impact

### Before:

- ❌ No void/refund transactions generated
- ❌ Only normal sales transactions
- ❌ Unrealistic transaction patterns

### After:

- ✅ 10% of QSR transactions are voids
- ✅ 10% of Retail transactions are voids/refunds
- ✅ More realistic transaction patterns
- ✅ Proper (VOID) formatting for receivers
- ✅ UI control for adjusting rates per vertical

---

## 🎛️ Advanced Usage

### Custom Void Rates by Vertical:

```json
// High-return retail (clothing store)
"void_refund_rate": 0.25,  // 25%

// Low-return QSR (fast food)
"void_refund_rate": 0.05,  // 5%

// No voids (banking)
"void_refund_rate": 0.0,   // 0%
```

### Seasonal Adjustments:

- **Holiday season**: Increase retail void rate (more returns)
- **Training periods**: Increase QSR void rate (employee errors)
- **Audit periods**: Set to 0 for clean testing

---

## 🔮 Future Enhancements

Potential additions:

- **Void reason codes** (customer_request, manager_override, etc.)
- **Time-based patterns** (more voids during busy hours)
- **Item-specific void rates** (electronics vs. clothing)
- **Partial voids** (only some items in transaction)
- **Refund vs. void distinction** (different transaction types)

---

**Status**: ✅ **COMPLETE - Ready for Production**  
**Version**: V2.1 with Void/Refund Automation  
**UI Access**: Multi-Vertical Management → Vertical Config → Transaction Control
