# Transaction Data Parser - Implementation Summary

## Overview
The Transaction Data Parser allows you to import historical transaction data from ATM, Teller, Retail, and QSR systems and replay them through the POS recorder system using current timestamps.

## Key Features

### 1. **File Upload & Analysis**
- Drag & drop or browse to upload CSV and TXT files
- Auto-detection of file format and delimiter
- Preview of data before processing

### 2. **Supported Data Types**

#### ATM/Teller Transactions (CSV Format)
- Format: Date, Time, Account, Event Type, Amount, Terminal, etc.
- Example: `2/20/2015, 15:29:22.000000,0,9919,36,199,0,0,0,0,0,0,0,ATM432`
- Field mapping required for column identification

#### Retail/C-Store Transactions (Text Format)
- Format: Structured text with key-value pairs
- Example:
  ```
  1551805504.157 TransactionNumber: 1111, EventTime: 03-04-2019 11:05:48.000\n
  1551805504.163 TerminalNumber: 1, OperatorId: 1\n
  1551805510.441 1. BUSH 25 OZ 018200250033 $2.29\n
  ```
- Auto-parsed structure (no mapping needed)

### 3. **Transaction Replay**
- Parses historical transaction data
- **Replaces old timestamps with current system time**
- Sends transactions to recorder with configurable intervals
- Background processing with progress tracking

## How It Works

### For ATM/Teller Data:
1. Upload CSV file(s)
2. System detects columns automatically
3. Map columns to fields (Account, Event Type, Amount, Terminal)
4. Set transaction interval (time between sends)
5. Process and send to recorder

### For Retail/C-Store Data:
1. Upload TXT file(s)
2. System auto-detects transaction structure
3. No mapping needed - structure is self-describing
4. Set transaction interval
5. Process and send to recorder

## Technical Implementation

### Files Modified/Created:
- **`app/routers/transaction_parser.py`**: Main parser logic with three key functions:
  - `_convert_atm_transaction()`: Converts ATM CSV rows to recorder format
  - `_convert_cstore_transaction()`: Converts C-Store text to recorder format
  - `parse_text_file()`: Enhanced parser for structured text files
  - `process_and_send()`: Background task that replays transactions with timing

- **`app/templates/pages/transaction-data-parser.html`**: Full UI with:
  - File upload zone with drag & drop
  - Data preview table
  - Field mapping interface
  - Transaction interval control
  - Results display

### API Endpoints:
- `POST /api/transactions-parser/parse-preview`: Analyze and preview uploaded files
- `POST /api/transactions-parser/process-and-send`: Process and replay transactions

## Key Differences from Random Transaction Generation

### Old System (Random Data):
- Generated fake transactions on-the-fly
- Random items, amounts, and timing
- No connection to real transaction data

### New System (Historical Replay):
- Uses real transaction data from files
- Maintains actual transaction details (items, amounts, etc.)
- **Updates timestamps to current time** for video synchronization
- Configurable replay speed (interval between transactions)

## Usage Example

1. Navigate to "Transaction Data Parser" in the main navigation
2. Upload your transaction data files (CSV for ATM, TXT for C-Store)
3. Review the preview table
4. For ATM data: Map the columns to transaction fields
5. Set the interval (e.g., 1000ms = 1 transaction per second)
6. Click "Process & Send to Recorder"
7. Transactions are sent in the background with current timestamps

## Benefits

1. **Real Transaction Data**: Use actual historical transactions instead of random data
2. **Video Synchronization**: Timestamps match current time for proper video sync
3. **Flexible Intervals**: Control replay speed from 100ms to 60 seconds
4. **Background Processing**: Send transactions without blocking the UI
5. **Multiple Formats**: Support for both CSV and structured text formats
6. **Auto-Detection**: Minimal configuration needed for most file types

## Future Enhancements

- Save/load mapping templates for repeated use
- Transaction filtering and editing before replay
- Support for more data formats (JSON, XML, Excel)
- Pause/resume/stop controls for active replays
- Real-time progress tracking in the UI
- Match transactions to video timestamps from metadata files

## Troubleshooting

### "Invalid format" error:
- Check that CSV files use proper delimiters (comma, tab, pipe, or semicolon)
- Ensure text files follow the key-value pair format

### Transactions not appearing in recorder:
- Verify recorder settings (host, port, protocol)
- Check server logs for send errors
- Ensure transaction interval is reasonable (not too fast)

### Slow processing:
- Reduce transaction interval
- Process files in smaller batches
- Check system resources

---

## Sample Data Locations

- ATM/Teller: `C:\Users\brand\Downloads\ATM and Teller\`
- C-Store: `C:\Users\brand\Downloads\CStore Trans\Data\`
