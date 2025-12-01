# Environment Configuration Settings

## Quick Reference for Environment Switching

### QA_Live Environment
**Command:** "Load QA settings"
- **Target Host/Destination Host:** `10.51.63.85`
- **Port:** `1003`
- **Usage:** Testing on QA server

### Dev Environment  
**Command:** "Load Dev settings"
- **Target Host/Destination Host:** `192.168.1.72`
- **Port:** `1003`
- **Usage:** Local development and testing

## Files to Update When Switching Environments

1. **Main Config:** `data/config.json`
   - `target_host`
   - `destination_host` (if present)

2. **Banking Vertical:** `data/verticals/banking/config.json`
   - `target_host`
   - `transaction_control.destination.host`
   - Each terminal's `destination_host`

3. **Retail Vertical:** `data/verticals/retail/config.json`
   - `target_host`
   - `transaction_control.destination.host`
   - Each terminal's `destination_host`

4. **QSR Vertical:** `data/verticals/qsr/config.json`
   - `target_host`
   - `transaction_control.destination.host`
   - Each terminal's `destination_host`

## Notes
- All environments use port `1003`
- Protocol is `TCP`
- Message format is `TEXT`
- This file serves as a reference for quick environment configuration changes
