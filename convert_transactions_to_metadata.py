#!/usr/bin/env python3
"""
Convert Banking Transaction CSV to Video Metadata Format

This tool converts historical banking transaction data into video metadata
that can be used with the POS Simulator's AI_SYNC mode to replay actual
transactions synchronized with security camera footage.

Usage:
    python convert_transactions_to_metadata.py \
        --csv banking_transactions.csv \
        --video Analytic_Teller_Overview-Banking_5_6.mp4 \
        --video-start "2015-02-22T12:47:15" \
        --duration 1074 \
        --output metadata.json
"""

import csv
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any


def parse_transaction_row(row: List[str], video_start: datetime) -> Dict[str, Any]:
    """
    Parse a transaction CSV row and calculate video timestamp
    
    CSV Format (tab-separated):
    BUSDATE, BUSTIME, TXSEQ_NUM, ACCT, SUFFIX, MEMBER_NAME, TRAN_CODE, BRANCHNO, TELLER_NUMBER, CATCODE, AMOUNT, FOLIO, WORKSTATION_NAME
    
    Example:
    2/22/2015	13:01:35	16003839979	787978	9	Manuel Berglund	SIT	432	4	MCHK	1400		432-C2
    """
    try:
        # Parse date and time
        date_str = row[0].strip()  # BUSDATE
        time_str = row[1].strip()  # BUSTIME
        txn_time = datetime.strptime(f"{date_str} {time_str}", "%m/%d/%Y %H:%M:%S")
        
        # Calculate video offset
        video_timestamp = (txn_time - video_start).total_seconds()
        
        # Parse amount (handle empty amounts)
        amount_str = row[10].strip() if len(row) > 10 else "0"
        try:
            amount = float(amount_str) if amount_str else 0.0
        except ValueError:
            amount = 0.0
        
        # Build transaction object
        transaction = {
            "video_timestamp": round(video_timestamp, 2),
            "real_timestamp": txn_time.isoformat(),
            "transaction_id": row[2].strip() if len(row) > 2 else "",  # TXSEQ_NUM
            "account": row[3].strip() if len(row) > 3 else "",  # ACCT
            "suffix": row[4].strip() if len(row) > 4 else "",  # SUFFIX
            "customer_name": row[5].strip() if len(row) > 5 else "",  # MEMBER_NAME
            "transaction_type": row[6].strip() if len(row) > 6 else "",  # TRAN_CODE
            "branch": row[7].strip() if len(row) > 7 else "",  # BRANCHNO
            "teller": row[8].strip() if len(row) > 8 else "",  # TELLER_NUMBER
            "category": row[9].strip() if len(row) > 9 else "",  # CATCODE
            "amount": amount,  # AMOUNT
            "folio": row[11].strip() if len(row) > 11 else "",  # FOLIO
            "workstation": row[12].strip() if len(row) > 12 else ""  # WORKSTATION_NAME
        }
        
        return transaction
        
    except Exception as e:
        print(f"⚠️  Error parsing row: {e}")
        print(f"   Row data: {row}")
        return None


def convert_csv_to_metadata(
    csv_file: Path,
    video_file: str,
    video_start_time: str,
    video_duration: float,
    output_file: Path
) -> Dict[str, Any]:
    """
    Convert banking transaction CSV to video metadata format
    
    Args:
        csv_file: Path to CSV file with transaction data
        video_file: Name of the video file
        video_start_time: ISO format timestamp when video started (e.g., "2015-02-22T12:47:15")
        video_duration: Length of video in seconds
        output_file: Where to save the metadata JSON
        
    Returns:
        Metadata dictionary
    """
    print(f"📊 Converting transactions to metadata...")
    print(f"   CSV: {csv_file}")
    print(f"   Video: {video_file}")
    print(f"   Video Start: {video_start_time}")
    print(f"   Duration: {video_duration}s")
    
    video_start = datetime.fromisoformat(video_start_time)
    transactions = []
    skipped_before = 0
    skipped_after = 0
    errors = 0
    
    # Read CSV file (tab-separated)
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter='\t')
        
        for i, row in enumerate(reader):
            if len(row) < 13:
                print(f"⚠️  Skipping row {i+1}: Insufficient columns ({len(row)}/13)")
                errors += 1
                continue
            
            transaction = parse_transaction_row(row, video_start)
            
            if transaction is None:
                errors += 1
                continue
            
            # Filter: only include transactions within video duration
            if transaction['video_timestamp'] < 0:
                skipped_before += 1
                continue
            elif transaction['video_timestamp'] > video_duration:
                skipped_after += 1
                continue
            
            transactions.append(transaction)
    
    # Sort by video timestamp
    transactions.sort(key=lambda x: x['video_timestamp'])
    
    # Create metadata structure
    metadata = {
        "video_file": video_file,
        "video_start_time": video_start_time,
        "duration": video_duration,
        "fps": 30.0,
        "sync_mode": "real_transactions",
        "description": f"Real transaction playback - {len(transactions)} transactions",
        "transaction_data_source": csv_file.name,
        "generation_info": {
            "generated_at": datetime.now().isoformat(),
            "source": "transaction-csv-converter",
            "total_rows_processed": len(transactions) + skipped_before + skipped_after + errors,
            "transactions_included": len(transactions),
            "skipped_before_video": skipped_before,
            "skipped_after_video": skipped_after,
            "parsing_errors": errors
        },
        "transactions": transactions
    }
    
    # Save to file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2)
    
    # Print summary
    print(f"\n✅ Metadata created successfully!")
    print(f"   Output: {output_file}")
    print(f"   Transactions: {len(transactions)}")
    
    if transactions:
        first_txn = transactions[0]
        last_txn = transactions[-1]
        print(f"\n📅 Time Range:")
        print(f"   First: {first_txn['real_timestamp']} (video: {first_txn['video_timestamp']}s)")
        print(f"   Last:  {last_txn['real_timestamp']} (video: {last_txn['video_timestamp']}s)")
        
        print(f"\n💰 Transaction Summary:")
        total_amount = sum(t['amount'] for t in transactions)
        print(f"   Total Amount: ${total_amount:,.2f}")
        print(f"   Avg Amount: ${total_amount/len(transactions):,.2f}")
        
        # Count by transaction type
        types = {}
        for t in transactions:
            txn_type = t['transaction_type']
            types[txn_type] = types.get(txn_type, 0) + 1
        print(f"\n🏷️  Transaction Types:")
        for txn_type, count in sorted(types.items(), key=lambda x: -x[1]):
            print(f"   {txn_type}: {count}")
    
    if skipped_before > 0:
        print(f"\n⏪ Skipped {skipped_before} transactions before video start")
    if skipped_after > 0:
        print(f"⏩ Skipped {skipped_after} transactions after video end")
    if errors > 0:
        print(f"❌ {errors} rows had parsing errors")
    
    return metadata


def main():
    parser = argparse.ArgumentParser(
        description='Convert banking transaction CSV to video metadata for POS Simulator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic conversion
  python convert_transactions_to_metadata.py \\
      --csv transactions.csv \\
      --video video.mp4 \\
      --video-start "2015-02-22T12:47:15" \\
      --duration 1074
  
  # With custom output
  python convert_transactions_to_metadata.py \\
      --csv banking_feb_2015.csv \\
      --video Analytic_Teller_Overview-Banking_5_6.mp4 \\
      --video-start "2015-02-22T12:47:15" \\
      --duration 1074 \\
      --output custom_metadata.json
        """
    )
    
    parser.add_argument(
        '--csv',
        type=Path,
        required=True,
        help='Path to CSV file with transaction data (tab-separated)'
    )
    
    parser.add_argument(
        '--video',
        type=str,
        required=True,
        help='Name of the video file (e.g., video.mp4)'
    )
    
    parser.add_argument(
        '--video-start',
        type=str,
        required=True,
        help='ISO timestamp when video recording started (e.g., "2015-02-22T12:47:15")'
    )
    
    parser.add_argument(
        '--duration',
        type=float,
        required=True,
        help='Video duration in seconds'
    )
    
    parser.add_argument(
        '--output',
        type=Path,
        help='Output metadata file path (default: <video_name>.metadata.json)'
    )
    
    args = parser.parse_args()
    
    # Validate inputs
    if not args.csv.exists():
        print(f"❌ Error: CSV file not found: {args.csv}")
        return 1
    
    # Default output path
    if args.output is None:
        video_base = Path(args.video).stem
        args.output = Path(f"{video_base}.metadata.json")
    
    # Convert
    try:
        convert_csv_to_metadata(
            csv_file=args.csv,
            video_file=args.video,
            video_start_time=args.video_start,
            video_duration=args.duration,
            output_file=args.output
        )
        return 0
    except Exception as e:
        print(f"\n❌ Error during conversion: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit(main())
