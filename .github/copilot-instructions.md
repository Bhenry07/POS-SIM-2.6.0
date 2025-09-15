# POS Trigger & Monitor - AI Coding Agent Instructions

## Project Overview

POS Trigger & Monitor is a FastAPI-based Point of Sale transaction simulator and monitoring tool. It provides a web UI for creating and sending POS transactions to remote endpoints via TCP/UDP, with real-time transaction history tracking and RTSP video streaming integration.

## Architecture & Core Components

### FastAPI Backend (`app/`)

- **Entry Point**: `app/main.py` - FastAPI app with Jinja2 templating, static file serving, and router inclusion
- **Routers**: `/api/*` endpoints in `app/routers/` for transactions, config, catalog, history, debug, RTSP
- **Services**: `app/services/` handles message formatting and network transmission
- **Models**: `app/models/state.py` maintains global application state (transaction counter, history, websocket clients)
- **Settings**: `app/utils/settings.py` uses Pydantic for configuration with JSON persistence overlay

### Key Data Flow

1. **Transaction Creation**: Web UI → `/api/transactions/from_items` → transaction normalization → formatter → network sender
2. **Configuration**: Settings stored in `data/config.json` overlay global Pydantic settings
3. **Message Formats**: Transactions converted to TEXT (custom receipt format) or JSON before network transmission
4. **Audit Trail**: All outbound messages saved to `data/outbox/` with timestamps

### Critical Patterns

#### Transaction Processing Pipeline

```python
# app/routers/transactions.py
raw_items → _normalize_items() → _calc_totals() → _build_txn_from_items() → send_to_target()
```

#### Multi-Format Message Generation

- **TEXT Format**: Custom receipt-style format via `app/services/formatters.py:to_text_sections()`
- **JSON Format**: Direct JSON serialization
- Always returns list of strings for section-by-section transmission

#### Terminal Configuration System

- Global settings in `app/utils/settings.py` can be overridden per-terminal
- Terminal configs stored in `data/config.json.terminals[]`
- Transaction processing checks for terminal-specific overrides

## Development Workflows

### Quick Start

```bash
python -m venv .venv && .venv\Scripts\activate  # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Deployment

- Use `start_all.ps1` to launch MediaMTX (RTSP server) + FastAPI backend
- Default ports: FastAPI on 8088, MediaMTX RTSP services
- Docker: `Dockerfile` with Python 3.11-slim base

### Testing Transaction Flow

1. Use `/send` page to build transactions via web UI
2. Check `data/outbox/` for audit files: `{timestamp}_{PROTO}_{HOST}_{PORT}_{FORMAT}.txt`
3. Monitor `/history` for transmission status and byte counts

## Project-Specific Conventions

### Time Handling

- **Always use America/New_York timezone** for transaction timestamps
- Internal epoch times converted to NY local time in formatters
- ISO format: `YYYY-MM-DDTHH:MM:SS.mmm` (no trailing Z)

### Transaction Structure

```python
{
    "items": [{"name": str, "qty": int, "price": float, "void": bool}],
    "subtotal": float, "tax": float, "total": float, "discount_amount": float,
    "site_id": str, "terminal_id": str, "operator": str, "operator_name": str,
    "start_time": str, "end_time": str,  # ISO format
    "internalStartUTC": int, "internalEndUTC": int,  # epoch ms
    "payment_label": str, "transaction_number": int
}
```

### Configuration Cascade

1. `app/utils/settings.py` (Pydantic defaults)
2. `data/config.json` (persisted overrides)
3. Per-terminal configs in `data/config.json.terminals[]`

### File Organization

- Static assets: `app/static/` (CSS, JS, images)
- Templates: `app/templates/` with Jinja2 (pages + partials)
- Data persistence: `data/` (config, catalog, outbox for audit)
- Videos: `videos/` for RTSP stream recordings

## Integration Points

### Network Transmission

- **TCP/UDP**: `app/services/sender.py` handles protocol abstraction
- **Multi-section**: TEXT format sends header → items → footer as separate TCP/UDP packets
- **Error Handling**: Failed transmissions logged, byte counts tracked in state.history

### RTSP Streaming

- MediaMTX server manages RTSP streams
- Integration via `app/routers/rtsp.py` and `/rtsp` web interface
- Video files stored in `videos/` directory

### Real-time Updates

- WebSocket clients tracked in `app/models/state.py`
- Transaction history maintained in memory with configurable retention
- Live updates for transaction status and system debug info

## Common Tasks

### Adding New Transaction Fields

1. Update transaction schema in `app/routers/transactions.py:_build_txn_from_items()`
2. Modify formatter in `app/services/formatters.py` for TEXT output
3. Update web UI forms and JavaScript in `app/templates/pages/send.html`

### Extending Message Formats

1. Add format logic in `app/services/sender.py:_build_payload()`
2. Update settings validation in `app/utils/settings.py`
3. Test with audit files in `data/outbox/`

### Adding Router Endpoints

1. Create router in `app/routers/` following existing patterns
2. Include router in `app/main.py:app.include_router()`
3. Add corresponding web UI page if needed
