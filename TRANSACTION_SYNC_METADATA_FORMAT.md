# Transaction Sync Metadata Format

## Overview

This format allows you to map real transaction data to video timestamps, enabling playback of actual historical transactions synchronized with security camera footage.

## Metadata File Structure

```json
{
  "video_file": "Analytic_Teller_Overview-Banking_5_6.mp4",
  "video_start_time": "2015-02-22T12:47:15",
  "duration": 1074.0,
  "fps": 30.0,
  "sync_mode": "real_transactions",
  "description": "Banking teller overview with real transaction data from 2/22/2015",
  "transaction_data_source": "banking_transactions_feb_2015.csv",
  "transactions": [
    {
      "video_timestamp": 0.0,
      "real_timestamp": "2015-02-22T13:01:35",
      "transaction_id": "16003839979",
      "account": "787978",
      "teller": "9",
      "customer_name": "Manuel Berglund",
      "transaction_type": "SIT",
      "branch": "432",
      "code": "4",
      "type": "MCHK",
      "amount": 1400.0,
      "terminal": "432-C2"
    },
    {
      "video_timestamp": 5.0,
      "real_timestamp": "2015-02-22T13:01:40",
      "transaction_id": "16003842785",
      "account": "3369360",
      "teller": "6",
      "customer_name": "Christopher Payne",
      "transaction_type": "L R",
      "branch": "432",
      "code": "8",
      "type": "VCR",
      "amount": 125.0,
      "terminal": "432-C3"
    }
  ]
}
```

## Field Definitions

### Video Information

- **video_file**: Name of the MP4 video file
- **video_start_time**: ISO 8601 timestamp from video overlay (when video recording started)
- **duration**: Video length in seconds
- **fps**: Frames per second
- **sync_mode**: Set to "real_transactions" for historical data replay
- **description**: Human-readable description
- **transaction_data_source**: Original CSV/data file name

### Transaction Entry

- **video_timestamp**: Seconds from start of video when transaction should appear
- **real_timestamp**: ISO 8601 format of actual transaction time
- **transaction_id**: Unique transaction identifier
- **account**: Account number
- **teller**: Teller ID
- **customer_name**: Customer name
- **transaction_type**: Type code (SIT, SDT, S R, etc.)
- **branch**: Branch number
- **code**: Transaction code
- **type**: Transaction type (MCHK, MSHR, etc.)
- **amount**: Transaction amount
- **terminal**: Terminal ID

## Conversion Logic

### Calculate video_timestamp from real timestamps:

```python
from datetime import datetime

# Parse video start time from overlay
video_start = datetime.fromisoformat("2015-02-22T12:47:15")

# Parse transaction timestamp
txn_time = datetime.strptime("2/22/2015 13:01:35", "%m/%d/%Y %H:%M:%S")

# Calculate offset in seconds
video_timestamp = (txn_time - video_start).total_seconds()
# Result: 855.0 seconds (14 minutes 15 seconds into video)
```

## Integration with POS Simulator

### 1. Add to existing video metadata structure:

```json
{
  "sync_mode": "real_transactions",
  "transaction_cues": [
    {
      "timestamp": 855.0,
      "real_transaction_data": {
        "transaction_id": "16003839979",
        "customer_name": "Manuel Berglund",
        "amount": 1400.0,
        "type": "MCHK"
      }
    }
  ]
}
```

### 2. Use with AI Sync Mode:

- Load metadata file for the video
- When cue is triggered, send the **actual transaction data** instead of generating random
- Maintains your existing AI_SYNC architecture

### 3. Workflow:

1. Upload video to system
2. Upload corresponding transaction CSV
3. System calculates offsets and creates metadata
4. Start terminal in AI_SYNC mode
5. Real transactions play back synchronized with video

## CSV Converter Tool

You need a simple converter to transform your CSV into this format:

```python
import csv
import json
from datetime import datetime

def convert_transactions_to_metadata(
    csv_file: str,
    video_file: str,
    video_start_time: str,  # "2015-02-22T12:47:15"
    output_file: str
):
    """Convert banking transaction CSV to video metadata format"""

    video_start = datetime.fromisoformat(video_start_time)
    transactions = []

    with open(csv_file, 'r') as f:
        reader = csv.reader(f, delimiter='\t')
        for row in reader:
            # Parse: Date, Time, TxnID, Account, Teller, Name, Type, Branch, Code, Type2, Amount, Notes, Terminal
            date_str = row[0].strip()
            time_str = row[1].strip()

            # Combine date and time
            txn_time = datetime.strptime(f"{date_str} {time_str}", "%m/%d/%Y %H:%M:%S")

            # Calculate video offset
            video_timestamp = (txn_time - video_start).total_seconds()

            # Only include transactions that occur during video
            if 0 <= video_timestamp <= 1074:  # video duration
                transactions.append({
                    "video_timestamp": round(video_timestamp, 2),
                    "real_timestamp": txn_time.isoformat(),
                    "transaction_id": row[2].strip(),
                    "account": row[3].strip(),
                    "teller": row[4].strip(),
                    "customer_name": row[5].strip(),
                    "transaction_type": row[6].strip(),
                    "branch": row[7].strip(),
                    "code": row[8].strip(),
                    "type": row[9].strip(),
                    "amount": float(row[10].strip()) if row[10].strip() else 0.0,
                    "terminal": row[12].strip()
                })

    # Sort by video timestamp
    transactions.sort(key=lambda x: x['video_timestamp'])

    # Create metadata
    metadata = {
        "video_file": video_file,
        "video_start_time": video_start_time,
        "duration": 1074.0,
        "fps": 30.0,
        "sync_mode": "real_transactions",
        "description": f"Real transaction playback from {date_str}",
        "transaction_data_source": csv_file,
        "transactions": transactions
    }

    with open(output_file, 'w') as f:
        json.dump(metadata, f, indent=2)

    print(f"✅ Created metadata with {len(transactions)} transactions")
    print(f"   Time range: {transactions[0]['real_timestamp']} to {transactions[-1]['real_timestamp']}")
    print(f"   Video range: {transactions[0]['video_timestamp']}s to {transactions[-1]['video_timestamp']}s")

# Usage:
convert_transactions_to_metadata(
    csv_file="banking_transactions_feb_2015.csv",
    video_file="Analytic_Teller_Overview-Banking_5_6.mp4",
    video_start_time="2015-02-22T12:47:15",
    output_file="Analytic_Teller_Overview-Banking_5_6.metadata.json"
)
```

## Benefits

1. **Historical Accuracy**: Play back exactly what happened
2. **Audit/Training**: Show actual customer interactions
3. **Investigation**: Match video evidence with transaction records
4. **Testing**: Use real data patterns for system validation
5. **Keeps Existing System**: Works with current AI_SYNC mode

## Next Steps

1. Create the CSV converter tool
2. Add "real_transactions" mode to video_sync_manager
3. When sending transaction, use real data instead of generating
4. Display transaction details in UI (customer name, actual amount, etc.)
