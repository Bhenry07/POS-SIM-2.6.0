# Transaction Generation and Sending: System Overview

This document explains how transactions are generated (Random vs AI Sync), how they are shaped into payloads, and how they are transmitted to the recorder in TEXT or JSON format. It includes a complete 5‑item TEXT-format example.

## Overview

Transactions are produced via two pipelines and then sent over TCP or UDP to a configured host/port:

- Random Mode: synthetic transactions generated from a product catalog
- AI Sync Mode: cue-timed transactions driven by analyzed video metadata

Sending is handled by a formatter + sender stack:

1. Build transaction JSON → 2) Format (TEXT/JSON) → 3) Send sections (TCP/UDP) → 4) Persist audit files

## Transaction Generation Pipelines

### Random Mode (Synthetic)

- Entrypoint: `app/services/automation/random_transaction.py::send_random_transaction()`
- Source of items: Product catalog (vertical-specific if available; fallback to `data/catalog.json`)
- Terminal selection: Round-robin across available terminals via `state.next_terminal_index()`
- Items: Random selection of `min_items..max_items` products; per-item qty 1..3
- Optional void rate: Pulls `void_refund_rate` from vertical config; voided items marked and excluded from totals
- Identity enrichment: site_id, terminal_id, operator/operator_name
- Totals: accurate subtotal/tax/total computed in `app/routers/transactions.py`

### AI Sync Mode (Video-Driven)

- Entrypoint (when starting a feed): `app/services/vertical_feed_manager.py::_try_synchronized_feed()`
- Video metadata: Loaded from `data/verticals/<vertical>/video_metadata/<basename>.json`
- If missing: Tries on-the-fly enhanced analysis to generate cues
- Cue logic: `app/services/video_analysis_engine.py::_activities_to_cues()` clusters detected activities → `TransactionCue[]` (timestamp, type, payment suggestion, description)
- Playback loop: `app/services/video_sync_manager.py::start_synchronized_feed()` tracks video position and triggers a transaction when time passes a cue
- Current implementation: Items are still catalog-based; the cue controls timing and transaction type (purchase/return/void)

## Transaction JSON Construction

Transactions are normalized and validated here:

- Builder: `app/routers/transactions.py::_build_txn_from_items()`
- Math: `_calc_totals()` computes subtotal (excl. voided), tax (13%), and total
- Timestamps: New York timezone (America/New_York) without trailing Z, millisecond precision
- Identity: site_id, terminal_id, operator, operator_name
- Transaction number: monotonic counter (fallback to epoch-based if needed)

## Output Formats

### JSON Format

- Single JSON payload with items, identity, and totals
- Sent as one packet (TCP or UDP)

### TEXT Format (Recorder-Compatible)

- Multi-section output: Header, Item Lines (+SubTotal), Footer (Tax/Total/Discount/Tender/EndTime)
- Each section is sent as a separate packet
- No epoch prefix on lines; human-readable with explicit fields and order

Functions:

- `app/services/formatters.py::to_text_sections(txn)` → returns `[header, *item_lines, footer]` strings
- `app/services/sender.py::send_to_target()` → sends each section sequentially (TCP or UDP)

## Network Transmission

### TCP Mode

- For TEXT: opens a fresh TCP connection per section (header, items, footer)
- Writes section → closes → tiny pacing between sections (~5 ms) and a small gap after transaction (~30 ms)
- Global transaction lock ensures one transaction at a time (no interleaving)

### UDP Mode

- Sends each section as a separate datagram
- Same pacing, but no delivery guarantees

Shared send helpers in `app/services/sender.py`:

- `send_tcp(host, port, payload)` and `send_tcp_sections(host, port, sections)`
- `send_udp(host, port, payload)` (indirectly used within `send_to_target`)
- Audit/saved copies written to disk for debugging (`data/outbox/`, optionally `data/outgoing/`)

## Configuration

Per-vertical or global:

```json
{
  "target_host": "192.168.1.100",
  "target_port": 9100,
  "target_proto": "TCP", // or "UDP"
  "message_format": "TEXT", // or "JSON"
  "line_timestamp": "none" // (kept for compatibility)
}
```

- Host/Port/Proto/Format can be overridden by vertical config on a per-send basis

## Audit Trail and Sequencing

- Every sent section is optionally saved to `data/outbox/` with filename template:
  - `{ts_ms}_{PROTO}_{HOST}_{PORT}_{FORMAT}.txt`
- Optional debug save to `data/outgoing/` when enabled
- A global async lock ensures transaction sections are sent sequentially, avoiding interleaving

## VM Protection

- The sender records per-vertical transmissions and can throttle if the recorder/VM is under load
- Random generator checks VM protection before generating/sending

## Math Validation

- `_calc_totals()` computes accurate 2-decimal totals
- `_validate_transaction_math()` reconciles or fills missing totals with a 1¢ tolerance

## Special Cases

- Voided Items: appear as `* Name\t qty (VOID) $price`; excluded from subtotal
- Discount: shows as an extra item line and in the footer (only when > 0)
- Cancelled Transaction: prints `TransactionCancelled` and sets monetary fields to 0.00

## Time Zone and Timestamps

- All times are America/New_York (local), ISO without trailing Z, with millisecond precision
- If internal UTC epochs are provided, they are converted to NY local time for Start/EndTime

## Statistics

- Successful sends increment a transaction counter in the debug stats collector
- State history records `{ts, status, bytes, destination}` for diagnostics

## Complete 5‑Item Transaction (TEXT Format)

Below is a full example of what the recorder receives across three sections. Numbers are self-consistent (13% tax) and shown without discounts for clarity.

### Section 1: Header

```
-------------- SALE ---------------
StartTime: 2025-11-05T10:15:30.123
Store: SITE001
Terminal: T001
EmployeeName: Sarah Johnson
EmployeeId: OP001
Id: 12345
```

### Section 2: Items + SubTotal

```
* Coffee - Medium	 2 $2.50
* Breakfast Sandwich	 1 $5.99
* Orange Juice	 1 $3.49
* Donut - Glazed	 3 $1.00
* Bagel with Cream Cheese	 1 $2.99

SubTotal: $20.47
```

### Section 3: Footer

```
Tax: $2.66
Total: $23.13
Discount: $0.00
Cash: $23.13
EndTime: 2025-11-05T10:15:30.123
```

### Matching JSON Representation (Internal)

```json
{
  "transaction_number": 12345,
  "site_id": "SITE001",
  "terminal_id": "T001",
  "operator": "OP001",
  "operator_name": "Sarah Johnson",
  "start_time": "2025-11-05T10:15:30.123",
  "end_time": "2025-11-05T10:15:30.123",
  "items": [
    { "name": "Coffee - Medium", "qty": 2, "price": 2.5 },
    { "name": "Breakfast Sandwich", "qty": 1, "price": 5.99 },
    { "name": "Orange Juice", "qty": 1, "price": 3.49 },
    { "name": "Donut - Glazed", "qty": 3, "price": 1.0 },
    { "name": "Bagel with Cream Cheese", "qty": 1, "price": 2.99 }
  ],
  "subtotal": 20.47,
  "tax": 2.66,
  "total": 23.13,
  "discount_amount": 0.0,
  "payment_label": "Cash"
}
```

## File/Code Pointers

- Random generator: `app/services/automation/random_transaction.py`
- AI Sync orchestration: `app/services/vertical_feed_manager.py`, `app/services/video_sync_manager.py`
- Cue generation: `app/services/video_analysis_engine.py`
- Builder & math: `app/routers/transactions.py`
- Formatting: `app/services/formatters.py`
- Sending: `app/services/sender.py`
- VM protection: `app/services/vm_protection.py` (if enabled)
