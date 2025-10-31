# Analytics Output Directory

This directory contains transaction data generated from video analytics.

## File Format

Files are named: `{TERMINAL_ID}_{TIMESTAMP}_A.txt`

Example: `ATM_001_20251030_143025_A.txt`

## Contents

Each file contains transaction data in Searchlight-compatible format:
- Timestamped transactions
- Synced to video timeline
- Same format as random transaction generator
- Ready for transmission to March Networks recorder

## Usage

These files can be used with:
1. **Multi-Vertical Management** - Stream video + transaction data
2. **Sender System** - Transmit to Command recorder  
3. **Searchlight** - View transactions with synchronized video

## File Structure

```
-------------- SALE ---------------
StartTime: 2025-10-30T14:23:15.234
Store: 1
Terminal: ATM_001
EmployeeName: Joe
EmployeeId: 1000
Id: 1001
* ATM Withdrawal	 1 $200.00
SubTotal: $200.00

Tax: $0.00
Total: $200.00
Cash: $200.00
EndTime: 2025-10-30T14:23:28.456
```

## Batch Processing

When batch processing videos, multiple transaction files will be created here - one per video processed.
